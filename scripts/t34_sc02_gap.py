"""T-34 SC-02 분모 점검(읽기 전용, DART 호출 0): 수집 리포트 분모(inv_rows>0) 중 투자 관계가 0건인 회사의
캐시 원응답(data/raw/dart/otrCprInvstmntSttus)을 분류한다.

    python scripts/t34_sc02_gap.py
"""
import collections
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NORM = ROOT / "data" / "normalized"
CACHE = ROOT / "data" / "raw" / "dart" / "otrCprInvstmntSttus"
PLACEHOLDER = {"-", "", "해당사항없음", "해당사항 없음", "없음", "N/A"}


def main() -> int:
    idx = {}
    for m in CACHE.glob("*.meta.json"):
        meta = json.loads(m.read_text(encoding="utf-8"))
        p = meta.get("params", {})
        idx[(p.get("corp_code"), p.get("bsns_year"))] = m.with_name(m.name.replace(".meta.json", ".json"))
    result = {}
    for y in (2022, 2025):
        parts = NORM / "raw_relations" / f"ownership_{y}.parts"
        denom, inv_rel = set(), collections.Counter()
        for f in parts.glob("*.meta.json"):
            m = json.loads(f.read_text(encoding="utf-8"))
            if m.get("inv_rows"):
                denom.add(m["corp_code"])
        for f in parts.glob("*.jsonl"):
            for line in f.open(encoding="utf-8"):
                r = json.loads(line)
                if r["evidence"]["api_endpoint"] == "otrCprInvstmntSttus":
                    inv_rel[r["src_ref"]["corp_code"]] += 1
        missing = sorted(c for c in denom if inv_rel[c] == 0)
        cls = collections.Counter()
        examples = collections.defaultdict(list)
        for c in missing:
            path = idx.get((c, str(y)))
            if not path or not path.exists():
                cls["cache_missing"] += 1
                continue
            rows = json.loads(path.read_text(encoding="utf-8")).get("list", [])
            names = [str(r.get("inv_prm", "")).strip() for r in rows]
            real = [n for n in names if n not in PLACEHOLDER and n != "합계"]
            k = "only_placeholder_and_total" if not real else "has_named_rows"
            cls[k] += 1
            if len(examples[k]) < 5:
                examples[k].append({"corp_code": c, "rows": len(rows), "names": names[:6]})
        result[str(y)] = {"denominator": len(denom), "corps_with_inv_relations": sum(1 for c in denom if inv_rel[c]),
                          "missing": len(missing), "classes": dict(cls), "examples": examples}
    print(json.dumps(result, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
