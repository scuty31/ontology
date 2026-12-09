"""F-05 유니버스 원문 수집 (T-71): 유니버스 455사 x 사업연도 -> 사업보고서 원문·파싱·매니페스트.

흐름(캔버스 `docs/specs/T-71.md`)
1. 목록 단계: 회사마다 `list_filings(pblntf_ty="A", bgn_de=2023-01-01)` 1회(쪽이 더 있으면 쪽 수만큼) -> `pick_annual_report`.
2. 원문 단계: 선택된 `rcept_no`마다 `fetch_document` -> `parse_document` -> `save_parsed` -> `check_toc`.
3. 매니페스트(회사 x 연도 1행)·요약·접수번호 목록·대목차 검사 결과를 원자적으로 저장.

모든 DART 호출은 이 모듈의 CLI로만 한다. 호출 상한은 코드가 강제한다(승인 2,200회, 일 상한 18,000):
`--daily-cap <= min(18000, u + 2200 - 이미 쓴 T-71 호출 수)` 이어야 시작한다. 멈춤 조건이 걸리면 그때까지의 결과를 저장하고
종료 코드 2로 끝난다(남은 행은 SKIPPED). 재시도로 상한을 넘기지 않는다.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import os
import statistics
import sys
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from kgraph.ingest.dart.doc_check import check_toc, fallback_reason
from kgraph.ingest.dart.document import (
    ParsedDoc,
    cache_path,
    fetch_document,
    is_fallback,
    parse_document,
    plain_text,
    save_parsed,
)
from kgraph.ingest.dart.errors import DartApiError, DartAuthError, DartRateLimitError
from kgraph.ingest.dart.filings import FilingMeta, list_filings, pick_annual_report, report_prefixes

logger = logging.getLogger(__name__)

KST = timezone(timedelta(hours=9))
MANIFEST_VERSION = 1
APPROVED_BUDGET = 2200        # 사용자 승인 D-245(재시도·오류·추가 쪽 포함)
DAILY_MAX = 18000             # D-164 (3)
STAGE1_MAX = 550              # 목록 단계 사용량 멈춤선
RETRY_MARGIN = 100            # 원문 단계 전 재시도 여유
MAX_CONSEC_FAIL = 3
MAX_TOTAL_FAIL = 20
LIST_BGN = date(2023, 1, 1)
PBLNTF_TY = "A"

OK, NOT_FOUND, FAILED, SKIPPED = "OK", "NOT_FOUND", "FAILED", "SKIPPED"
DONE_STATUSES = (OK, NOT_FOUND)

ROW_KEYS = (
    "manifest_version", "corp_code", "corp_name", "stratum", "fiscal_year", "status", "rcept_no", "report_nm",
    "rcept_dt", "pblntf_ty", "is_correction", "list_pages", "list_from_cache", "doc_from_cache", "attempts",
    "parsed", "fallback_reason", "toc_check", "error_kind", "called_at",
)


ATTACH_TAG = "첨부정정"
ATTACH_ONLY = "ATTACH_CORRECTION_ONLY"


def select_filing(filings: list[FilingMeta], fy: int) -> tuple[FilingMeta | None, FilingMeta | None]:
    """R4-b(D-250): `[첨부정정]` 공시를 후보에서 뺀 뒤 `pick_annual_report`에 넘긴다.

    반환 (선택, 제외가 선택 결과를 바꿨을 때 원래 선택될 뻔한 `[첨부정정]` 공시 또는 None).
    선택이 None이고 두 번째가 있으면 `ATTACH_CORRECTION_ONLY`.
    """
    full = pick_annual_report(filings, fy)
    cands = [f for f in filings if ATTACH_TAG not in report_prefixes(f.report_nm)]
    pick = pick_annual_report(cands, fy)
    changed = full if (full is not None and (pick is None or pick.rcept_no != full.rcept_no)) else None
    return pick, changed


class StopRun(Exception):
    """멈춤 조건. `reason`은 요약·알림에 그대로 적는다."""

    def __init__(self, reason: str):
        super().__init__(reason)
        self.reason = reason


def now_kst() -> str:
    return datetime.now(KST).isoformat(timespec="seconds")


# ---------------------------------------------------------------------------
# 경로·입력
# ---------------------------------------------------------------------------
@dataclass
class Paths:
    universe: Path
    cache_dir: Path
    docs_dir: Path
    manifest_dir: Path
    work_dir: Path
    usage_path: Path

    @property
    def manifest(self) -> Path:
        return self.manifest_dir / "documents_m2.manifest.jsonl"

    @property
    def summary(self) -> Path:
        return self.manifest_dir / "documents_m2.manifest_summary.json"

    @property
    def rcept_list(self) -> Path:
        return self.manifest_dir / "documents_m2.rcept_list.txt"

    @property
    def toc_file(self) -> Path:
        return self.manifest_dir / "documents_m2.toc_check.json"

    @classmethod
    def from_data_dir(cls, data_dir: Path, universe: Path | None = None) -> "Paths":
        d = Path(data_dir)
        return cls(
            universe=universe or d / "normalized" / "universe" / "m2_universe.json",
            cache_dir=d / "raw" / "dart",
            docs_dir=d / "normalized" / "docs",
            manifest_dir=d / "normalized" / "manifests",
            work_dir=d / "work" / "t71",
            usage_path=d / "cache" / "dart_usage.json",
        )


def load_universe(path: Path) -> tuple[list[dict[str, Any]], list[int], str]:
    """(회사 목록 corp_code 오름차순, 연도 목록, md5 16진). 순서는 결정론."""
    raw = Path(path).read_bytes()
    data = json.loads(raw.decode("utf-8"))
    companies = sorted(data["companies"], key=lambda c: c["corp_code"])
    years = sorted(int(y) for y in data["definition"]["years"])
    return companies, years, hashlib.md5(raw).hexdigest()


def read_usage(usage_path: Path, today: date | None = None) -> int:
    """`dart_usage.json`의 오늘 값(날짜가 다르면 0). 클라이언트와 같은 규칙."""
    today = today or date.today()
    try:
        d = json.loads(Path(usage_path).read_text(encoding="utf-8"))
    except (FileNotFoundError, ValueError):
        return 0
    if not isinstance(d, dict) or d.get("date") != today.isoformat():
        return 0
    c = d.get("count", 0)
    return c if isinstance(c, int) and not isinstance(c, bool) and c >= 0 else 0


def allowed_cap(u: int, prior_calls: int) -> int:
    """`--daily-cap` 상한 = min(18000, u + 2200 - 이미 쓴 T-71 호출 수)."""
    return min(DAILY_MAX, u + APPROVED_BUDGET - prior_calls)


# ---------------------------------------------------------------------------
# 파일 입출력(원자적)
# ---------------------------------------------------------------------------
def _atomic_write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_bytes(data)
    os.replace(tmp, path)


def _jsonl(rows: list[dict[str, Any]]) -> bytes:
    return "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode("utf-8")


def new_row(company: dict[str, Any], fy: int) -> dict[str, Any]:
    row: dict[str, Any] = {k: None for k in ROW_KEYS}
    row.update(
        manifest_version=MANIFEST_VERSION, corp_code=company["corp_code"], corp_name=company.get("name_ko"),
        stratum=company.get("stratum"), fiscal_year=fy, status=SKIPPED, is_correction=False,
        list_pages=0, list_from_cache=False, doc_from_cache=False, attempts=0, parsed=False, pblntf_ty=PBLNTF_TY,
    )
    return row


def load_state(paths: Paths) -> tuple[dict[tuple[str, int], dict[str, Any]], dict[str, Any], dict[str, Any]]:
    """(이전 매니페스트 행, 이전 요약, 이전 대목차 검사). 없으면 빈 값."""
    rows: dict[tuple[str, int], dict[str, Any]] = {}
    if paths.manifest.exists():
        for line in paths.manifest.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                rows[(r["corp_code"], int(r["fiscal_year"]))] = r
    summary = json.loads(paths.summary.read_text(encoding="utf-8")) if paths.summary.exists() else {}
    toc = json.loads(paths.toc_file.read_text(encoding="utf-8")) if paths.toc_file.exists() else {}
    return rows, summary, toc


# ---------------------------------------------------------------------------
# 호출 계수 프록시 (로그 합 = usage 증가분)
# ---------------------------------------------------------------------------
class CountingClient:
    """DartClient를 감싸 호출마다 로그 한 줄을 남기고 시도 수(`usage_today` 증가분)를 합산한다."""

    def __init__(self, client: Any, log_path: Path):
        self._c = client
        self._log_path = log_path
        self.ctx: dict[str, Any] = {}
        self.calls = 0
        self.list_calls = 0
        self.doc_calls = 0
        self.pages = 0
        self.page_attempts = 0
        self.last_attempts = 0

    @property
    def cache_dir(self) -> Path:
        return Path(self._c.cache_dir)

    def usage_today(self) -> int:
        return self._c.usage_today()

    def _log(self, rec: dict[str, Any]) -> None:
        self._log_path.parent.mkdir(parents=True, exist_ok=True)
        with self._log_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps({"ts": now_kst(), **self.ctx, **rec}, ensure_ascii=False) + "\n")

    def _call(self, endpoint: str, fn: Any) -> Any:
        before = self._c.usage_today()
        res: Any = None
        err: Exception | None = None
        try:
            res = fn()
        except Exception as exc:  # 기록 후 다시 올린다
            err = exc
        attempts = max(0, self._c.usage_today() - before)
        self.calls += attempts
        self.last_attempts = attempts
        if endpoint == "document":
            self.doc_calls += attempts
        else:
            self.list_calls += attempts
            self.pages += 1
            self.page_attempts += attempts
        if err is None:
            code = "ZIP" if isinstance(res, (bytes, bytearray)) else str(res.get("status"))
            self._log({"endpoint": endpoint, "cached": attempts == 0, "attempts": attempts, "result": code})
            return res
        self._log({"endpoint": endpoint, "cached": False, "attempts": attempts,
                   "result": f"ERR:{type(err).__name__}:{getattr(err, 'status', None)}"})
        raise err

    def get_json(self, endpoint: str, params: dict, use_cache: bool = True) -> dict:
        return self._call(endpoint, lambda: self._c.get_json(endpoint, params, use_cache))

    def get_binary(self, endpoint: str, params: dict, use_cache: bool = True) -> bytes:
        return self._call(endpoint, lambda: self._c.get_binary(endpoint, params, use_cache))


# ---------------------------------------------------------------------------
# dry-run
# ---------------------------------------------------------------------------
def _list_cached(cache_dir: Path, corp_code: str, end_de: date) -> bool:
    params = {"bgn_de": LIST_BGN.strftime("%Y%m%d"), "end_de": end_de.strftime("%Y%m%d"), "page_count": "100",
              "corp_code": corp_code, "pblntf_ty": PBLNTF_TY, "page_no": "1"}
    return cache_path(cache_dir, "list", params, ".json").exists()


def plan_dry_run(paths: Paths, end_de: date, today: date | None = None) -> dict[str, Any]:
    """DART 0회. 캐시만 보고 최대 호출 수를 센다(목록 = 캐시 없는 회사 수, 원문 상한 = 아직 못 끝낸 연도 수)."""
    companies, years, md5 = load_universe(paths.universe)
    rows, summary, _ = load_state(paths)
    corps_todo = 0
    list_calls = 0
    doc_max = 0
    for c in companies:
        pending = [fy for fy in years if rows.get((c["corp_code"], fy), {}).get("status") not in DONE_STATUSES]
        if not pending:
            continue
        corps_todo += 1
        if not _list_cached(paths.cache_dir, c["corp_code"], end_de):
            list_calls += 1
        doc_max += len(pending)
    prior = sum(int(r.get("calls", 0)) for r in summary.get("runs", []))
    u = read_usage(paths.usage_path, today)
    total = list_calls + doc_max
    return {
        "universe_md5_8": md5[:8], "companies": len(companies), "years": years, "companies_todo": corps_todo,
        "list_calls": list_calls, "doc_calls_max": doc_max, "total_max": total, "u": u, "prior_t71_calls": prior,
        "allowed_daily_cap": allowed_cap(u, prior), "budget": APPROVED_BUDGET,
        "within_budget": total <= APPROVED_BUDGET - prior and u + total <= DAILY_MAX,
        "list_end_de": end_de.isoformat(),
    }


# ---------------------------------------------------------------------------
# 실행
# ---------------------------------------------------------------------------
class UniverseDocsRun:
    def __init__(self, paths: Paths, client: Any, *, daily_cap: int, end_de: date, stamp: str | None = None,
                 save_every: int = 25):
        self.paths = paths
        self.end_de = end_de
        self.daily_cap = daily_cap
        self.stamp = stamp or datetime.now(KST).strftime("%Y%m%d_%H%M%S")
        self.log_path = paths.work_dir / f"run_{self.stamp}.log"
        self.cc = CountingClient(client, self.log_path)
        self.save_every = save_every
        self.companies, self.years, self.md5 = load_universe(paths.universe)
        self.rows, self.prev_summary, self.toc = load_state(paths)
        for c in self.companies:
            for fy in self.years:
                self.rows.setdefault((c["corp_code"], fy), new_row(c, fy))
        self.prior_runs: list[dict[str, Any]] = list(self.prev_summary.get("runs", []))
        self.prior_calls = sum(int(r.get("calls", 0)) for r in self.prior_runs)
        self.prior_list_calls = sum(int(r.get("list_calls", 0)) for r in self.prior_runs)
        self.u_start = client.usage_today()
        self.consec_fail = 0
        self.total_fail = 0
        self.stopped: str | None = None
        self.started_at = now_kst()
        self._done_docs: dict[str, dict[str, Any]] = {}
        self._pending: dict[tuple[str, int], FilingMeta] = {}
        self._listed = 0
        self.excluded: list[dict[str, Any]] = list(self.prev_summary.get("attach_correction_excluded", {}).get("rows", []))
        self._prev_status: dict[tuple[str, int], str] = {}

    # ---- 멈춤 조건 ----------------------------------------------------------
    def _used_total(self) -> int:
        return self.prior_calls + self.cc.calls

    def _fail(self) -> None:
        self.consec_fail += 1
        self.total_fail += 1
        if self.consec_fail >= MAX_CONSEC_FAIL:
            raise StopRun(f"consecutive_failures={self.consec_fail}")
        if self.total_fail >= MAX_TOTAL_FAIL:
            raise StopRun(f"total_failures={self.total_fail}")

    def _success(self) -> None:
        self.consec_fail = 0

    def _check_budget(self) -> None:
        if self._used_total() > APPROVED_BUDGET:
            raise StopRun(f"budget_exceeded used={self._used_total()}")

    # ---- 행 보조 ------------------------------------------------------------
    def _mark_failed(self, rows: list[dict[str, Any]], kind: str, **kw: Any) -> None:
        for r in rows:
            r.update(status=FAILED, error_kind=kind, called_at=now_kst(), **kw)

    @staticmethod
    def _error_kind(exc: Exception) -> str:
        if isinstance(exc, DartAuthError):
            return "AUTH"
        if isinstance(exc, DartRateLimitError):
            return "DAILY_CAP" if "daily limit" in str(exc) else "RATE_LIMIT"
        msg = str(exc)
        return "NETWORK" if "failed after" in msg else "API"

    # ---- 1단계: 목록 ---------------------------------------------------------
    def stage1(self) -> None:
        for c in self.companies:
            cc = c["corp_code"]
            todo = [self.rows[(cc, fy)] for fy in self.years if self.rows[(cc, fy)]["status"] not in DONE_STATUSES]
            if not todo:
                continue
            self.cc.ctx = {"stage": 1, "corp_code": cc}
            pages0, pa0 = self.cc.pages, self.cc.page_attempts
            try:
                filings = list_filings(self.cc, cc, LIST_BGN, self.end_de, PBLNTF_TY)
            except (DartRateLimitError, DartAuthError) as exc:
                self._mark_failed(todo, self._error_kind(exc))
                raise StopRun(f"{type(exc).__name__} status={getattr(exc, 'status', None)}") from None
            except DartApiError as exc:
                self._mark_failed(todo, self._error_kind(exc), list_pages=self.cc.pages - pages0)
                self._fail()
                continue
            self._success()
            pages = self.cc.pages - pages0
            from_cache = (self.cc.page_attempts - pa0) == 0
            for row in todo:
                row.update(list_pages=pages, list_from_cache=from_cache, called_at=now_kst(), error_kind=None)
                pick, excluded = select_filing(filings, row["fiscal_year"])
                if excluded is not None and not any(
                        e["corp_code"] == cc and e["fiscal_year"] == row["fiscal_year"] for e in self.excluded):
                    self.excluded.append({
                        "corp_code": cc, "fiscal_year": row["fiscal_year"], "excluded_rcept_no": excluded.rcept_no,
                        "excluded_report_nm": excluded.report_nm,
                        "picked_rcept_no": pick.rcept_no if pick else None,
                        "prev_status": self._prev_status.get((cc, row["fiscal_year"]), row["status"])})
                if pick is None:
                    kind = ATTACH_ONLY if excluded is not None else (
                        "NO_LIST_RESULT" if not filings else "NO_ANNUAL_REPORT")
                    row.update(status=NOT_FOUND, error_kind=kind)
                    continue
                row.update(rcept_no=pick.rcept_no, report_nm=pick.report_nm, rcept_dt=pick.rcept_dt.isoformat(),
                           corp_name=pick.corp_name or row["corp_name"],
                           is_correction=bool(report_prefixes(pick.report_nm)), status=SKIPPED)
                self._pending[(cc, row["fiscal_year"])] = pick
            if self.prior_list_calls + self.cc.list_calls > STAGE1_MAX:
                raise StopRun(f"stage1_usage={self.prior_list_calls + self.cc.list_calls} > {STAGE1_MAX}")
            self._check_budget()
            self._listed += 1
            if self._listed % self.save_every == 0:
                self.save()

    # ---- 원문 단계 전 재확인 --------------------------------------------------
    def docs_to_fetch(self) -> list[str]:
        out: list[str] = []
        for key in sorted(self._pending):
            rno = self._pending[key].rcept_no
            if rno in out:
                continue
            if not cache_path(self.cc.cache_dir, "document", {"rcept_no": rno}, ".zip").exists():
                out.append(rno)
        return out

    def recheck_before_stage2(self) -> int:
        need = len(self.docs_to_fetch())
        if self._used_total() + need + RETRY_MARGIN > APPROVED_BUDGET:
            raise StopRun(f"stage2_precheck used={self._used_total()} need_docs={need} margin={RETRY_MARGIN} "
                          f"> {APPROVED_BUDGET}")
        return need

    # ---- 2단계: 원문 ---------------------------------------------------------
    def stage2(self) -> None:
        n = 0
        for c in self.companies:
            for fy in self.years:
                key = (c["corp_code"], fy)
                pick = self._pending.get(key)
                if pick is None:
                    continue
                row = self.rows[key]
                self.cc.ctx = {"stage": 2, "corp_code": key[0], "fiscal_year": fy, "rcept_no": pick.rcept_no}
                if pick.rcept_no in self._done_docs:  # 같은 접수번호가 두 연도에 걸림 -> 1회만 받음
                    row.update(self._done_docs[pick.rcept_no])
                    continue
                before = self.cc.doc_calls
                try:
                    raw = fetch_document(self.cc, pick.rcept_no)
                except (DartRateLimitError, DartAuthError) as exc:
                    self._mark_failed([row], self._error_kind(exc), attempts=self.cc.doc_calls - before)
                    raise StopRun(f"{type(exc).__name__} status={getattr(exc, 'status', None)}") from None
                except DartApiError as exc:
                    self._mark_failed([row], self._error_kind(exc), attempts=self.cc.doc_calls - before)
                    self._fail()
                    continue
                self._success()
                attempts = self.cc.doc_calls - before
                doc = parse_document(raw, pick.rcept_no)
                save_parsed(doc, self.paths.docs_dir)
                tc = check_toc(raw, doc)
                self.toc[pick.rcept_no] = {**tc.to_dict(), "plain_chars": len(plain_text(doc))}
                fb = fallback_reason(raw, doc) if is_fallback(doc) else None
                upd = {"status": OK, "parsed": True, "doc_from_cache": attempts == 0, "attempts": attempts,
                       "fallback_reason": fb, "toc_check": tc.status, "error_kind": None, "called_at": now_kst()}
                row.update(upd)
                self._done_docs[pick.rcept_no] = upd
                self._check_budget()
                n += 1
                if n % self.save_every == 0:
                    self.save()

    # ---- 재개: [첨부정정] 행 재선택(R11 개정 1) ---------------------------------
    def reset_attach_rows(self) -> list[str]:
        """현재 `report_nm`에 `[첨부정정]`이 있는 행을 상태와 무관하게 초기화한다(목록 캐시로 다시 고름).
        잘못 OK였던 접수의 파싱 JSON·toc_check 항목은 지운다(원문 ZIP 캐시는 유지). 지운 접수번호 목록을 돌려준다."""
        removed: list[str] = []
        reset_keys = [k for k, r in self.rows.items() if r["rcept_no"] and ATTACH_TAG in report_prefixes(r["report_nm"] or "")]
        for k in reset_keys:
            r = self.rows[k]
            self._prev_status[k] = r["status"]
            old = r["rcept_no"]
            fresh = new_row({"corp_code": k[0], "name_ko": r["corp_name"], "stratum": r["stratum"]}, k[1])
            r.clear()
            r.update(fresh)
            if old not in removed and not any(o["rcept_no"] == old for o in self.rows.values()):
                removed.append(old)
        for old in removed:
            f = self.paths.docs_dir / f"{old}.json"
            if f.exists():
                f.unlink()
            self.toc.pop(old, None)
        # 이전 실행의 제외 기록 중 이번에 다시 고르는 행은 새로 기록한다
        self.excluded = [e for e in self.excluded if (e["corp_code"], e["fiscal_year"]) not in set(reset_keys)]
        return removed

    # ---- 실행 ---------------------------------------------------------------
    def run(self) -> int:
        """종료 코드: 0 완료, 2 멈춤 조건."""
        try:
            if self.daily_cap > allowed_cap(self.u_start, self.prior_calls):
                raise StopRun(f"daily_cap {self.daily_cap} > allowed {allowed_cap(self.u_start, self.prior_calls)}")
            self.reset_attach_rows()
            self.save()  # dry-run은 저장된 매니페스트를 본다
            plan = plan_dry_run(self.paths, self.end_de)
            if not plan["within_budget"]:
                raise StopRun(f"dry_run_total_max={plan['total_max']} exceeds budget "
                              f"(prior={self.prior_calls}, u={self.u_start})")
            self.stage1()
            self.recheck_before_stage2()
            self.stage2()
        except StopRun as stop:
            self.stopped = stop.reason
            logger.error("T-71 stopped: %s", stop.reason)
        finally:
            self.save()
        return 2 if self.stopped else 0

    # ---- 저장 ---------------------------------------------------------------
    def ordered_rows(self) -> list[dict[str, Any]]:
        return [self.rows[(c["corp_code"], fy)] for c in self.companies for fy in self.years]

    def run_record(self) -> dict[str, Any]:
        u_end = self.cc.usage_today()
        return {"started_at": self.started_at, "ended_at": now_kst(), "u_start": self.u_start, "u_end": u_end,
                "daily_cap": self.daily_cap, "calls": self.cc.calls, "list_calls": self.cc.list_calls,
                "doc_calls": self.cc.doc_calls, "usage_delta": u_end - self.u_start,
                "usage_matches_log": (u_end - self.u_start) == self.cc.calls, "stopped": self.stopped,
                "log": self.log_path.name}

    def save(self) -> None:
        rows = self.ordered_rows()
        runs = self.prior_runs + [self.run_record()]
        _atomic_write(self.paths.manifest, _jsonl(rows))
        _atomic_write(self.paths.toc_file, json.dumps(self.toc, ensure_ascii=False, indent=1, sort_keys=True).encode())
        _atomic_write(self.paths.rcept_list, rcept_list_bytes(rows))
        summary = build_summary(rows, self.toc, runs, self.md5, self.end_de, self.years, self.excluded)
        _atomic_write(self.paths.summary, json.dumps(summary, ensure_ascii=False, indent=2).encode("utf-8"))


def rcept_list_bytes(rows: list[dict[str, Any]]) -> bytes:
    rnos = sorted({r["rcept_no"] for r in rows if r["status"] == OK and r["parsed"] and r["rcept_no"]})
    return ("".join(f"{x}\n" for x in rnos)).encode("utf-8")


def build_summary(rows: list[dict[str, Any]], toc: dict[str, Any], runs: list[dict[str, Any]], md5: str,
                  end_de: date, years: list[int], excluded: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    table: dict[str, dict[str, int]] = {str(y): {s: 0 for s in (OK, NOT_FOUND, FAILED, SKIPPED)} for y in years}
    for r in rows:
        table[str(r["fiscal_year"])][r["status"]] += 1
    ok = [r for r in rows if r["status"] == OK]
    toc_counts = {"MATCH": 0, "MISMATCH": 0, "NA": 0}
    for r in ok:
        if r["toc_check"] in toc_counts:
            toc_counts[r["toc_check"]] += 1
    fb: dict[str, int] = {}
    for r in ok:
        if r["fallback_reason"]:
            fb[r["fallback_reason"]] = fb.get(r["fallback_reason"], 0) + 1
    by_stratum: dict[str, int] = {}
    for r in ok:
        by_stratum[r["stratum"]] = by_stratum.get(r["stratum"], 0) + 1
    chars = [toc[r["rcept_no"]]["plain_chars"] for r in ok if r["rcept_no"] in toc and "plain_chars" in toc[r["rcept_no"]]]
    return {
        "manifest_version": MANIFEST_VERSION, "rows": len(rows), "universe_md5_8": md5[:8],
        "list_end_de": end_de.isoformat(), "status_by_year": table,
        "corrections": sum(1 for r in ok if r["is_correction"]),
        "fallbacks": sum(1 for r in ok if r["fallback_reason"]), "fallback_by_reason": fb,
        "toc_check": toc_counts, "ok_by_stratum": by_stratum,
        "plain_chars": {"count": len(chars), "median": statistics.median(chars) if chars else None,
                        "max": max(chars) if chars else None},
        "dart_calls_log_sum": sum(int(r.get("calls", 0)) for r in runs),
        "u_first_start": runs[0]["u_start"] if runs else None, "u_last_end": runs[-1]["u_end"] if runs else None,
        "attach_correction_excluded": {"count": len(excluded or []), "rows": excluded or []},
        "runs": runs,
    }


# ---------------------------------------------------------------------------
# --check: 캐시 원문으로 대목차 검사만 다시 (DART 0)
# ---------------------------------------------------------------------------
def recheck_all(paths: Paths) -> dict[str, int]:
    rows, summary, toc = load_state(paths)
    companies, years, md5 = load_universe(paths.universe)
    counts = {"MATCH": 0, "MISMATCH": 0, "NA": 0}
    for r in rows.values():
        if r["status"] != OK or not r["rcept_no"]:
            continue
        zp = cache_path(paths.cache_dir, "document", {"rcept_no": r["rcept_no"]}, ".zip")
        doc = ParsedDoc.model_validate_json((paths.docs_dir / f"{r['rcept_no']}.json").read_text(encoding="utf-8"))
        tc = check_toc(zp.read_bytes(), doc)
        toc[r["rcept_no"]] = {**tc.to_dict(), "plain_chars": len(plain_text(doc))}
        r["toc_check"] = tc.status
        r["fallback_reason"] = tc.fallback_reason
        counts[tc.status] += 1
    ordered = [rows[(c["corp_code"], fy)] for c in companies for fy in years if (c["corp_code"], fy) in rows]
    end_de = date.fromisoformat(summary.get("list_end_de", date.today().isoformat()))
    _atomic_write(paths.manifest, _jsonl(ordered))
    _atomic_write(paths.toc_file, json.dumps(toc, ensure_ascii=False, indent=1, sort_keys=True).encode())
    s = build_summary(ordered, toc, summary.get("runs", []), md5, end_de, years,
                      summary.get("attach_correction_excluded", {}).get("rows", []))
    _atomic_write(paths.summary, json.dumps(s, ensure_ascii=False, indent=2).encode("utf-8"))
    return counts


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="F-05 유니버스 원문 수집 (T-71)")
    ap.add_argument("--universe", type=Path, help="기본 {data_dir}/normalized/universe/m2_universe.json")
    ap.add_argument("--daily-cap", type=int, help="min(18000, u + 2200 - 이미 쓴 T-71 호출 수) 이하")
    ap.add_argument("--end-de", type=date.fromisoformat, help="목록 조회 종료일(기본: 이전 실행값, 없으면 오늘)")
    ap.add_argument("--dry-run", action="store_true", help="DART 0회, 캐시만 보고 최대 호출 수 출력")
    ap.add_argument("--check", action="store_true", help="DART 0회, 수집된 문서에 대목차 검사만 다시")
    args = ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")

    from kgraph.common.config import get_settings

    settings = get_settings()
    paths = Paths.from_data_dir(Path(settings.data_dir), args.universe)
    _, prev, _ = load_state(paths)
    end_de = args.end_de or (date.fromisoformat(prev["list_end_de"]) if prev.get("list_end_de") else date.today())

    if args.check:
        print(json.dumps(recheck_all(paths), ensure_ascii=False))
        return 0
    if args.dry_run:
        plan = plan_dry_run(paths, end_de)
        stamp = datetime.now(KST).strftime("%Y%m%d_%H%M%S")
        paths.work_dir.mkdir(parents=True, exist_ok=True)
        (paths.work_dir / f"dry_run_{stamp}.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(plan, ensure_ascii=False))
        return 0 if plan["within_budget"] else 2
    if args.daily_cap is None or args.daily_cap <= 0 or args.daily_cap > DAILY_MAX:
        ap.error("--daily-cap (1..18000) is required for a DART run")

    from kgraph.ingest.dart.client import DartClient

    with DartClient(settings, paths.cache_dir, daily_limit=args.daily_cap, usage_path=paths.usage_path) as client:
        run = UniverseDocsRun(paths, client, daily_cap=args.daily_cap, end_de=end_de)
        code = run.run()
    print(json.dumps(run.run_record(), ensure_ascii=False))
    return code


if __name__ == "__main__":
    sys.exit(main())
