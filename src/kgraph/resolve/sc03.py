"""SC-03 엔터티 해소 검수 시트 생성·정확도 계산 (F-08 완료 조건, D-40).

사용
  시트 생성(T-30에서 실데이터로 실행):
    python -m kgraph.resolve.sc03 make --report data/normalized/resolve_report.csv --out eval/sc03 [--n 200] [--seed 20261202]
      -> eval/sc03/sc03_sheet_{YYYYMMDD}.csv (utf-8-sig, 엑셀) + 같은 이름 .meta.json (해소기 버전·생성일·시드·모집단)
  정확도 계산(T-33, 사용자가 verdict 열을 채운 뒤):
    python -m kgraph.resolve.sc03 score --sheet eval/sc03/sc03_sheet_YYYYMMDD.csv [--out eval/sc03/sc03_result.md]

모집단(기본 investment_dst): resolve_report.csv 중 타법인출자현황(otrCprInvstmntSttus)의 피출자(dst) 행 = 출자 엣지의
상대방 법인명(PRD SC-03). 단위는 (제출회사, 원문명) 고유 행이며 대부분 엣지 1개다(relation_count 열). 방법과 무관하게
무작위 추출한다(UNRESOLVED 포함 — 해소율은 별도 보고). 시드 고정이라 같은 리포트·시드면 같은 시트가 나온다.
[T-20a, D-76 조건 5·D-84] 추출은 candidate_source(MASTER/DIRECTORY/빈칸=미해소·개인) 층화 비례 배분(최대 나머지 방식)이라
표본의 DIRECTORY 비율이 모집단 비율과 반올림 차이(1/n) 이내로 같다. 두 비율을 시트 열(population_directory_ratio,
sheet_directory_ratio)과 meta.json에 기록하고, 차이가 ±5%p를 넘으면 오류로 멈춘다.

검수 규칙(verdict 열)
  O : 맞음. 해소된 경우 entity_id 가 원문명이 가리키는 바로 그 법인. UNRESOLVED 인 경우 DART 고유번호로 식별할 수
      있는 법인이 실제로 없음(해외 법인·펀드·조합 등 포함).
  X : 틀림. 다른 법인으로 해소됐거나, UNRESOLVED 인데 DART 에 해당 법인이 있음 -> correct_entity_id 에 정답 corp_code
      (모르면 비움, 해소되면 안 되는 경우 "UNR").
  ? : 판단 불가(정확도 분모에서 제외, 건수는 따로 보고). 빈칸 = 미검수.
정확도 = O / (O + X). 해소된 행만의 정밀도, UNRESOLVED 행의 놓침률, Wilson 95% 하한을 함께 낸다. 기준 0.95.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import random
import sys
from collections import Counter, defaultdict
from datetime import date, datetime, timezone
from pathlib import Path

SHEET_COLUMNS = [
    "sheet_no", "filer_id", "filer_name", "name_raw", "name_clean", "method", "detail", "score", "foreign_like",
    "resolved_entity_id", "resolved_name", "resolved_market", "candidate_source", "candidates", "relation_count",
    "dart_report_url", "verdict", "correct_entity_id", "reviewer_note", "resolver_version", "generated_at",
    "population_directory_ratio", "sheet_directory_ratio",
]
DIRECTORY_TOLERANCE = 0.05     # D-84: 표본 DIRECTORY 비율 - 모집단 비율 허용 폭(±5%p)
POPULATIONS = {
    "investment_dst": lambda r: r["endpoint"] == "otrCprInvstmntSttus" and r["role"] == "dst",
    "all_org_names": lambda r: r["method"] not in ("CORP_CODE", "PERSON"),
}
TARGET = 0.95
_YES = {"o", "y", "1", "true", "맞음", "정답", "ㅇ"}
_NO = {"x", "n", "0", "false", "틀림", "오답"}
_SKIP = {"?", "-", "n/a", "na", "모름", "판단불가"}


def read_report(path: Path) -> list[dict]:
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def _stratified_sample(pop: list[dict], n: int, rng: random.Random) -> list[dict]:
    """candidate_source 층화 비례 배분(최대 나머지, 동률은 층 이름 순) 후 층마다 무작위 추출, 결과 순서도 섞는다."""
    strata: dict[str, list[dict]] = defaultdict(list)
    for r in pop:
        strata[r.get("candidate_source", "") or ""].append(r)
    n = min(n, len(pop))
    keys = sorted(strata)
    quota = {k: n * len(strata[k]) // len(pop) for k in keys} if pop else {}
    rest = n - sum(quota.values())
    for k in sorted(keys, key=lambda k: (-(n * len(strata[k]) % len(pop)), k))[:rest]:
        quota[k] += 1
    picked: list[dict] = []
    for k in keys:
        picked += rng.sample(strata[k], quota[k])
    rng.shuffle(picked)
    return picked


def _dir_ratio(rows: list[dict]) -> float | None:
    return round(sum(1 for r in rows if r.get("candidate_source") == "DIRECTORY") / len(rows), 4) if rows else None


def _md5(path: Path) -> str:
    return hashlib.md5(Path(path).read_bytes()).hexdigest()


def apply_exclusions(pop: list[dict], exclude_rows: list[dict]) -> tuple[list[dict], dict]:
    """[T-48] 이전 시트 행으로 모집단을 줄인다(층화 추출 전). 규칙 (a) (filer_id, name_raw) 같음, (b) name_clean 같음
    (다른 제출회사 행 포함, 빈 name_clean 은 제외 근거로 쓰지 않는다). 겹치면 (a) 쪽에 한 번만 센다."""
    keys = {(r.get("filer_id", ""), r.get("name_raw", "")) for r in exclude_rows}
    names = {r.get("name_clean", "") for r in exclude_rows} - {""}
    pop_keys = {(r["filer_id"], r["name_raw"]) for r in pop}
    kept: list[dict] = []
    by_key = by_name = 0
    for r in pop:
        if (r["filer_id"], r["name_raw"]) in keys:
            by_key += 1
        elif r.get("name_clean", "") in names:
            by_name += 1
        else:
            kept.append(r)
    return kept, {"excluded_by_key": by_key, "excluded_by_name_clean": by_name,
                  "unmatched_exclude_keys": len(keys - pop_keys)}


def make_sheet(report_rows: list[dict], *, n: int = 200, seed: int = 20261202,
               population: str = "investment_dst", generated_at: str | None = None,
               exclude_rows: list[dict] | None = None, exclude_sheets: list[dict] | None = None
               ) -> tuple[list[dict], dict]:
    """(시트 행, 메타). 모집단 행을 (filer_id, name_raw) 기준 정렬 후 시드로 n개 층화 무작위 추출(결정론).
    exclude_rows 를 주면 추출 전에 모집단에서 뺀다(T-48). 없으면 기존 동작·메타와 같다."""
    pred = POPULATIONS[population]
    pop = sorted((r for r in report_rows if pred(r)), key=lambda r: (r["filer_id"], r["name_raw"], r["role"]))
    versions = sorted({r.get("resolver_version", "") for r in pop})
    if len(versions) > 1:
        raise ValueError(f"리포트에 해소기 버전이 섞여 있음: {versions}")
    excl_meta: dict = {}
    if exclude_rows is not None:
        size_before = len(pop)
        pop, info = apply_exclusions(pop, exclude_rows)
        excl_meta = {"excluded_sheets": exclude_sheets or [], **{k: info[k] for k in ("excluded_by_key",
                     "excluded_by_name_clean")}, "population_size_before_exclude": size_before,
                     "unmatched_exclude_keys": info["unmatched_exclude_keys"]}
    rng = random.Random(seed)
    picked = _stratified_sample(pop, n, rng)
    pop_dir, sheet_dir = _dir_ratio(pop), _dir_ratio(picked)
    # 층화 배분이면 차이 < 1/n. 아주 작은 표본(n < 20)은 반올림 폭이 ±5%p보다 클 수 있어 1/n까지 허용
    if pop_dir is not None and sheet_dir is not None and             abs(pop_dir - sheet_dir) > max(DIRECTORY_TOLERANCE, 1 / max(1, len(picked))):
        raise ValueError(f"표본 DIRECTORY 비율 {sheet_dir} 이 모집단 {pop_dir} 과 ±{DIRECTORY_TOLERANCE} 넘게 다름")
    generated_at = generated_at or datetime.now(timezone.utc).isoformat(timespec="seconds")
    version = versions[0] if versions else ""
    rows = []
    for i, r in enumerate(picked, start=1):
        rows.append({
            "sheet_no": i, "filer_id": r["filer_id"], "filer_name": r.get("filer_name", ""), "name_raw": r["name_raw"],
            "name_clean": r.get("name_clean", ""), "method": r["method"], "detail": r.get("detail", ""),
            "score": r.get("score", ""), "foreign_like": r.get("foreign_like", ""),
            "resolved_entity_id": "" if r["method"] == "UNRESOLVED" else r["entity_id"],
            "resolved_name": "" if r["method"] == "UNRESOLVED" else r.get("entity_name", ""),
            "resolved_market": r.get("entity_market", ""), "candidate_source": r.get("candidate_source", ""),
            "candidates": r.get("candidates", ""),
            "relation_count": r.get("relation_count", ""), "dart_report_url": r.get("evidence_url", ""),
            "verdict": "", "correct_entity_id": "", "reviewer_note": "",
            "resolver_version": version, "generated_at": generated_at,
            "population_directory_ratio": pop_dir, "sheet_directory_ratio": sheet_dir,
        })
    meta = {
        "resolver_version": version, "generated_at": generated_at, "seed": seed, "n_requested": n,
        "n_sheet": len(rows), "population": population, "population_size": len(pop),
        "population_methods": dict(Counter(r["method"] for r in pop)),
        "sheet_methods": dict(Counter(r["method"] for r in rows)),
        "sampling": "stratified_by_candidate_source",
        "population_sources": dict(Counter(r.get("candidate_source", "") or "" for r in pop)),
        "sheet_sources": dict(Counter(r.get("candidate_source", "") or "" for r in picked)),
        "population_directory_ratio": pop_dir, "sheet_directory_ratio": sheet_dir,
        "instructions": __doc__.split("검수 규칙(verdict 열)")[1].strip() if __doc__ else "",
    }
    meta.update(excl_meta)
    return rows, meta


def write_sheet(rows: list[dict], meta: dict, out_dir: Path, stem: str | None = None) -> Path:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = stem or f"sc03_sheet_{date.today():%Y%m%d}"
    path = out_dir / f"{stem}.csv"
    if path.exists():
        raise FileExistsError(f"{path} 이미 있음 — 검수 중인 시트를 덮어쓰지 않는다(D-40). --stem 으로 다른 이름 지정")
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=SHEET_COLUMNS)
        w.writeheader()
        w.writerows(rows)
    (out_dir / f"{stem}.meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def _verdict(v: str) -> str | None:
    t = (v or "").strip().casefold()
    if not t:
        return None
    if t in _YES:
        return "O"
    if t in _NO:
        return "X"
    if t in _SKIP:
        return "?"
    raise ValueError(f"알 수 없는 verdict 값: {v!r} (O/X/? 중 하나)")


def wilson_lower(k: int, n: int, z: float = 1.96) -> float | None:
    if n == 0:
        return None
    p = k / n
    den = 1 + z * z / n
    centre = p + z * z / (2 * n)
    margin = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (centre - margin) / den


def score_sheet(rows: list[dict], target: float = TARGET) -> dict:
    versions = sorted({r.get("resolver_version", "") for r in rows})
    counts = Counter()
    by_method: dict[str, Counter] = defaultdict(Counter)
    errors = []
    for r in rows:
        v = _verdict(r.get("verdict", ""))
        key = v or "unreviewed"
        counts[key] += 1
        by_method[r["method"]][key] += 1
        if v == "X":
            errors.append({k: r.get(k, "") for k in ("sheet_no", "filer_name", "name_raw", "method", "detail",
                                                     "resolved_entity_id", "resolved_name", "correct_entity_id",
                                                     "reviewer_note")})
    judged = counts["O"] + counts["X"]
    resolved = Counter()
    unresolved = Counter()
    for m, c in by_method.items():
        (unresolved if m == "UNRESOLVED" else resolved).update(c)
    acc = counts["O"] / judged if judged else None

    def _ratio(c: Counter) -> float | None:
        d = c["O"] + c["X"]
        return round(c["O"] / d, 4) if d else None

    return {
        "resolver_versions": versions, "rows": len(rows), "judged": judged, "correct": counts["O"],
        "wrong": counts["X"], "skipped": counts["?"], "unreviewed": counts["unreviewed"],
        "accuracy": round(acc, 4) if acc is not None else None,
        "accuracy_wilson95_lower": round(wilson_lower(counts["O"], judged), 4) if judged else None,
        "precision_resolved": _ratio(resolved), "correct_rate_unresolved": _ratio(unresolved),
        "resolution_rate_sheet": round(sum(resolved.values()) / len(rows), 4) if rows else None,
        "by_method": {m: dict(c) for m, c in sorted(by_method.items())},
        "target": target, "pass": (acc is not None and acc >= target and counts["unreviewed"] == 0),
        "errors": errors,
    }


def render_score_md(res: dict, sheet: Path) -> str:
    acc = res["accuracy"]
    lines = [
        "# SC-03 엔터티 해소 검수 결과", "",
        f"- 시트: `{sheet}`", f"- 해소기 버전: {', '.join(res['resolver_versions'])}",
        f"- 행 {res['rows']} / 판정 {res['judged']} (O {res['correct']}, X {res['wrong']}) / 판단불가 {res['skipped']}"
        f" / 미검수 {res['unreviewed']}",
        f"- **정확도 {acc if acc is None else f'{acc:.1%}'}** (Wilson 95% 하한 {res['accuracy_wilson95_lower']}),"
        f" 기준 {res['target']:.0%} -> {'PASS' if res['pass'] else 'FAIL/미완'}",
        f"- 해소된 행 정밀도 {res['precision_resolved']}, UNRESOLVED 행 정답률 {res['correct_rate_unresolved']},"
        f" 시트 해소율 {res['resolution_rate_sheet']}", "",
        "| 방법 | O | X | ? | 미검수 |", "|---|---:|---:|---:|---:|",
    ]
    for m, c in res["by_method"].items():
        lines.append(f"| {m} | {c.get('O', 0)} | {c.get('X', 0)} | {c.get('?', 0)} | {c.get('unreviewed', 0)} |")
    if res["errors"]:
        lines += ["", "## 오류 행", "", "| # | 제출회사 | 원문명 | 방법 | 해소 결과 | 정답 | 메모 |",
                  "|---:|---|---|---|---|---|---|"]
        for e in res["errors"]:
            lines.append(f"| {e['sheet_no']} | {e['filer_name']} | {e['name_raw']} | {e['method']} {e['detail']} | "
                         f"{e['resolved_entity_id']} {e['resolved_name']} | {e['correct_entity_id']} | "
                         f"{e['reviewer_note']} |")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="python -m kgraph.resolve.sc03", description="SC-03 검수 시트·정확도")
    sub = p.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("make", help="검수 시트 생성")
    m.add_argument("--report", type=Path, required=True)
    m.add_argument("--out", type=Path, default=Path("eval/sc03"))
    m.add_argument("--n", type=int, default=200)
    m.add_argument("--seed", type=int, default=20261202)
    m.add_argument("--population", choices=sorted(POPULATIONS), default="investment_dst")
    m.add_argument("--stem", default=None)
    m.add_argument("--exclude-sheet", type=Path, action="append", default=None,
                   help="이전 시트 csv(여러 번 지정 가능). (filer_id,name_raw)·name_clean 이 같은 모집단 행을 추출 전에 뺀다")
    s = sub.add_parser("score", help="검수 결과로 정확도 계산")
    s.add_argument("--sheet", type=Path, required=True)
    s.add_argument("--out", type=Path, default=None, help="결과 md 경로(기본: 시트 옆 *_result.md)")
    s.add_argument("--target", type=float, default=TARGET)
    a = p.parse_args(argv)
    if a.cmd == "make":
        ex_rows = ex_info = None
        if a.exclude_sheet:
            ex_rows = [r for sh in a.exclude_sheet for r in read_report(sh)]
            ex_info = [{"path": sh.as_posix(), "md5": _md5(sh)} for sh in a.exclude_sheet]
        rows, meta = make_sheet(read_report(a.report), n=a.n, seed=a.seed, population=a.population,
                                exclude_rows=ex_rows, exclude_sheets=ex_info)
        path = write_sheet(rows, meta, a.out, a.stem)
        print(f"sheet={path} rows={len(rows)} population={meta['population_size']} version={meta['resolver_version']}")
        return 0
    rows = read_report(a.sheet)
    res = score_sheet(rows, a.target)
    out = a.out or a.sheet.with_name(a.sheet.stem + "_result.md")
    out.write_text(render_score_md(res, a.sheet), encoding="utf-8")
    out.with_suffix(".json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"accuracy={res['accuracy']} judged={res['judged']} pass={res['pass']} -> {out}")
    return 0 if res["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
