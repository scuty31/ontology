"""공정위 API 탐색 CLI (T-62). 사용: python -m kgraph.ingest.ftc.probe --max-calls 40 --out data/work/t62/probe_summary.json

호출 순서(우선순위): publicYmList -> 지정 집단(최신) -> 소속회사(큰 집단·작은 집단) -> 집단코드 없이 1페이지
-> 지정 집단(가장 이른 년월) -> 계열 편입/제외/유예(15093659). 키는 SET/UNSET만 출력한다.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from kgraph.common.config import get_settings
from kgraph.ingest.ftc.client import FtcApiError, FtcCallCapError, FtcClient, parse_response

NUM = "100"


def _fields(items: list[dict[str, str]]) -> dict[str, dict]:
    """태그별 채움률(비어 있지 않은 항목 수/전체)."""
    tags: dict[str, int] = {}
    for it in items:
        for k, v in it.items():
            tags.setdefault(k, 0)
            if v:
                tags[k] += 1
    return {k: {"filled": n, "total": len(items)} for k, n in tags.items()}


def _pages(client: FtcClient, api: str, op: str, params: dict[str, str], log: list) -> tuple[list[dict], dict]:
    items: list[dict] = []
    page = 1
    head: dict = {}
    while True:
        xml = client.get(api, op, {**params, "pageNo": str(page), "numOfRows": NUM})
        log.append({"api": api, "operation": op, "page": page, **(client.last_call or {})})
        head, got = parse_response(xml)
        items += got
        if page * int(NUM) >= int(head.get("totalCount") or 0) or not got:
            return items, head
        page += 1


def run(max_calls: int, out: Path) -> dict:
    settings = get_settings()
    s: dict = {"data_api_key": "SET" if settings.data_api_key else "UNSET", "calls": [], "steps": {}, "stopped": None}
    if s["data_api_key"] == "UNSET":
        s["stopped"] = "UNSET key"
        return s
    client = FtcClient(settings, max_calls=max_calls)
    s["usage_before"] = client.usage_count()
    log = s["calls"]
    st = s["steps"]
    try:
        # 1. 공개년월
        yms, head = _pages(client, "publicYmList", "publicYmListApi", {}, log)
        st["publicYmList"] = {"totalCount": head.get("totalCount"), "fields": _fields(yms),
                              "items": [(y.get("othbcYm"), y.get("jobSeCode")) for y in yms]}
        designated = sorted({y["othbcYm"] for y in yms if y.get("jobSeCode") == "0001"})
        latest, earliest = designated[-1], designated[0]
        s["latest"], s["earliest"] = latest, earliest

        # 2. 지정 집단(최신)
        groups, head = _pages(client, "appnGroupSttusList", "appnGroupSttusListApi", {"presentnYear": latest}, log)
        st["appnGroup_latest"] = {
            "presentnYear": latest, "totalCount": head.get("totalCount"), "n": len(groups),
            "fields": _fields(groups),
            "invstmntLmtt_values": Counter(g.get("invstmntLmtt") for g in groups),
            "entrprsCl_values": Counter(g.get("entrprsCl") for g in groups),
            "sample": groups[:2],
        }
        by_size = sorted(groups, key=lambda g: int(g.get("sumCmpnyCo") or 0))
        big, small = by_size[-1], by_size[0]
        s["picked"] = {"big": {k: big.get(k) for k in ("unityGrupNm", "unityGrupCode", "sumCmpnyCo")},
                       "small": {k: small.get(k) for k in ("unityGrupNm", "unityGrupCode", "sumCmpnyCo")}}

        # 3. 소속회사
        members: dict[str, list[dict]] = {}
        for label, g in (("big", big), ("small", small)):
            items, head = _pages(client, "affiliationCompSttusList", "affiliationCompSttusListApi",
                                 {"presentnYear": latest, "unityGrupCode": g["unityGrupCode"]}, log)
            members[label] = items
            st[f"affiliation_{label}"] = {
                "group": g["unityGrupNm"], "sumCmpnyCo_in_group_list": g.get("sumCmpnyCo"),
                "totalCount": head.get("totalCount"), "n": len(items), "fields": _fields(items),
                "sample": items[:2],
            }
        s["members"] = members  # 내부용(R9), 저장 전 제거

        # 4. 집단코드 없이 1페이지
        xml = client.get("affiliationCompSttusList", "affiliationCompSttusListApi",
                         {"presentnYear": latest, "pageNo": "1", "numOfRows": "10"})
        log.append({"api": "affiliationCompSttusList", "page": 1, "nogroup": True, **(client.last_call or {})})
        head, items = parse_response(xml)
        st["affiliation_nogroup_p1"] = {"totalCount": head.get("totalCount"), "n": len(items),
                                        "fields": _fields(items), "sample": items[:2]}

        # 5. 가장 이른 년월
        if earliest != latest:
            g0, head = _pages(client, "appnGroupSttusList", "appnGroupSttusListApi", {"presentnYear": earliest}, log)
            st["appnGroup_earliest"] = {
                "presentnYear": earliest, "totalCount": head.get("totalCount"), "n": len(g0),
                "fields": _fields(g0), "invstmntLmtt_values": Counter(g.get("invstmntLmtt") for g in g0),
                "entrprsCl_values": Counter(g.get("entrprsCl") for g in g0)}

        # 6. 15093659
        xml = client.get("tyAssetsRentDelngDtlsList", "tyAssetsRentDelngDtlsListApi",
                         {"pageNo": "1", "numOfRows": "10", "pdBeginPresentnYm": latest, "pdEndPresentnYm": latest})
        log.append({"api": "tyAssetsRentDelngDtlsList", "page": 1, **(client.last_call or {})})
        head, items = parse_response(xml)
        st["changes_15093659"] = {"totalCount": head.get("totalCount"), "n": len(items),
                                  "fields": _fields(items), "sample": items[:2]}
    except (FtcApiError, FtcCallCapError) as exc:
        s["stopped"] = f"{type(exc).__name__}: {exc}"
        if isinstance(exc, FtcApiError):
            s["stopped_code"] = exc.result_code
    s["usage_after"] = client.usage_count()
    return s


def _r9(members: dict[str, list[dict]]) -> dict:
    from kgraph.common.ids import normalize_corp_name

    master = Path(get_settings().data_dir) / "normalized" / "entities" / "dart_master.jsonl"
    by_reg: dict[str, dict] = {}
    by_name: dict[str, list[dict]] = {}
    for line in master.open(encoding="utf-8"):
        e = json.loads(line)
        if e.get("corp_reg_no"):
            by_reg[e["corp_reg_no"].replace("-", "")] = e
        by_name.setdefault(normalize_corp_name(e["name_ko"]), []).append(e)
    res: dict = {}
    for label, items in members.items():
        with_reg = [m for m in items if (m.get("jurirno") or "").replace("-", "")]
        hit = [by_reg[m["jurirno"].replace("-", "")] for m in with_reg if m["jurirno"].replace("-", "") in by_reg]
        name_hit = sum(1 for m in items if normalize_corp_name(m.get("entrprsNm", "")) in by_name)
        res[label] = {"members": len(items), "with_jurirno": len(with_reg), "jurirno_match": len(hit),
                      "jurirno_match_listed": sum(1 for e in hit if e.get("stock_code")),
                      "name_exact_match": name_hit}
    return res


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-calls", type=int, default=40)
    ap.add_argument("--out", type=Path, default=Path("data/work/t62/probe_summary.json"))
    a = ap.parse_args()
    s = run(a.max_calls, a.out)
    members = s.pop("members", None)
    if members:
        s["r9_match"] = _r9(members)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(s, ensure_ascii=False, indent=2, default=dict), encoding="utf-8")
    print("key:", s["data_api_key"], "| stopped:", s.get("stopped"), "| calls:", len(s["calls"]),
          "| usage:", s.get("usage_before"), "->", s.get("usage_after"))


if __name__ == "__main__":
    main()
