"""DART OpenAPI 클라이언트 (F-01).

- 키 주입(Settings.require("dart_api_key")), 5xx·타임아웃 지수 백오프(최대 3회 재시도)
- 원본 응답 캐시: {cache_dir}/{endpoint}/{sha1(키 제외 정렬 params)}.json|.zip + .meta.json
- 일일 호출 수: {settings.data_dir}/cache/dart_usage.json (daily_limit 도달 시 DartRateLimitError)
- crtfc_key는 로그·메타·예외·repr 어디에도 남기지 않는다.
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import re
import time
from dataclasses import dataclass
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any, Callable
from urllib.parse import quote, quote_plus, urlsplit

import httpx

from kgraph.common.config import Settings

# Windows 일시 파일 잠금(5=ACCESS_DENIED, 32=SHARING_VIOLATION) 재시도
_LOCK_WINERRORS = (5, 32)
_REPLACE_ATTEMPTS = 5
_REPLACE_BACKOFF_S = 0.05
from kgraph.ingest.dart.errors import (
    DartApiError,
    DartAuthError,
    DartRateLimitError,
    DartRedirectError,
)

logger = logging.getLogger(__name__)

BASE_URL = "https://opendart.fss.or.kr/api"
KEY_PARAM = "crtfc_key"
MAX_RETRIES = 3
_AUTH_STATUSES = {"010", "011", "012"}


class _RedactFilter(logging.Filter):
    """httpx/httpcore 로그에 찍히는 URL의 crtfc_key 값을 가린다."""

    def __init__(self, key: str):
        super().__init__()
        self._key = key

    def __eq__(self, other: object) -> bool:
        return isinstance(other, _RedactFilter) and other._key == self._key

    def __hash__(self) -> int:
        return hash(("_RedactFilter", self._key))

    def filter(self, record: logging.LogRecord) -> bool:
        try:
            msg = record.getMessage()
        except Exception:
            return True
        masked = _mask(msg, self._key)
        if masked != msg:
            record.msg = masked
            record.args = None
        return True


def _mask(text: str, key: str) -> str:
    text = re.sub(r"(crtfc_key=)[^&\s'\"]*", r"\1***", text)
    if key:
        text = text.replace(key, "***").replace(quote(key, safe=""), "***").replace(quote_plus(key), "***")
    return text


@dataclass(frozen=True)
class CallInfo:
    """마지막 get_json 호출 정보(읽기 전용 노출, T-52). 동작에는 영향이 없다.

    attempts = 이번 호출의 실제 네트워크 요청 수(캐시 적중 0). requested_at = 원응답을 받은 시각(UTC ISO, 캐시면 캐시 메타 값).
    error_kind = 실패 시 DAILY_CAP·RATE_LIMIT·AUTH·API·NETWORK(CACHE_MISS 는 캐시 전용 클라이언트).
    """
    from_cache: bool = False
    attempts: int = 0
    requested_at: str | None = None
    error_kind: str | None = None


def _strip_ext(endpoint: str) -> str:
    for ext in (".json", ".xml"):
        if endpoint.endswith(ext):
            return endpoint[: -len(ext)]
    return endpoint


class DartClient:
    def __init__(
        self,
        settings: Settings,
        cache_dir: Path,
        daily_limit: int = 19000,
        min_interval_s: float = 0.1,
        *,
        timeout_s: float = 30.0,
        backoff_base_s: float = 1.0,
        transport: httpx.BaseTransport | None = None,
        sleep: Callable[[float], None] = time.sleep,
        usage_path: Path | None = None,
    ):
        settings.require("dart_api_key")
        self._key = settings.dart_api_key.get_secret_value()  # type: ignore[union-attr]
        self.cache_dir = Path(cache_dir)
        self.daily_limit = daily_limit
        self.min_interval_s = min_interval_s
        self.backoff_base_s = backoff_base_s
        self._sleep = sleep
        self._usage_path = (
            Path(usage_path) if usage_path else Path(settings.data_dir) / "cache" / "dart_usage.json"
        )
        self._last_request_at: float | None = None
        self.last_call: CallInfo | None = None
        self._attempts = 0
        self._cap_hit = False
        self._net_exhausted = False
        self._http = httpx.Client(timeout=timeout_s, transport=transport)
        redact = _RedactFilter(self._key)
        for name in ("httpx", "httpcore"):
            lg = logging.getLogger(name)
            if redact not in lg.filters:  # __eq__ 기반 중복 방지
                lg.addFilter(redact)

    def __repr__(self) -> str:
        return f"DartClient(cache_dir={str(self.cache_dir)!r}, daily_limit={self.daily_limit})"

    def close(self) -> None:
        self._http.close()

    def __enter__(self) -> "DartClient":
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    # ---- 공개 API -------------------------------------------------------
    def get_json(self, endpoint: str, params: dict, use_cache: bool = True) -> dict:
        self._attempts = 0
        self._cap_hit = False
        self._net_exhausted = False
        self.last_call = CallInfo()
        try:
            result, from_cache, requested_at = self._get_json(endpoint, params, use_cache)
        except Exception as exc:
            self.last_call = CallInfo(False, self._attempts, None, self._error_kind(exc))
            raise
        self.last_call = CallInfo(from_cache, self._attempts, requested_at, None)
        return result

    def _error_kind(self, exc: Exception) -> str:
        if isinstance(exc, DartRateLimitError):
            return "DAILY_CAP" if self._cap_hit else "RATE_LIMIT"
        if isinstance(exc, DartAuthError):
            return "AUTH"
        return "NETWORK" if self._net_exhausted else "API"

    def _get_json(self, endpoint: str, params: dict, use_cache: bool) -> tuple[dict, bool, str | None]:
        ep = _strip_ext(endpoint)
        clean = self._clean_params(params)
        path = self._cache_base(ep, clean).with_suffix(".json")
        if use_cache and path.exists():
            result = self._interpret(self._parse_json(path.read_bytes(), ep), ep)
            return result, True, self._cached_requested_at(path)
        content, http_status = self._request(f"{ep}.json", clean)
        data = self._parse_json(content, ep)
        result = self._interpret(data, ep)  # 000/013 외에는 여기서 예외 -> 캐시하지 않음
        requested_at = self._store(path, content, ep, clean, str(data.get("status")), http_status)
        return result, False, requested_at

    @staticmethod
    def _cached_requested_at(path: Path) -> str | None:
        try:
            v = json.loads(path.with_suffix(".meta.json").read_text(encoding="utf-8")).get("requested_at")
        except (OSError, ValueError, AttributeError):
            return None
        return v if isinstance(v, str) else None

    def get_binary(self, endpoint: str, params: dict, use_cache: bool = True) -> bytes:
        ep = _strip_ext(endpoint)
        clean = self._clean_params(params)
        path = self._cache_base(ep, clean).with_suffix(".zip")
        if use_cache and path.exists():
            return path.read_bytes()
        content, http_status = self._request(f"{ep}.xml", clean)
        if not content.startswith(b"PK"):
            # 오류 시 DART는 ZIP 대신 JSON/XML 본문(status, message)을 돌려준다.
            self._raise_for_error_body(content, ep)
        self._store(path, content, ep, clean, "000", http_status)
        return content

    def usage_today(self) -> int:
        file_count = self._count_today(self._read_usage())
        mem_date, mem_count = getattr(self, "_mem_usage", (None, 0))
        if mem_date == date.today().isoformat():
            return max(file_count, mem_count)
        return file_count

    # ---- 내부: 파라미터·캐시 ----------------------------------------------
    @staticmethod
    def _clean_params(params: dict) -> dict[str, str]:
        return {
            str(k): str(v) for k, v in sorted(params.items()) if str(k) != KEY_PARAM and v is not None
        }

    def _cache_base(self, endpoint: str, clean: dict[str, str]) -> Path:
        digest = hashlib.sha1(json.dumps(clean, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
        return self.cache_dir / endpoint / digest

    def _store(self, path: Path, content: bytes, endpoint: str, clean: dict, status: str, http_status: int) -> str:
        path.parent.mkdir(parents=True, exist_ok=True)
        requested_at = datetime.now(timezone.utc).isoformat()
        meta = {
            "endpoint": endpoint,
            "params": clean,  # crtfc_key 제외
            "requested_at": requested_at,
            "status": status,
            "http_status": http_status,
            "size": len(content),
        }
        self._atomic_write(path, content)
        self._atomic_write(
            path.with_suffix(".meta.json"), json.dumps(meta, ensure_ascii=False, indent=2).encode("utf-8")
        )
        return requested_at

    @staticmethod
    def _atomic_write(path: Path, data: bytes) -> None:
        """tmp 기록 후 os.replace. Windows 일시 파일 잠금(winerror 5/32)은 짧게 재시도한다.

        소진 시 .tmp를 정리하고 마지막 OSError를 그대로 올린다. 잠금이 아닌 OSError는 즉시 올린다.
        """
        tmp = path.with_name(path.name + ".tmp")
        for attempt in range(_REPLACE_ATTEMPTS):
            try:
                tmp.write_bytes(data)
                os.replace(tmp, path)
                return
            except OSError as exc:
                transient = isinstance(exc, PermissionError) or getattr(exc, "winerror", None) in _LOCK_WINERRORS
                if not transient or attempt == _REPLACE_ATTEMPTS - 1:
                    try:
                        tmp.unlink()
                    except OSError:
                        pass
                    raise
                time.sleep(_REPLACE_BACKOFF_S * 2**attempt)

    # ---- 내부: 사용량 -----------------------------------------------------
    def _read_usage(self) -> dict[str, Any]:
        try:
            data = json.loads(self._usage_path.read_text(encoding="utf-8"))
        except (FileNotFoundError, ValueError):
            return {}
        if not isinstance(data, dict):
            logger.warning("DART usage file is malformed (not an object); treating as 0")
            return {}
        return data

    def _count_today(self, usage: dict[str, Any]) -> int:
        if usage.get("date") != date.today().isoformat():
            return 0
        count = usage.get("count", 0)
        if isinstance(count, bool) or not isinstance(count, int) or count < 0:
            logger.warning("DART usage file has invalid count; treating as 0")
            return 0
        return count

    def _bump_usage(self) -> None:
        today = date.today().isoformat()
        count = self.usage_today() + 1
        self._mem_usage = (today, count)
        try:
            self._usage_path.parent.mkdir(parents=True, exist_ok=True)
            self._atomic_write(self._usage_path, json.dumps({"date": today, "count": count}).encode("utf-8"))
        except OSError as exc:
            # 호출은 계속하되 카운트는 메모리에 보존(usage_today가 max를 취하므로 한도 초과 방지 유지)
            logger.warning("DART usage file write failed (%s); using in-memory counter=%d", exc, count)

    # ---- 내부: HTTP -------------------------------------------------------
    def _request(self, path: str, clean: dict[str, str]) -> tuple[bytes, int]:
        url = f"{BASE_URL}/{path}"
        last_reason = ""
        for attempt in range(MAX_RETRIES + 1):
            if attempt:
                self._sleep(self.backoff_base_s * 2 ** (attempt - 1))
            if self.usage_today() >= self.daily_limit:
                self._cap_hit = True
                raise DartRateLimitError(f"daily limit reached ({self.daily_limit})", status="020")
            self._throttle()
            self._bump_usage()
            self._attempts += 1
            logger.debug("DART GET %s params=%s attempt=%d", url, clean, attempt + 1)
            try:
                resp = self._http.get(url, params={**clean, KEY_PARAM: self._key}, follow_redirects=False)
            except httpx.TransportError as exc:  # 타임아웃·연결 오류
                last_reason = type(exc).__name__
                logger.warning("DART %s transport error: %s (attempt %d)", path, last_reason, attempt + 1)
                continue
            if 300 <= resp.status_code < 400:
                try:
                    location = urlsplit(resp.headers.get("Location", ""))
                    destination = (location.hostname or "") + location.path
                except ValueError:
                    destination = ""
                message = f"{path}: HTTP {resp.status_code}"
                if destination:
                    message += f" to {destination}"
                raise DartRedirectError(_mask(message, self._key), resp.status_code)
            if resp.status_code >= 500:
                last_reason = f"HTTP {resp.status_code}"
                logger.warning("DART %s %s (attempt %d)", path, last_reason, attempt + 1)
                continue
            if resp.status_code >= 400:
                raise DartApiError(f"{path}: HTTP {resp.status_code}")
            return resp.content, resp.status_code
        self._net_exhausted = True
        raise DartApiError(f"{path}: failed after {MAX_RETRIES} retries ({last_reason})")

    def _throttle(self) -> None:
        if self._last_request_at is not None and self.min_interval_s > 0:
            wait = self.min_interval_s - (time.monotonic() - self._last_request_at)
            if wait > 0:
                self._sleep(wait)
        self._last_request_at = time.monotonic()

    # ---- 내부: 응답 해석 --------------------------------------------------
    @staticmethod
    def _parse_json(content: bytes, endpoint: str) -> dict:
        try:
            data = json.loads(content.decode("utf-8"))
        except (UnicodeDecodeError, ValueError):
            raise DartApiError(f"{endpoint}: response is not valid JSON") from None
        if not isinstance(data, dict):
            raise DartApiError(f"{endpoint}: unexpected JSON shape")
        return data

    def _interpret(self, data: dict, endpoint: str) -> dict:
        status = str(data.get("status", ""))
        if status == "000":
            return data
        if status == "013":
            return {"status": "013", "list": []}
        self._raise_status(status, str(data.get("message", "")), endpoint)
        raise AssertionError("unreachable")  # pragma: no cover

    def _raise_status(self, status: str, message: str, endpoint: str) -> None:
        msg = _mask(f"{endpoint}: DART status {status or '?'} {message}".strip(), self._key)
        if status == "020":
            raise DartRateLimitError(msg, status=status)
        if status in _AUTH_STATUSES:
            raise DartAuthError(msg, status=status)
        raise DartApiError(msg, status=status or None)

    def _raise_for_error_body(self, content: bytes, endpoint: str) -> None:
        text = content.decode("utf-8", errors="replace")
        try:
            data = json.loads(text)
            status, message = str(data.get("status", "")), str(data.get("message", ""))
        except (ValueError, AttributeError):
            m = re.search(r"<status>\s*(\d+)\s*</status>", text)
            n = re.search(r"<message>(.*?)</message>", text, re.S)
            status = m.group(1) if m else ""
            message = n.group(1).strip() if n else ""
        if not status:
            raise DartApiError(f"{endpoint}: response is not a ZIP archive")
        self._raise_status(status, message, endpoint)
