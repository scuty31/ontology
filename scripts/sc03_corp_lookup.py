"""T-49 검수 보조: 로컬 DART corpCode 이름표에서 회사명으로 고유번호 찾기 (네트워크 0, 판정 없음).

사용:  .venv/Scripts/python scripts/sc03_corp_lookup.py 검색어 [검색어2 ...]
       인자 없이 실행하면 대화형(빈 줄 입력 시 종료).
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from kgraph.ingest.dart.corp_master import fetch_corp_codes  # noqa: E402
from kgraph.resolve.directory import _CachedZip, find_corpcode_zip  # noqa: E402

_STRIP = re.compile(r"\(주\)|㈜|주식회사|\(유\)|유한회사|\(재\)|재단법인|\(사\)|사단법인|[\s.,·()\-]")


def norm(s: str) -> str:
    return _STRIP.sub("", s or "").lower()


def main() -> None:
    zp = find_corpcode_zip(ROOT / "data")
    rows = fetch_corp_codes(_CachedZip(zp))
    idx = [(norm(r.get("corp_name", "")), r) for r in rows]
    print(f"DART 이름표 {len(rows):,}개 로드 (네트워크 0)")

    def search(q: str) -> None:
        k = norm(q)
        hits = [r for n, r in idx if k and k in n]
        hits.sort(key=lambda r: (norm(r.get("corp_name", "")) != k, len(r.get("corp_name", ""))))
        print(f"\n'{q}' → {len(hits)}건" + (" (앞 20건)" if len(hits) > 20 else ""))
        for r in hits[:20]:
            st = (r.get("stock_code") or "").strip()
            print(f"  {r.get('corp_code')}  {r.get('corp_name')}" + (f"  [상장 {st}]" if st else "")
                  + f"  (수정 {r.get('modify_date', '')})")

    qs = sys.argv[1:]
    if qs:
        for q in qs:
            search(q)
        return
    while True:
        try:
            q = input("\n검색어> ").strip()
        except EOFError:
            break
        if not q:
            break
        search(q)


if __name__ == "__main__":
    main()
