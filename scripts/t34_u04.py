"""T-34 U-04 조사(읽기 전용, DART 호출 0): 수집 parts 메타의 보고서 목록과 캐시 원응답만 사용.

    python scripts/t34_u04.py > data/work/t34/u04.json
(a) 같은 (filer, api, basis_date)에 rcept_no 2개 이상, (b) 정기 기간 밖 보고서 분포·사례,
(c) 캐시 원응답 안에서 정정 판별 단서(응답 내 rcept_no 복수, 정정 관련 필드) 확인.
"""
import collections
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NORM = ROOT / "data" / "normalized"
RAW = ROOT / "data" / "raw" / "dart"


def main() -> int:
    out = {}
    for y in (2022, 2025):
        reports = []
        for f in (NORM / "raw_relations" / f"ownership_{y}.parts").glob("*.meta.json"):
            m = json.loads(f.read_text(encoding="utf-8"))
            for rp in m.get("reports", []):
                reports.append({"corp_code": m["corp_code"], **rp})
        key = collections.defaultdict(set)
        for r in reports:
            key[(r["corp_code"], r["api"], r["basis_date"])].add(r["rcept_no"])
        multi = {"|".join(k): sorted(v) for k, v in key.items() if len(v) > 1}
        oow = [r for r in reports if r["out_of_window"]]
        lag = collections.Counter()
        basis = collections.Counter(r["basis_date"][5:] for r in oow)
        for r in oow:
            d = (date.fromisoformat(r["disclosed_at"]) - date.fromisoformat(r["basis_date"])).days
            lag["<=0" if d <= 0 else "121-180" if d <= 180 else "181-365" if d <= 365 else "366-730" if d <= 730 else ">730"] += 1
        disc_month = collections.Counter(r["disclosed_at"][:7] for r in oow)
        # 같은 회사의 다른 API 보고서가 정기 기간 안이면 → 같은 사업연도 보고서의 다른 접수번호(정정 의심)
        by_corp = collections.defaultdict(list)
        for r in reports:
            by_corp[r["corp_code"]].append(r)
        mixed = sum(1 for c, rs in by_corp.items()
                    if any(x["out_of_window"] for x in rs) and any(not x["out_of_window"] for x in rs))
        both_oow = sum(1 for c, rs in by_corp.items() if rs and all(x["out_of_window"] for x in rs)
                       and any(x["out_of_window"] for x in rs))
        diff_rcept = sum(1 for c, rs in by_corp.items()
                         if len({x["rcept_no"] for x in rs if x["basis_date"] == rs[0]["basis_date"]}) > 1)
        examples = sorted(oow, key=lambda r: r["disclosed_at"], reverse=True)[:5] + \
            sorted(oow, key=lambda r: r["disclosed_at"])[:3]
        out[str(y)] = {"reports": len(reports), "corps": len(by_corp),
                       "a_multi_rcept_same_key": len(multi), "a_examples": list(multi.items())[:5],
                       "b_out_of_window_reports": len(oow), "b_out_of_window_corps": len({r["corp_code"] for r in oow}),
                       "b_lag_days": dict(lag), "b_basis_mmdd": dict(basis),
                       "b_disclosed_month_top": disc_month.most_common(12),
                       "b_corps_mixed_in_and_out_of_window": mixed, "b_corps_all_out_of_window": both_oow,
                       "b_corps_two_apis_different_rcept_same_basis": diff_rcept,
                       "b_examples": [{k: r[k] for k in ("corp_code", "api", "rcept_no", "basis_date", "disclosed_at")}
                                      for r in examples]}
    # (c) 캐시 원응답: 한 응답 안 rcept_no 개수, 행 필드 목록
    fields, per_resp = collections.Counter(), collections.Counter()
    n = 0
    for ep in ("otrCprInvstmntSttus", "hyslrSttus"):
        for f in (RAW / ep).glob("*.json"):
            if f.name.endswith(".meta.json"):
                continue
            d = json.loads(f.read_text(encoding="utf-8"))
            rows = d.get("list") or []
            if not rows:
                continue
            n += 1
            per_resp[min(len({r.get("rcept_no") for r in rows}), 3)] += 1
            for r in rows:
                fields.update(r.keys())
    out["c_cache"] = {"responses_with_rows": n, "distinct_rcept_no_per_response": dict(per_resp),
                      "row_fields": sorted(fields),
                      "cached_endpoints": sorted(p.name for p in RAW.iterdir() if p.is_dir())}
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
