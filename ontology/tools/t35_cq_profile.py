"""T-35 실데이터 CQ Cypher PROFILE 묶음 실행 (읽기 전용, 7687 전용).

    PYTHONPATH=src .venv/Scripts/python ontology/tools/t35_cq_profile.py [출력.jsonl]

`ontology/cq_queries/CQ-0N.cypher`를 원본 그대로 READ 세션에서 `PROFILE`로 실행하고,
케이스별 행 수·db hits 합·서버 시간(ms)·주의 연산자·시작(leaf) 연산자를 한 줄 JSON으로 낸다.
시간은 T-36 동시 읽기 중일 수 있어 참고값이다(판정은 T-38).
"""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

from neo4j import READ_ACCESS, Query

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t35_probe import _WATCH, _check_read_only, _driver, _walk  # noqa: E402

from kgraph.store.loader import load_hub_ids  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
AS_OF = date(2026, 12, 3)
HUBS = load_hub_ids(ROOT / "config/hub_nodes.yaml")
GUILDS = ["01643635", "UNR:e5c004493660", "UNR:2f8933727c00", "UNR:f131a281fc79", "UNR:5caa8dd2d9b1",
          "UNR:0a265d22785c"]  # 들어옴 상위 비상장 공제조합(허브 아님) — 대조용

CASES: list[tuple[str, str, dict]] = [
    ("CQ-01", "삼성전자(비허브, 나감 142)", {"x": "00126380"}),
    ("CQ-01", "NH투자증권(허브, 나감 509)", {"x": "00120182"}),
    ("CQ-02", "삼성전자", {"x": "00126380"}),
    ("CQ-02", "카카오", {"x": "00258801"}),
    ("CQ-03", "카카오 허브 제외 없음", {"x": "00258801", "hub_ids": []}),
    ("CQ-03", "카카오 허브 49 제외", {"x": "00258801", "hub_ids": HUBS}),
    ("CQ-03", "삼성전자 허브 제외 없음", {"x": "00126380", "hub_ids": []}),
    ("CQ-03", "삼성전자 허브 49 제외", {"x": "00126380", "hub_ids": HUBS}),
    ("CQ-03", "건설공제조합 허브 제외 없음", {"x": "01643635", "hub_ids": []}),
    ("CQ-03", "건설공제조합 허브 49 제외", {"x": "01643635", "hub_ids": HUBS}),
    ("CQ-04", "삼성전자-삼성물산 허브 제외 없음", {"x": "00126380", "y": "00149655", "hub_ids": [], "limit": 50}),
    ("CQ-04", "삼성전자-삼성물산 허브 49 제외", {"x": "00126380", "y": "00149655", "hub_ids": HUBS, "limit": 50}),
    ("CQ-04", "카카오-삼성전자 허브 49 제외", {"x": "00258801", "y": "00126380", "hub_ids": HUBS, "limit": 50}),
    ("CQ-05", "카카오 허브 제외 없음", {"x": "00258801", "hub_ids": []}),
    ("CQ-05", "카카오 허브 49 제외", {"x": "00258801", "hub_ids": HUBS}),
    ("CQ-05", "삼성전자 허브 제외 없음", {"x": "00126380", "hub_ids": []}),
    ("CQ-05", "삼성전자 허브 49 제외", {"x": "00126380", "hub_ids": HUBS}),
    ("CQ-05", "현대건설(허브, 시작점) 허브 49 제외", {"x": "00164478", "hub_ids": HUBS}),
    ("CQ-05", "현대건설 허브 49 + 공제조합 6 제외", {"x": "00164478", "hub_ids": HUBS + GUILDS}),
    ("CQ-05", "삼성전자 허브 49 + 공제조합 6 제외", {"x": "00126380", "hub_ids": HUBS + GUILDS}),
    ("CQ-06", "U-04 원본 관계 1건", {"relation_id": "@u04"}),
    ("CQ-07", "삼성전자", {"x": "00126380"}),
    ("CQ-08", "건설공제조합(상장 출자자 81)", {"z": "01643635"}),
    ("CQ-09", "삼성전자", {"x": "00126380"}),
]


def main(argv: list[str]) -> int:
    out_path = Path(argv[0]) if argv else None
    lines = []
    with _driver() as drv, drv.session(default_access_mode=READ_ACCESS) as sess:
        u04 = sess.run("MATCH (e:Evidence {rcept_no: '20230323001563'}) WITH e LIMIT 1 "
                       "MATCH ()-[r:HOLDS_SHARES]->() WHERE r.evidence_ids[0] = e.evidence_id "
                       "RETURN r.relation_id AS rid ORDER BY rid LIMIT 1").single()["rid"]
        for cq, label, params in CASES:
            body = _check_read_only((ROOT / f"ontology/cq_queries/{cq}.cypher").read_text(encoding="utf-8"))
            p = dict(params, as_of=AS_OF)
            if p.get("relation_id") == "@u04":
                p["relation_id"] = u04
            rec = {"cq": cq, "case": label, "params": {k: (f"<{len(v)}개>" if isinstance(v, list) else str(v))
                                                       for k, v in p.items()}}
            try:
                res = sess.run(Query("PROFILE " + body, timeout=120), **p)
                n = sum(1 for _ in res)
                s = res.consume()
                ops: list[dict] = []
                rec.update(rows=n, db_hits=_walk(s.profile, ops),
                           server_ms=s.result_available_after + s.result_consumed_after,
                           watch=sorted({o["op"] for o in ops if any(o["op"].startswith(w) for w in _WATCH)}),
                           leaves=[o["op"] + ":" + o["details"][:70] for o in ops
                                   if o["op"].endswith(("Seek", "Scan", "Expand(All)", "Expand(Into)"))
                                   or "VarLengthExpand" in o["op"]][:4])
            except Exception as e:  # noqa: BLE001 — 시간 초과 등도 결과로 기록
                rec.update(error=type(e).__name__ + ": " + str(e)[:160])
            line = json.dumps(rec, ensure_ascii=False, default=str)
            print(line, flush=True)
            lines.append(line)
    if out_path:
        out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
