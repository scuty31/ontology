"""공정위 기업집단포털 OpenAPI(data.go.kr) 최소 클라이언트 (F-07 1단계, T-62).

- 키 주입: Settings.require("data_api_key") (환경변수 DATA_API_KEY)
- 원응답 캐시: {cache_dir}/{operation}/{sha1(키 제외 정렬 params)[:16]}.xml + .meta.json (성공 응답만)
- 일일 호출 수: {cache_dir}/ftc_usage.json {"date": KST 날짜, "count": n} (캐시 적중은 세지 않음)
- 키는 로그·메타·예외·repr 어디에도 남기지 않는다(URL 인증 파라미터는 ***).
"""
from __future__ import annotations

import hashlib
import json
import logging
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote, urlencode

import httpx

from kgraph.common.config import Settings

logger = logging.getLogger(__name__)

BASE_URL = "https://apis.data.go.kr/1130000"
KEY_PARAM = "ServiceKey"
TIMEOUT_S = 30.0
KST = timezone(timedelta(hours=9))
_OK_CODES = {"00", "0", "0000"}


class FtcApiError(RuntimeError):
    """API 오류 응답. 키 없는 정보만 담는다."""

    def __init__(self, result_code: str, result_msg: str, api: str, operation: str):
        self.result_code = result_code
        self.result_msg = result_msg
        self.api = api
        self.operation = operation
        super().__init__(f"ftc api error: code={result_code} msg={result_msg} api={api} operation={operation}")


class FtcCallCapError(RuntimeError):
    """max_calls 초과 직전 중단."""


def parse_error(xml: bytes) -> tuple[str, str] | None:
    """오류 응답이면 (코드, 메시지), 정상이면 None.

    게이트웨이 오류: cmmMsgHeader(returnReasonCode, returnAuthMsg, errMsg).
    정상/기관 오류: resultCode·resultMsg(헤더 안 또는 최상위).
    """
    try:
        root = ET.fromstring(xml)
    except ET.ParseError:
        return ("PARSE_ERROR", "response is not valid XML")
    def find(tag: str) -> str | None:
        el = root.find(f".//{tag}")
        if el is None and root.tag == tag:
            el = root
        return (el.text or "").strip() if el is not None else None
    reason = find("returnReasonCode")
    if reason is not None or root.tag == "OpenAPI_ServiceResponse":
        # 실측: errMsg=SERVICE_KEY_IS_NOT_REGISTERED_ERROR(영문 코드명), returnAuthMsg=한글 설명, returnReasonCode=30
        return (find("errMsg") or reason or "UNKNOWN", f"reason={reason} {find('returnAuthMsg') or ''}".strip())
    code = find("resultCode")
    if code is not None and code not in _OK_CODES:
        return (code, find("resultMsg") or "")
    return None


def parse_response(xml: bytes) -> tuple[dict[str, str], list[dict[str, str]]]:
    """정상 응답 -> (헤더 {resultCode,resultMsg,numOfRows,pageNo,totalCount}, 항목 리스트).

    루트 바로 아래 값 있는 단순 태그는 헤더, 자식이 있는 반복 요소는 항목(자식 태그->텍스트, 빈 값은 "").
    """
    root = ET.fromstring(xml)
    head: dict[str, str] = {}
    items: list[dict[str, str]] = []
    for ch in root:
        if len(ch) == 0:
            head[ch.tag] = (ch.text or "").strip()
        else:
            items.append({g.tag: (g.text or "").strip() for g in ch})
    return head, items


class FtcClient:
    def __init__(
        self,
        settings: Settings,
        *,
        cache_dir: Path | None = None,
        usage_path: Path | None = None,
        http: httpx.Client | None = None,
        max_calls: int | None = None,
        base_url: str = BASE_URL,
    ):
        settings.require("data_api_key")
        self._key = settings.data_api_key.get_secret_value().strip()  # type: ignore[union-attr]
        self._cache_dir = Path(cache_dir) if cache_dir else Path(settings.data_dir) / "raw" / "ftc"
        self._usage_path = Path(usage_path) if usage_path else self._cache_dir / "ftc_usage.json"
        self._http = http or httpx.Client(timeout=TIMEOUT_S, follow_redirects=False)
        self.max_calls = max_calls
        self._base_url = base_url.rstrip("/")
        self.last_call: dict | None = None
        for name in ("httpx", "httpcore"):
            lg = logging.getLogger(name)
            lg.setLevel(max(lg.level, logging.WARNING))

    def __repr__(self) -> str:
        return f"FtcClient(cache_dir={self._cache_dir!s})"

    # --- usage ---
    def _today(self) -> str:
        return datetime.now(KST).strftime("%Y-%m-%d")

    def usage_count(self) -> int:
        try:
            d = json.loads(self._usage_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return 0
        return int(d.get("count", 0)) if d.get("date") == self._today() else 0

    def _bump_usage(self) -> None:
        self._usage_path.parent.mkdir(parents=True, exist_ok=True)
        self._usage_path.write_text(
            json.dumps({"date": self._today(), "count": self.usage_count() + 1}), encoding="utf-8"
        )

    # --- cache ---
    def _cache_paths(self, operation: str, params: dict[str, str]) -> tuple[Path, Path]:
        canon = json.dumps(sorted((k, str(v)) for k, v in params.items() if k.lower() != "servicekey"), ensure_ascii=False)
        h = hashlib.sha1(canon.encode("utf-8")).hexdigest()[:16]
        d = self._cache_dir / operation
        return d / f"{h}.xml", d / f"{h}.meta.json"

    def _query(self, params: dict[str, str]) -> str:
        key = self._key if "%" in self._key else quote(self._key, safe="")  # 인코딩 키는 그대로
        rest = urlencode({k: str(v) for k, v in params.items()})
        return f"{KEY_PARAM}={key}&{rest}" if rest else f"{KEY_PARAM}={key}"

    def get(self, api: str, operation: str, params: dict[str, str]) -> bytes:
        """XML 원문. 같은 요청은 캐시 재사용. 오류 응답은 FtcApiError(캐시 안 함)."""
        xml_path, meta_path = self._cache_paths(operation, params)
        if xml_path.exists():
            self.last_call = {"cached": True, "attempts": 0}
            return xml_path.read_bytes()

        url = f"{self._base_url}/{api}/{operation}?{self._query(params)}"
        attempts = 0
        resp: httpx.Response | None = None
        for attempt in range(2):  # 네트워크 오류 1회 재시도
            if self.max_calls is not None and self.usage_count() >= self.max_calls:
                raise FtcCallCapError(f"ftc call cap reached: {self.usage_count()}/{self.max_calls}")
            self._bump_usage()
            attempts += 1
            try:
                resp = self._http.get(url, headers={"Accept": "application/xml"})
                break
            except httpx.TransportError as exc:
                if attempt == 1:
                    raise FtcApiError("NETWORK_ERROR", type(exc).__name__, api, operation) from None
        assert resp is not None
        body = resp.content
        err = parse_error(body)
        self.last_call = {"cached": False, "attempts": attempts, "http_status": resp.status_code,
                          "result_code": err[0] if err else "00"}
        if err is None and resp.status_code >= 400:
            err = (f"HTTP_{resp.status_code}", "")
        if err is not None:
            raise FtcApiError(err[0].replace(self._key, "***"), err[1].replace(self._key, "***"), api, operation)

        xml_path.parent.mkdir(parents=True, exist_ok=True)
        xml_path.write_bytes(body)
        meta = {
            "api": api, "operation": operation,
            "params": {k: str(v) for k, v in params.items() if k.lower() != "servicekey"},
            "called_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "http_status": resp.status_code, "result_code": "00", "bytes": len(body),
        }
        meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
        return body
