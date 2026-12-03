"""T-34 읽기 전용 Cypher 실행기 (integrator 소유, 실데이터 7687 점검용).

    .venv/Scripts/python scripts/t34_query.py "MATCH (n) RETURN count(n) AS n" [...더 많은 질의]

접속은 .env/환경변수(NEO4J_URI·USER·PASSWORD)만 쓰고 값은 출력하지 않는다(URI의 포트만 표시).
세션은 READ 모드로 열고, 7687이 아닌 URI면 거부한다(7688 테스트 인스턴스 사용 금지).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

# scripts/neo4j.py 가 neo4j 드라이버 패키지를 가리지 않도록 스크립트 폴더를 경로에서 뺀다.
_HERE = Path(__file__).resolve().parent
sys.path[:] = [p for p in sys.path if Path(p or ".").resolve() != _HERE]

from neo4j import READ_ACCESS, GraphDatabase

from kgraph.common.config import get_settings


def main(argv: list[str]) -> int:
    s = get_settings()
    s.require("neo4j_uri", "neo4j_user", "neo4j_password")
    if not str(s.neo4j_uri).rstrip("/").endswith(":7687"):
        print("[거부] NEO4J_URI 가 7687 이 아님", file=sys.stderr)
        return 2
    with GraphDatabase.driver(s.neo4j_uri, auth=(s.neo4j_user, s.neo4j_password.get_secret_value())) as drv:
        with drv.session(default_access_mode=READ_ACCESS) as sess:
            for q in argv:
                rows = sess.execute_read(lambda tx, q=q: [r.data() for r in tx.run(q)])
                print(f"// {q}")
                for r in rows:
                    print(json.dumps(r, ensure_ascii=False, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
