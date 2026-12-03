"""T-34 U-04 보조(읽기 전용, DART 0): 한 캐시 응답 안에 rcept_no가 2개 이상인 경우를 연도·API별로 분류하고
접수번호별 행 수·피출자/주주 이름 겹침, 해당 관계가 정규화 산출물에 어느 rcept_no로 들어갔는지 확인."""
import collections
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "dart"
NORM = ROOT / "data" / "normalized"


def main() -> int:
    ev_rcept = collections.defaultdict(set)  # (filer, api, year) -> rcept_no in normalized evidence
    for f in (NORM / "evidence").glob("ownership_*.jsonl"):
        for line in f.open(encoding="utf-8"):
            e = json.loads(line)
            ev_rcept[(e["filer_id"], e["api_endpoint"], str(e["bsns_year"]))].add(e["rcept_no"])
    res = collections.Counter()
    cases = []
    for ep in ("otrCprInvstmntSttus", "hyslrSttus"):
        for m in (RAW / ep).glob("*.meta.json"):
            meta = json.loads(m.read_text(encoding="utf-8"))
            p = meta.get("params", {})
            d = json.loads(m.with_name(m.name.replace(".meta.json", ".json")).read_text(encoding="utf-8"))
            rows = d.get("list") or []
            by = collections.defaultdict(list)
            for r in rows:
                by[r.get("rcept_no")].append(r)
            if len(by) < 2:
                continue
            name_key = "inv_prm" if ep == "otrCprInvstmntSttus" else "nm"
            names = {k: {str(r.get(name_key, "")).strip() for r in v} - {"-", "합계", ""} for k, v in by.items()}
            ks = sorted(by)
            overlap = len(set.intersection(*names.values())) if names else 0
            res[(p.get("bsns_year"), ep)] += 1
            stl = sorted({r.get("stlm_dt") for r in rows})
            loaded = sorted(ev_rcept.get((p.get("corp_code"), ep, p.get("bsns_year")), set()))
            cases.append({"year": p.get("bsns_year"), "api": ep, "corp_code": p.get("corp_code"),
                          "rcept_rows": {k: len(by[k]) for k in ks}, "name_overlap": overlap,
                          "stlm_dt": stl, "loaded_rcept_no": loaded})
    print(json.dumps({"by_year_api": {f"{k[0]}/{k[1]}": v for k, v in sorted(res.items())},
                      "overlap_gt0": sum(1 for c in cases if c["name_overlap"] > 0),
                      "distinct_stlm_dt_gt1": sum(1 for c in cases if len(c["stlm_dt"]) > 1),
                      "loaded_multiple_rcept": sum(1 for c in cases if len(c["loaded_rcept_no"]) > 1),
                      "cases": cases}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
