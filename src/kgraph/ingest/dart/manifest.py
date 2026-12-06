"""F-03 M2 확장: 수집 매니페스트(C-6)와 열린 관계 원인 분류 (T-52).

- 매니페스트 = 수집 기록이다. 그래프에 적재하지 않고 스키마·valid_to 규칙을 바꾸지 않는다(R5).
- 단위: (corp_code, endpoint, bsns_year, reprt_code) 1행. 행 집합 = 유니버스 U x 2 엔드포인트.
- 회사별 `ownership_{year}.parts/{corp}.meta.json` 의 `endpoints` 값으로 만든다(재개·캐시 재생성 같은 경로).
- 열린 관계는 F-09 valid_to 규칙(범위 키 (filer_id, api_endpoint, rel_type), 순서 (basis_date, rcept_no))을
  파일만으로 재현한다. F-09 코드는 호출하지 않는다.

CLI: python -m kgraph.ingest.dart.manifest classify --base-year 2022 --manifests 2022=<경로> 2025=<경로>
         --relations <관계.jsonl>... --evidence <근거.jsonl>... --out <리포트.json>
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from collections.abc import Iterable, Iterator
from datetime import datetime
from pathlib import Path
from typing import Literal

from pydantic import BaseModel

from kgraph.ingest.dart.ownership import (
    EP_INVESTMENT, EP_MAJOR, INTERRUPT_FILE, _atomic_write_text, _blank_ep,
)

ManifestStatus = Literal["OK", "EMPTY", "NOT_TARGET", "SKIPPED", "FAILED"]
ENDPOINTS = (EP_MAJOR, EP_INVESTMENT)   # 정렬 순서(알파벳): hyslrSttus < otrCprInvstmntSttus
_MARKET_TO_CLS = {"KOSPI": "Y", "KOSDAQ": "K", "KONEX": "N", "UNKNOWN": "E"}
STATUSES = ("OK", "EMPTY", "NOT_TARGET", "SKIPPED", "FAILED")


class ManifestRow(BaseModel):          # JSONL 1줄 = 1행
    manifest_version: Literal["1"] = "1"
    target_set_id: str
    corp_code: str
    stock_code: str | None
    corp_cls: str | None
    endpoint: Literal["otrCprInvstmntSttus", "hyslrSttus"]
    bsns_year: int
    reprt_code: str
    status: ManifestStatus
    dart_status: str | None = None
    reason: str | None = None
    error_kind: str | None = None
    error_message: str | None = None
    attempts: int = 0
    rcept_nos: list[str] = []
    source_rows: int = 0
    relation_rows: int = 0
    skipped_rows: dict[str, int] = {}
    called_at: datetime | None = None   # KST(+09:00) ISO 8601
    from_cache: bool = False


# --------------------------------------------------------------------------- 매니페스트 생성
def _corp_code(u: dict) -> str:
    return str(u.get("corp_code") or u["entity_id"])


def _corp_cls(u: dict) -> str | None:
    return u.get("corp_cls") or _MARKET_TO_CLS.get(str(u.get("market")))


def _stem(bsns_year: int, reprt_code: str) -> str:
    return f"ownership_{bsns_year}" + ("" if reprt_code == "11011" else f"_{reprt_code}")


def _read_json(path: Path) -> dict | None:
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return d if isinstance(d, dict) else None


def _legacy_endpoints(meta: dict) -> dict[str, dict]:
    """T-52 이전 meta(endpoints 없음)에서 최대한 복원. 응답 status 원문·호출 정보는 알 수 없다."""
    out = {}
    sh, inv = int(meta.get("sh_rows") or 0), int(meta.get("inv_rows") or 0)
    e = _blank_ep("OK" if sh else "EMPTY")
    e["source_rows"] = sh
    out[EP_MAJOR] = e
    if sh:
        e = _blank_ep("OK" if inv else "EMPTY")
        e["source_rows"] = inv
    else:
        e = {**_blank_ep("SKIPPED"), "reason": "hyslr_013"}
    out[EP_INVESTMENT] = e
    return out


def build_manifest(parts_dir: Path, universe: list[dict], targets: set[str], bsns_year: int,
                   reprt_code: str = "11011", *, target_set_id: str) -> Iterator[ManifestRow]:
    """유니버스 U 전체 x 2 엔드포인트 행을 (corp_code, endpoint) 순으로 만든다.

    - T 밖 회사: NOT_TARGET(reason="not_in_target_set").
    - T 안인데 meta 가 없는 회사(한도·인증으로 중단돼 미처리): FAILED, error_kind=_interrupt.json 의 값, attempts=0.
    - 그 밖에는 meta["endpoints"][endpoint] 값을 그대로 쓴다.
    """
    parts_dir = Path(parts_dir)
    interrupt = _read_json(parts_dir / INTERRUPT_FILE) or {}
    for u in sorted(universe, key=_corp_code):
        cc = _corp_code(u)
        base = dict(target_set_id=target_set_id, corp_code=cc, stock_code=u.get("stock_code") or None,
                    corp_cls=_corp_cls(u), bsns_year=bsns_year, reprt_code=reprt_code)
        meta = _read_json(parts_dir / f"{cc}.meta.json") if cc in targets else None
        eps: dict[str, dict] | None = None
        if meta is not None:
            eps = meta.get("endpoints") or _legacy_endpoints(meta)
        for ep in ENDPOINTS:
            if cc not in targets:
                yield ManifestRow(**base, endpoint=ep, status="NOT_TARGET", reason="not_in_target_set")
            elif eps is None or ep not in eps:
                kind = interrupt.get("error_kind") or "API"
                msg = interrupt.get("error_message") if interrupt else "처리 기록 없음(미처리)"
                yield ManifestRow(**base, endpoint=ep, status="FAILED", reason=kind, error_kind=kind,
                                  error_message=msg, attempts=0)
            else:
                yield ManifestRow(**base, endpoint=ep, **eps[ep])


def write_manifest(rows: Iterable[ManifestRow], out_dir: Path, bsns_year: int, summary_extra: dict,
                   reprt_code: str = "11011") -> tuple[Path, Path]:
    """`ownership_{year}.manifest.jsonl`(정렬: corp_code, endpoint) + `.manifest_summary.json`. 원자적 기록."""
    out_dir = Path(out_dir)
    rows = sorted(rows, key=lambda r: (r.corp_code, r.endpoint))
    stem = _stem(bsns_year, reprt_code)
    mpath, spath = out_dir / f"{stem}.manifest.jsonl", out_dir / f"{stem}.manifest_summary.json"
    _atomic_write_text(mpath, "".join(r.model_dump_json() + "\n" for r in rows))
    by_ep: dict[str, dict[str, int]] = {ep: {st: 0 for st in STATUSES} for ep in ENDPOINTS}
    kinds: dict[str, int] = defaultdict(int)
    for r in rows:
        by_ep[r.endpoint][r.status] += 1
        if r.error_kind:
            kinds[r.error_kind] += 1
    summary = {
        "manifest_version": "1", "bsns_year": bsns_year, "reprt_code": reprt_code,
        "rows": len(rows),
        "status_by_endpoint": by_ep,
        "error_kind_counts": dict(sorted(kinds.items())),
        "network_calls": sum(r.attempts for r in rows),   # 행에 누적된 실제 네트워크 요청 수(재개 포함 누계)
        "cache_hits": sum(1 for r in rows if r.from_cache),
        "interrupted": False, "partial": False,
        **summary_extra,
    }
    _atomic_write_text(spath, json.dumps(summary, ensure_ascii=False, indent=2))
    return mpath, spath


def load_manifest(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


# --------------------------------------------------------------------------- 열린 관계 원인 분류
CLASS_LABELS = {
    "A": "미대상(NOT_TARGET)", "B": "빈 결과(EMPTY·SKIPPED)", "C": "실패(FAILED)",
    "D": "정상 무행(OK, relation_rows=0)", "E": "근거 있는데 열림(OK, relation_rows>=1)",
    "F": "매니페스트 행 없음(U 밖)",
}
GPT_D150 = {"open_relations": 7534, "open_companies": 397, "no_compare_companies": 352, "no_compare_relations": 7370}
GPT_D150_EP = {"open_relations_by_endpoint": {EP_INVESTMENT: 6485, EP_MAJOR: 1049},
               "no_compare_relations_by_endpoint": {EP_INVESTMENT: 6321, EP_MAJOR: 1049}}


def _classify_row(row: dict | None) -> str:
    if row is None:
        return "F"
    st = row["status"]
    if st == "NOT_TARGET":
        return "A"
    if st in ("EMPTY", "SKIPPED"):
        return "B"
    if st == "FAILED":
        return "C"
    return "D" if int(row.get("relation_rows") or 0) == 0 else "E"


def _read_jsonl(paths: Iterable[Path]) -> Iterator[dict]:
    for p in paths:
        with open(p, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    yield json.loads(line)


def classify_open_relations(relations_files: list[Path], evidence_files: list[Path],
                            manifests: dict[int, Path], base_year: int) -> dict:
    """열린 base_year 관계를 base_year 다음으로 큰 연도 매니페스트(compare_year)로 분류한다.

    열림 = 관계의 범위 키 (filer_id, api_endpoint, rel_type)(primary evidence = evidence_ids[0] 기준)에서
    (basis_date, rcept_no) 순으로 뒤에 오는 "관계 1개 이상 있는 보고서"가 없음(F-09 next_valid_to 와 같은 규칙).
    관계의 연도는 primary evidence 의 bsns_year.
    """
    later = sorted(y for y in manifests if y > base_year)
    if not later:
        raise ValueError(f"base_year {base_year} 다음 연도 매니페스트가 없다: {sorted(manifests)}")
    compare_year = later[0]
    ev = {e["evidence_id"]: e for e in _read_jsonl(evidence_files)}

    # 범위 키별 (basis_date, rcept_no) 최댓값, 관계별 (키, 쌍, 연도)
    max_pair: dict[tuple, tuple] = {}
    rels: list[tuple[tuple, tuple, int | None]] = []
    compare_filers: dict[str, set[str]] = defaultdict(set)   # filer -> 비교 연도에 근거가 있는 엔드포인트
    missing_evidence = 0
    for r in _read_jsonl(relations_files):
        e = ev.get((r.get("evidence_ids") or [None])[0])
        if e is None:
            missing_evidence += 1
            continue
        key = (e["filer_id"], e["api_endpoint"], r["rel_type"])
        pair = (r["basis_date"], e["rcept_no"])
        rels.append((key, pair, e.get("bsns_year")))
        if key not in max_pair or pair > max_pair[key]:
            max_pair[key] = pair
        if e.get("bsns_year") == compare_year:
            compare_filers[e["filer_id"]].add(e["api_endpoint"])

    open_by_scope: dict[tuple[str, str], int] = defaultdict(int)   # (filer, endpoint) -> 열린 base_year 관계 수
    for key, pair, yr in rels:
        if yr == base_year and pair == max_pair[key]:
            open_by_scope[(key[0], key[1])] += 1

    rows_cmp = {(r["corp_code"], r["endpoint"]): r for r in load_manifest(manifests[compare_year])}
    cls_cnt: dict[str, dict] = {c: {"scopes": 0, "relations": 0, "companies": set()} for c in CLASS_LABELS}
    cross: dict[str, dict[str, dict[str, int]]] = {c: {ep: {"scopes": 0, "relations": 0} for ep in ENDPOINTS}
                                                   for c in CLASS_LABELS}
    companies = []
    for (filer, ep), n in sorted(open_by_scope.items()):
        row = rows_cmp.get((filer, ep))
        c = _classify_row(row)
        cls_cnt[c]["scopes"] += 1
        cls_cnt[c]["relations"] += n
        cls_cnt[c]["companies"].add(filer)
        cross[c][ep]["scopes"] += 1
        cross[c][ep]["relations"] += n
        companies.append({"corp_code": filer, "corp_cls": (row or {}).get("corp_cls"), "endpoint": ep, "class": c,
                          "open_relations": n, "compare_status": (row or {}).get("status"),
                          "compare_reason": (row or {}).get("reason"),
                          "compare_relation_rows": (row or {}).get("relation_rows")})

    open_total = sum(open_by_scope.values())
    open_corps = {f for f, _ in open_by_scope}
    by_ep_total: dict[str, int] = defaultdict(int)
    for (f, ep), n in open_by_scope.items():
        by_ep_total[ep] += n

    # 비교 연도 근거(정규화 관계)가 두 엔드포인트 모두 없는 회사의 비교 연도 상태
    no_ev = sorted(f for f in open_corps if not compare_filers.get(f))
    no_ev_rel = {f: sum(n for (ff, _), n in open_by_scope.items() if ff == f) for f in no_ev}
    no_ev_by_ep: dict[str, int] = defaultdict(int)
    for (f, ep), n in open_by_scope.items():
        if f in no_ev_rel:
            no_ev_by_ep[ep] += n
    by_status: dict[str, dict[str, dict[str, int]]] = {ep: {} for ep in ENDPOINTS}
    by_combo: dict[str, dict[str, int]] = {}
    for f in no_ev:
        st = {ep: (rows_cmp.get((f, ep)) or {}).get("status", "ROW_MISSING") for ep in ENDPOINTS}
        combo = " / ".join(f"{'hyslr' if ep == EP_MAJOR else 'otr'}={st[ep]}" for ep in ENDPOINTS)
        e = by_combo.setdefault(combo, {"companies": 0, "open_relations": 0})
        e["companies"] += 1
        e["open_relations"] += no_ev_rel[f]
        for ep in ENDPOINTS:
            n = open_by_scope.get((f, ep), 0)
            if n:
                x = by_status[ep].setdefault(st[ep], {"companies": 0, "open_relations": 0})
                x["companies"] += 1
                x["open_relations"] += n

    classes = {c: {"label": CLASS_LABELS[c], "scopes": v["scopes"], "relations": v["relations"],
                   "companies": len(v["companies"])} for c, v in cls_cnt.items()}
    mine = {"open_relations": open_total, "open_companies": len(open_corps),
            "no_compare_companies": len(no_ev), "no_compare_relations": sum(no_ev_rel.values())}
    mine_ep = {"open_relations_by_endpoint": dict(by_ep_total), "no_compare_relations_by_endpoint": dict(no_ev_by_ep)}
    gpt_table = []
    for k, label in (("open_relations", "열린 FY%d 관계 수" % base_year), ("open_companies", "열린 관계가 있는 회사 수"),
                     ("no_compare_companies", "그중 FY%d 근거 없는 회사 수" % compare_year),
                     ("no_compare_relations", "그중 FY%d 근거 없는 회사의 열린 관계 수" % compare_year)):
        gpt_table.append({"item": label, "this_report": mine[k], "gpt_d150": GPT_D150[k],
                          "match": mine[k] == GPT_D150[k]})
    for k, label in (("open_relations_by_endpoint", "열린 관계 엔드포인트별"),
                     ("no_compare_relations_by_endpoint", "FY%d 근거 없는 회사 열린 관계 엔드포인트별" % compare_year)):
        for ep in (EP_INVESTMENT, EP_MAJOR):
            gpt_table.append({"item": f"{label} {ep}", "this_report": mine_ep[k].get(ep, 0),
                              "gpt_d150": GPT_D150_EP[k][ep], "match": mine_ep[k].get(ep, 0) == GPT_D150_EP[k][ep]})
    return {
        "base_year": base_year, "compare_year": compare_year,
        "definition": "열림 = 범위 키 (filer_id, api_endpoint, rel_type)에서 (basis_date, rcept_no) 순으로 뒤에 오는 "
                      "관계 있는 보고서가 없음(primary evidence 기준, F-09 next_valid_to 오프라인 재현). "
                      "분류 단위 = (filer, endpoint), 관계 수는 열린 관계 수.",
        "inputs": {"relations_files": [str(p) for p in relations_files], "evidence_files": [str(p) for p in evidence_files],
                   "manifests": {str(y): str(p) for y, p in sorted(manifests.items())},
                   "relations_without_evidence": missing_evidence},
        "open_relations": open_total, "open_companies": len(open_corps),
        "open_relations_by_endpoint": dict(by_ep_total),
        "classes": classes,
        "cross_table": cross,
        "no_compare_evidence": {"companies": len(no_ev), "open_relations": sum(no_ev_rel.values()),
                                "open_relations_by_endpoint": dict(no_ev_by_ep),
                                "by_endpoint_status": by_status, "by_status_combo": by_combo},
        "gpt_comparison": gpt_table,
        "companies": companies,
    }


def render_classification_md(rep: dict) -> str:
    b, c = rep["base_year"], rep["compare_year"]
    L = [f"# 열린 FY{b} 관계 원인 분류 (비교 기준 FY{c} 매니페스트)", "",
         f"- 정의: {rep['definition']}", "",
         f"- 열린 FY{b} 관계 {rep['open_relations']}개, 회사 {rep['open_companies']}사 "
         f"(엔드포인트별 {rep['open_relations_by_endpoint']})", "",
         "## 분류별 집계", "", "| 분류 | 뜻 | (회사,엔드포인트) 수 | 열린 관계 수 | 회사 수 |", "|---|---|---:|---:|---:|"]
    for k, v in rep["classes"].items():
        L.append(f"| {k} | {v['label']} | {v['scopes']} | {v['relations']} | {v['companies']} |")
    L += ["", "회사 수는 그 분류에 (회사,엔드포인트)가 1개 이상 있는 회사로, 분류 사이에 중복될 수 있다.", "",
          "## 엔드포인트별 교차표 (scopes / 열린 관계 수)", "", "| 분류 | hyslrSttus | otrCprInvstmntSttus |", "|---|---|---|"]
    for k, v in rep["cross_table"].items():
        L.append(f"| {k} | {v[EP_MAJOR]['scopes']} / {v[EP_MAJOR]['relations']} | "
                 f"{v[EP_INVESTMENT]['scopes']} / {v[EP_INVESTMENT]['relations']} |")
    ne = rep["no_compare_evidence"]
    L += ["", f"## FY{c} 근거가 전혀 없는 회사(두 엔드포인트 모두 FY{c} 관계 0)", "",
          f"- {ne['companies']}사, 열린 관계 {ne['open_relations']}개 (엔드포인트별 {ne['open_relations_by_endpoint']})", "",
          f"### FY{c} 매니페스트 상태 조합별", "", "| 조합 | 회사 수 | 열린 관계 수 |", "|---|---:|---:|"]
    for k, v in sorted(ne["by_status_combo"].items()):
        L.append(f"| {k} | {v['companies']} | {v['open_relations']} |")
    L += ["", "### 엔드포인트·상태별 (열린 관계가 있는 (회사,엔드포인트)만)", "",
          "| 엔드포인트 | FY%d 상태 | 회사 수 | 열린 관계 수 |" % c, "|---|---|---:|---:|"]
    for ep, d in ne["by_endpoint_status"].items():
        for st, v in sorted(d.items()):
            L.append(f"| {ep} | {st} | {v['companies']} | {v['open_relations']} |")
    L += ["", "## GPT 1라운드 집계(D-150 (2)) 대조", "", "| 항목 | 이 리포트 | GPT | 일치 |", "|---|---:|---:|---|"]
    for r in rep["gpt_comparison"]:
        L.append(f"| {r['item']} | {r['this_report']} | {r['gpt_d150']} | {'일치' if r['match'] else '**차이**'} |")
    L += ["", f"회사 단위 목록 {len(rep['companies'])}행은 JSON 의 `companies` 에 있다(corp_code, corp_cls, endpoint, class, "
          "open_relations, compare_status)."]
    return "\n".join(L) + "\n"


# --------------------------------------------------------------------------- CLI
def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="F-03 매니페스트 도구")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("classify", help="열린 관계 원인 분류 리포트")
    c.add_argument("--base-year", type=int, required=True)
    c.add_argument("--manifests", nargs="+", required=True, metavar="YEAR=PATH")
    c.add_argument("--relations", nargs="+", type=Path, required=True)
    c.add_argument("--evidence", nargs="+", type=Path, required=True)
    c.add_argument("--out", type=Path, required=True, help="JSON 경로(같은 이름 .md 도 쓴다)")
    a = ap.parse_args(argv)
    mf = {int(k): Path(v) for k, v in (x.split("=", 1) for x in a.manifests)}
    rep = classify_open_relations(a.relations, a.evidence, mf, a.base_year)
    _atomic_write_text(a.out, json.dumps(rep, ensure_ascii=False, indent=2))
    _atomic_write_text(a.out.with_suffix(".md"), render_classification_md(rep))
    print(f"open={rep['open_relations']} companies={rep['open_companies']} "
          + " ".join(f"{k}={v['relations']}" for k, v in rep["classes"].items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
