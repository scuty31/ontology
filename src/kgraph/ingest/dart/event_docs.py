"""F-05 백테스트 사건 시점 FY2022 사업보고서 원문 수집 (T-115, 캔버스 `docs/specs/T-115.md`).

흐름
1. 선택 단계: 유니버스 455사의 공시 목록은 저장된 캐시만 읽고(호출 0), 위니아 목록만 DART로 조회한다.
   회사 x 사건마다 `rcept_dt <= cutoff`인 공시 중에서 `universe_docs.select_filing`으로 FY2022 사업보고서를 고른다.
2. 원문 단계: 서로 다른 접수번호마다 `fetch_document` -> `parse_document` -> `save_parsed`(새 파일만) -> `check_toc`.
3. `documents_fy2022.*`(매니페스트·selection·접수번호 목록·요약) 저장.

DART 호출은 이 CLI로만 한다. 상한은 470회(재시도·오류 포함, 재실행 누계)이며 `DartClient.daily_limit`로 강제한다.
멈춤 조건(요청 제한, 인증 오류, 연속 실패 3건, 누적 실패 5건)이 걸리면 결과를 저장하고 종료 코드 2로 끝난다.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import sys
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Any

from kgraph.ingest.dart.doc_check import check_toc, fallback_reason
from kgraph.ingest.dart.document import (
    cache_path,
    fetch_document,
    is_fallback,
    parse_document,
    plain_text,
    save_parsed,
)
from kgraph.ingest.dart.errors import DartApiError, DartAuthError, DartRateLimitError
from kgraph.ingest.dart.filings import FilingMeta, list_filings, report_prefixes
from kgraph.ingest.dart.universe_docs import (
    DAILY_MAX,
    FAILED,
    KST,
    LIST_BGN,
    NOT_FOUND,
    OK,
    PBLNTF_TY,
    SKIPPED,
    CountingClient,
    StopRun,
    _atomic_write,
    _jsonl,
    load_universe,
    new_row,
    now_kst,
    read_usage,
    select_filing,
)

logger = logging.getLogger(__name__)

FISCAL_YEAR = 2022
BUDGET = 470                  # 이 작업의 누계 상한(재시도·오류 포함)
MAX_CONSEC_FAIL = 3
MAX_TOTAL_FAIL = 5
TOC_BAD_LIMIT = 0.02          # P6: 대목차 MISMATCH + 폴백

CASES: tuple[tuple[str, str, date], ...] = (
    ("winia_2023", "00300557", date(2023, 10, 3)),
    ("taeyoung_2023", "00153861", date(2023, 12, 27)),
    ("sambu_2025", "00125974", date(2025, 2, 23)),
)
WINIA = {"corp_code": "00300557", "name_ko": "위니아", "stratum": "backtest"}
WINIA_END_DE = date(2025, 2, 23)

# P1: 실제 수집 전에 재현해야 하는 값(유니버스 선택분)
EXPECTED_SELECTED = 446
EXPECTED_SHA16 = "acd7d72458377206"


def select_as_of(filings: list[FilingMeta], fy: int, cutoff: date) -> tuple[FilingMeta | None, FilingMeta | None]:
    """R2: `rcept_dt <= cutoff`만 남겨 `select_filing`에 넘긴다. 반환 형식은 `select_filing`과 같다."""
    return select_filing([f for f in filings if f.rcept_dt <= cutoff], fy)


def sha16(rcept_nos: list[str]) -> str:
    return hashlib.sha256("\n".join(sorted(rcept_nos)).encode("utf-8")).hexdigest()[:16]


@dataclass
class Paths:
    universe: Path
    cache_dir: Path
    docs_dir: Path
    manifest_dir: Path
    work_dir: Path
    usage_path: Path
    m2_summary: Path

    @property
    def manifest(self) -> Path:
        return self.manifest_dir / "documents_fy2022.manifest.jsonl"

    @property
    def selection(self) -> Path:
        return self.manifest_dir / "documents_fy2022.selection.jsonl"

    @property
    def rcept_list(self) -> Path:
        return self.manifest_dir / "documents_fy2022.rcept_list.txt"

    @property
    def summary(self) -> Path:
        return self.manifest_dir / "documents_fy2022.summary.json"

    @classmethod
    def from_data_dir(cls, data_dir: Path) -> "Paths":
        d = Path(data_dir)
        m = d / "normalized" / "manifests"
        return cls(
            universe=d / "normalized" / "universe" / "m2_universe.json",
            cache_dir=d / "raw" / "dart",
            docs_dir=d / "normalized" / "docs",
            manifest_dir=m,
            work_dir=d / "work" / "t115",
            usage_path=d / "cache" / "dart_usage.json",
            m2_summary=m / "documents_m2.manifest_summary.json",
        )


class CacheMissError(RuntimeError):
    """R3: 유니버스 목록 캐시가 없다. 호출하지 않고 멈춘다."""


class CacheOnlyListClient:
    """`list_filings`용 읽기 전용 클라이언트. 네트워크를 쓰지 않는다."""

    def __init__(self, cache_dir: Path):
        self.cache_dir = Path(cache_dir)

    def get_json(self, endpoint: str, params: dict, use_cache: bool = True) -> dict:
        path = cache_path(self.cache_dir, endpoint, params, ".json")
        if not path.exists():
            raise CacheMissError(f"list cache missing corp_code={params.get('corp_code')} page={params.get('page_no')}")
        return json.loads(path.read_bytes().decode("utf-8"))


def list_end_de(paths: Paths) -> date:
    """유니버스 목록 조회의 종료일 = T-71 실행값(읽기만)."""
    return date.fromisoformat(json.loads(paths.m2_summary.read_text(encoding="utf-8"))["list_end_de"])


def universe_companies(paths: Paths) -> tuple[list[dict[str, Any]], str]:
    companies, _, md5 = load_universe(paths.universe)
    if any(c["corp_code"] == WINIA["corp_code"] for c in companies):
        raise ValueError("winia is unexpectedly part of the universe")
    return companies, md5


def read_universe_filings(paths: Paths, companies: list[dict[str, Any]]) -> dict[str, list[FilingMeta]]:
    client = CacheOnlyListClient(paths.cache_dir)
    end_de = list_end_de(paths)
    return {c["corp_code"]: list_filings(client, c["corp_code"], LIST_BGN, end_de, PBLNTF_TY) for c in companies}


def select_all(companies: list[dict[str, Any]], filings: dict[str, list[FilingMeta]]
               ) -> dict[tuple[str, str], FilingMeta | None]:
    """(corp_code, case_id) -> 고른 공시(없으면 None). `filings`에 없는 회사는 뺀다."""
    out: dict[tuple[str, str], FilingMeta | None] = {}
    for c in companies:
        cc = c["corp_code"]
        if cc not in filings:
            continue
        for case_id, _, cutoff in CASES:
            out[(cc, case_id)] = select_as_of(filings[cc], FISCAL_YEAR, cutoff)[0]
    return out


def _doc_zip_cached(cache_dir: Path, rcept_no: str) -> bool:
    return cache_path(cache_dir, "document", {"rcept_no": rcept_no}, ".zip").exists()


def run_log_calls(work_dir: Path) -> int:
    """실행 로그의 호출(시도) 합. 중간에 죽은 실행도 센다."""
    total = 0
    for f in sorted(Path(work_dir).glob("run_*.log")):
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.strip():
                total += int(json.loads(line).get("attempts", 0))
    return total


def load_summary(paths: Paths) -> dict[str, Any]:
    return json.loads(paths.summary.read_text(encoding="utf-8")) if paths.summary.exists() else {}


def prior_calls(paths: Paths) -> int:
    """이 작업이 이미 쓴 호출(로그 합과 요약 누계 중 큰 값)."""
    runs = load_summary(paths).get("runs", [])
    return max(run_log_calls(paths.work_dir), sum(int(r.get("calls", 0)) for r in runs))


def allowed_cap(u: int, prior: int) -> int:
    """R8: min(18000, u + 470 - 이미 쓴 호출)."""
    return min(DAILY_MAX, u + BUDGET - prior)


def plan_dry_run(paths: Paths, today: date | None = None) -> dict[str, Any]:
    """DART 0회. 유니버스 선택분과 받을 원문 수·해시를 센다. 위니아 목록은 캐시가 있을 때만 포함한다."""
    companies, md5 = universe_companies(paths)
    filings = read_universe_filings(paths, companies)
    picks = select_all(companies, filings)
    selected = sorted({p.rcept_no for p in picks.values() if p is not None})
    to_fetch = [r for r in selected if not _doc_zip_cached(paths.cache_dir, r)]

    winia_list_cached = True
    winia_docs: list[str] = []
    try:
        wf = list_filings(CacheOnlyListClient(paths.cache_dir), WINIA["corp_code"], LIST_BGN, WINIA_END_DE, PBLNTF_TY)
        wp = select_all([WINIA], {WINIA["corp_code"]: wf})
        winia_docs = sorted({p.rcept_no for p in wp.values() if p is not None})
    except CacheMissError:
        winia_list_cached = False
    winia_fetch = (len([r for r in winia_docs if not _doc_zip_cached(paths.cache_dir, r)])
                   if winia_list_cached else len(CASES))
    winia_list_calls = 0 if winia_list_cached else 1

    u = read_usage(paths.usage_path, today)
    prior = prior_calls(paths)
    total_max = len(to_fetch) + winia_list_calls + winia_fetch
    return {
        "universe_md5_8": md5[:8], "companies": len(companies), "list_end_de": list_end_de(paths).isoformat(),
        "companies_with_pick": len({cc for (cc, _), p in picks.items() if p is not None}),
        "universe_ok_rows": sum(1 for p in picks.values() if p is not None),
        "universe_not_found_rows": sum(1 for p in picks.values() if p is None),
        "selected_docs": len(selected), "docs_to_fetch": len(to_fetch), "selected_sha16": sha16(selected),
        "winia_list_cached": winia_list_cached, "winia_list_calls": winia_list_calls,
        "winia_docs_to_fetch_max": winia_fetch, "calls_max": total_max,
        "u": u, "prior_calls": prior, "allowed_daily_cap": allowed_cap(u, prior), "budget": BUDGET,
        "within_budget": total_max <= BUDGET - prior and u + total_max <= DAILY_MAX,
        "api_calls": 0,
    }


class EventDocsRun:
    def __init__(self, paths: Paths, client: Any, *, stamp: str | None = None, save_every: int = 25):
        self.paths = paths
        self.stamp = stamp or datetime.now(KST).strftime("%Y%m%d_%H%M%S")
        self.log_path = paths.work_dir / f"run_{self.stamp}.log"
        self.prior = prior_calls(paths)  # 이번 로그를 만들기 전에 센다
        self.cc = CountingClient(client, self.log_path)
        self.save_every = save_every
        self.companies, self.md5 = universe_companies(paths)
        self.all_companies = sorted(self.companies + [WINIA], key=lambda c: c["corp_code"])
        self.prior_runs: list[dict[str, Any]] = list(load_summary(paths).get("runs", []))
        self.u_start = client.usage_today()
        self.daily_limit = getattr(client, "daily_limit", None)
        self.picks: dict[tuple[str, str], FilingMeta | None] = {}
        self.winia_listed = False
        self.winia_list_failed = False
        self.rows: dict[str, dict[str, Any]] = {}       # rcept_no -> 매니페스트 행
        self.prev_rows: dict[str, dict[str, Any]] = {}
        if paths.manifest.exists():
            for line in paths.manifest.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    r = json.loads(line)
                    self.prev_rows[r["rcept_no"]] = r
        self.toc: dict[str, dict[str, Any]] = dict(load_summary(paths).get("toc_by_rcept", {}))
        self.consec_fail = 0
        self.total_fail = 0
        self.stopped: str | None = None
        self.started_at = now_kst()
        self.existing_docs_kept: list[str] = []

    # ---- 멈춤 조건 ----------------------------------------------------------
    def _used_total(self) -> int:
        return self.prior + self.cc.calls

    def _fail(self) -> None:
        self.consec_fail += 1
        self.total_fail += 1
        if self.consec_fail >= MAX_CONSEC_FAIL:
            raise StopRun(f"consecutive_failures={self.consec_fail}")
        if self.total_fail >= MAX_TOTAL_FAIL:
            raise StopRun(f"total_failures={self.total_fail}")

    @staticmethod
    def _error_kind(exc: Exception) -> str:
        if isinstance(exc, DartAuthError):
            return "AUTH"
        if isinstance(exc, DartRateLimitError):
            return "DAILY_CAP" if "daily limit" in str(exc) else "RATE_LIMIT"
        return "NETWORK" if "failed after" in str(exc) else "API"

    # ---- 1단계: 선택 ---------------------------------------------------------
    def select(self) -> None:
        filings = read_universe_filings(self.paths, self.companies)  # 캐시만. 없으면 CacheMissError
        self.picks = select_all(self.companies, filings)
        self.cc.ctx = {"stage": 1, "corp_code": WINIA["corp_code"]}
        try:
            wf = list_filings(self.cc, WINIA["corp_code"], LIST_BGN, WINIA_END_DE, PBLNTF_TY)
        except (DartRateLimitError, DartAuthError) as exc:
            self.winia_list_failed = True
            raise StopRun(f"{type(exc).__name__} status={getattr(exc, 'status', None)}") from None
        except DartApiError:
            self.winia_list_failed = True
            self._fail()
            return
        self.consec_fail = 0
        self.winia_listed = True
        self.picks.update(select_all([WINIA], {WINIA["corp_code"]: wf}))

    # ---- 매니페스트 행 --------------------------------------------------------
    def build_rows(self) -> None:
        names = {c["corp_code"]: c for c in self.all_companies}
        for (cc, case_id), pick in self.picks.items():
            if pick is None:
                continue
            row = self.rows.get(pick.rcept_no)
            if row is None:
                row = new_row(names[cc], FISCAL_YEAR)
                row.update(
                    rcept_no=pick.rcept_no, report_nm=pick.report_nm, rcept_dt=pick.rcept_dt.isoformat(),
                    corp_name=pick.corp_name or row["corp_name"], is_correction=bool(report_prefixes(pick.report_nm)),
                    list_pages=1, list_from_cache=cc != WINIA["corp_code"], case_ids=[],
                )
                self.rows[pick.rcept_no] = row
            row["case_ids"].append(case_id)
        order = [c[0] for c in CASES]
        for rno, row in list(self.rows.items()):
            row["case_ids"].sort(key=order.index)
            if self._is_done(rno):  # 이전 실행에서 끝낸 행은 그대로 둔다(중간에 멈춰도 SKIPPED로 덮지 않는다)
                self.rows[rno] = {**self.prev_rows[rno], "case_ids": row["case_ids"]}

    def _is_done(self, rno: str) -> bool:
        prev = self.prev_rows.get(rno)
        return bool(prev and prev.get("status") == OK and prev.get("parsed") and rno in self.toc
                    and (self.paths.docs_dir / f"{rno}.json").exists())

    # ---- 2단계: 원문 ---------------------------------------------------------
    def fetch(self) -> None:
        todo = [rno for rno in sorted(self.rows) if not self._is_done(rno)]
        need = sum(1 for r in todo if not _doc_zip_cached(self.paths.cache_dir, r))
        if self._used_total() + need > BUDGET:
            raise StopRun(f"precheck used={self._used_total()} need_docs={need} > {BUDGET}")
        for n, rno in enumerate(todo, 1):
            row = self.rows[rno]
            self.cc.ctx = {"stage": 2, "corp_code": row["corp_code"], "rcept_no": rno}
            before = self.cc.doc_calls
            try:
                raw = fetch_document(self.cc, rno)
            except (DartRateLimitError, DartAuthError) as exc:
                row.update(status=FAILED, error_kind=self._error_kind(exc),
                           attempts=self.cc.doc_calls - before, called_at=now_kst())
                raise StopRun(f"{type(exc).__name__} status={getattr(exc, 'status', None)}") from None
            except DartApiError as exc:
                row.update(status=FAILED, error_kind=self._error_kind(exc),
                           attempts=self.cc.doc_calls - before, called_at=now_kst())
                self._fail()
                continue
            self.consec_fail = 0
            attempts = self.cc.doc_calls - before
            doc = parse_document(raw, rno)
            if (self.paths.docs_dir / f"{rno}.json").exists():   # R7: 기존 파일은 덮어쓰지 않는다
                self.existing_docs_kept.append(rno)
            else:
                save_parsed(doc, self.paths.docs_dir)
            tc = check_toc(raw, doc)
            self.toc[rno] = {**tc.to_dict(), "plain_chars": len(plain_text(doc))}
            row.update(status=OK, parsed=True, doc_from_cache=attempts == 0, attempts=attempts,
                       fallback_reason=fallback_reason(raw, doc) if is_fallback(doc) else None,
                       toc_check=tc.status, error_kind=None, called_at=now_kst())
            if self._used_total() > BUDGET:
                raise StopRun(f"budget_exceeded used={self._used_total()}")
            if n % self.save_every == 0:
                self.save()

    # ---- 실행 ---------------------------------------------------------------
    def run(self) -> int:
        """종료 코드: 0 완료, 2 멈춤 조건."""
        try:
            if self.daily_limit is not None and self.daily_limit > allowed_cap(self.u_start, self.prior):
                raise StopRun(f"daily_limit {self.daily_limit} > allowed {allowed_cap(self.u_start, self.prior)}")
            self.select()
            self.build_rows()
            self.fetch()
        except StopRun as stop:
            self.stopped = stop.reason
            logger.error("T-115 stopped: %s", stop.reason)
        except CacheMissError as exc:
            self.stopped = f"cache_miss: {exc}"
            logger.error("T-115 stopped: %s", self.stopped)
        finally:
            if self.picks:
                if not self.rows:
                    self.build_rows()
                self.save()
            else:
                self._save_summary([], [])
        return 2 if self.stopped else 0

    # ---- 저장 ---------------------------------------------------------------
    def selection_rows(self) -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = []
        for c in self.all_companies:
            cc = c["corp_code"]
            for case_id, _, cutoff in CASES:
                pick = self.picks.get((cc, case_id))
                if pick is not None:
                    status = self.rows[pick.rcept_no]["status"]
                elif (cc, case_id) in self.picks:
                    status = NOT_FOUND
                else:   # 목록을 읽지 못한 회사(위니아)
                    status = FAILED if self.winia_list_failed else SKIPPED
                out.append({"corp_code": cc, "case_id": case_id, "cutoff": cutoff.isoformat(), "status": status,
                            "rcept_no": pick.rcept_no if pick else None,
                            "rcept_dt": pick.rcept_dt.isoformat() if pick else None})
        return out

    def run_record(self) -> dict[str, Any]:
        u_end = self.cc.usage_today()
        return {"started_at": self.started_at, "ended_at": now_kst(), "u_start": self.u_start, "u_end": u_end,
                "daily_limit": self.daily_limit, "calls": self.cc.calls, "list_calls": self.cc.list_calls,
                "doc_calls": self.cc.doc_calls, "usage_delta": u_end - self.u_start,
                "usage_matches_log": (u_end - self.u_start) == self.cc.calls, "stopped": self.stopped,
                "existing_docs_kept": len(self.existing_docs_kept), "log": self.log_path.name}

    def save(self) -> None:
        manifest = [self.rows[r] for r in sorted(self.rows)]
        selection = self.selection_rows()
        _atomic_write(self.paths.manifest, _jsonl(manifest))
        _atomic_write(self.paths.selection, _jsonl(selection))
        rcepts = [r["rcept_no"] for r in manifest if r["status"] == OK and r["parsed"]]
        _atomic_write(self.paths.rcept_list, "".join(f"{x}\n" for x in rcepts).encode("utf-8"))
        self._save_summary(manifest, selection)

    def _save_summary(self, manifest: list[dict[str, Any]], selection: list[dict[str, Any]]) -> None:
        runs = self.prior_runs + [self.run_record()]
        summary = build_summary(manifest, selection, self.toc, runs, self.md5)
        _atomic_write(self.paths.summary, json.dumps(summary, ensure_ascii=False, indent=2).encode("utf-8"))


def _count(rows: list[dict[str, Any]]) -> dict[str, int]:
    out = {s: 0 for s in (OK, NOT_FOUND, FAILED, SKIPPED)}
    for r in rows:
        out[r["status"]] += 1
    return out


def build_summary(manifest: list[dict[str, Any]], selection: list[dict[str, Any]], toc: dict[str, Any],
                  runs: list[dict[str, Any]], md5: str) -> dict[str, Any]:
    ok = [r for r in manifest if r["status"] == OK]
    mismatch = sorted(r["rcept_no"] for r in ok if r["toc_check"] == "MISMATCH")
    fallbacks = sorted(r["rcept_no"] for r in ok if r["fallback_reason"])
    bad = len(set(mismatch) | set(fallbacks))
    toc_counts = {"MATCH": 0, "MISMATCH": 0, "NA": 0}
    for r in ok:
        if r["toc_check"] in toc_counts:
            toc_counts[r["toc_check"]] += 1
    universe = [r for r in selection if r["corp_code"] != WINIA["corp_code"]]
    return {
        "task": "T-115", "fiscal_year": FISCAL_YEAR, "universe_md5_8": md5[:8], "documents": len(manifest),
        "document_status": _count(manifest), "selection_rows": len(selection),
        "selection_universe": _count(universe),
        "selection_winia": [r for r in selection if r["corp_code"] == WINIA["corp_code"]],
        "toc_check": toc_counts, "mismatch": mismatch, "fallbacks": fallbacks,
        "toc_bad_ratio": (bad / len(ok)) if ok else 0.0, "toc_bad_over_limit": bool(ok) and bad / len(ok) > TOC_BAD_LIMIT,
        "dart_calls_log_sum": sum(int(r.get("calls", 0)) for r in runs),
        "runs": runs, "toc_by_rcept": toc,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="F-05 백테스트 FY2022 사업보고서 원문 수집 (T-115)")
    ap.add_argument("--dry-run", action="store_true", help="DART 0회, 캐시만 보고 선택 수·해시 출력")
    ap.add_argument("--daily-cap", type=int, help="DartClient 일 상한(허용치보다 크면 허용치로 낮춘다)")
    args = ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    for name in ("httpx", "httpcore"):
        logging.getLogger(name).setLevel(logging.WARNING)
    if args.daily_cap is not None and args.daily_cap <= 0:
        ap.error("--daily-cap must be positive")

    from kgraph.common.config import get_settings

    settings = get_settings()
    paths = Paths.from_data_dir(Path(settings.data_dir))
    try:
        plan = plan_dry_run(paths)
    except CacheMissError as exc:
        print(f"stopped: {exc}", file=sys.stderr)
        return 2

    reproduced = plan["selected_docs"] == EXPECTED_SELECTED and plan["selected_sha16"] == EXPECTED_SHA16
    plan["reproduced"] = reproduced
    stamp = datetime.now(KST).strftime("%Y%m%d_%H%M%S")
    if args.dry_run:
        paths.work_dir.mkdir(parents=True, exist_ok=True)
        (paths.work_dir / f"dry_run_{stamp}.json").write_text(
            json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(plan, ensure_ascii=False))
        return 0 if reproduced and plan["within_budget"] else 2
    if not reproduced:  # P1: 다르면 DART를 부르지 않는다
        print(f"stopped: selection differs (docs={plan['selected_docs']} sha16={plan['selected_sha16']})",
              file=sys.stderr)
        return 2

    from kgraph.ingest.dart.client import DartClient

    limit = plan["allowed_daily_cap"]
    if args.daily_cap is not None:
        limit = min(limit, args.daily_cap)
    with DartClient(settings, paths.cache_dir, daily_limit=limit, usage_path=paths.usage_path) as client:
        run = EventDocsRun(paths, client, stamp=stamp)
        code = run.run()
    print(json.dumps(run.run_record(), ensure_ascii=False))
    return code


if __name__ == "__main__":
    sys.exit(main())
