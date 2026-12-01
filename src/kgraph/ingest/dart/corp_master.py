"""기업 마스터 수집 (F-02).

corpCode.xml(전체 고유번호 ZIP) + 상장사 company.json(기업개황) -> Entity + Evidence(JSONL).

CLI: python -m kgraph.ingest.dart.corp_master --listed-only
  --listed-only : 종목코드 보유 법인만 Entity로 만든다(미지정 시 비상장 법인도 corpCode 정보만으로 Entity 생성).
  개황 호출은 항상 상장사(종목코드 보유)만 한다. 응답은 DartClient 캐시에 쌓이므로 재실행은 이어받기다.
"""
from __future__ import annotations

import argparse
import logging
import sys
import time
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter
from collections.abc import Iterable, Iterator
from io import BytesIO
from pathlib import Path

from kgraph.common.config import get_settings
from kgraph.common.ids import make_evidence_id
from kgraph.common.io import write_jsonl
from kgraph.common.models import Entity, Evidence, Market
from kgraph.ingest.dart.client import DartClient
from kgraph.ingest.dart.errors import DartApiError, DartAuthError, DartRateLimitError

logger = logging.getLogger(__name__)

CORP_CLS_MARKET: dict[str, Market] = {"Y": "KOSPI", "K": "KOSDAQ", "N": "KONEX", "E": "UNKNOWN"}
ENDPOINT = "company"
EVIDENCE_URL = "https://opendart.fss.or.kr/api/company.json?corp_code={corp_code}"  # 키 미포함
ENTITIES_REL = Path("normalized/entities/dart_master.jsonl")
EVIDENCE_REL = Path("normalized/evidence/dart_master.jsonl")


def _clean(value: object) -> str | None:
    if value is None:
        return None
    s = str(value).strip()
    return s or None


def fetch_corp_codes(client: DartClient) -> list[dict]:
    """corpCode.xml ZIP을 받아 파싱. corp_code 오름차순, 중복 corp_code는 첫 항목만.

    반환 dict 키: corp_code, corp_name, stock_code(없으면 None), modify_date, corp_eng_name(없으면 None)
    """
    blob = client.get_binary("corpCode", {})
    with zipfile.ZipFile(BytesIO(blob)) as zf:
        names = [n for n in zf.namelist() if n.lower().endswith(".xml")]
        if not names:
            raise DartApiError("corpCode: ZIP has no XML member")
        xml_bytes = zf.read(names[0])
    root = ET.fromstring(xml_bytes)
    seen: dict[str, dict] = {}
    for item in root.iter("list"):
        code = _clean(item.findtext("corp_code"))
        if not code or code in seen:
            continue
        seen[code] = {
            "corp_code": code.zfill(8),
            "corp_name": _clean(item.findtext("corp_name")) or "",
            "corp_eng_name": _clean(item.findtext("corp_eng_name")),
            "stock_code": _clean(item.findtext("stock_code")),
            "modify_date": _clean(item.findtext("modify_date")),
        }
    return sorted(seen.values(), key=lambda r: r["corp_code"])


def _get_json_retry(client: DartClient, code: str, attempts: int = 5, wait_s: float = 0.5) -> dict:
    """Windows에서 사용량·캐시 파일 교체가 일시적으로 PermissionError(백신·다른 프로세스 점유)가 나는 경우 재시도."""
    for i in range(attempts):
        try:
            return client.get_json(ENDPOINT, {"corp_code": code})
        except PermissionError:
            if i == attempts - 1:
                raise
            time.sleep(wait_s * (i + 1))
    raise AssertionError("unreachable")  # pragma: no cover


def fetch_company_profiles(
    client: DartClient,
    corp_codes: list[str],
    failures: list[dict] | None = None,
) -> Iterator[dict]:
    """상장사 개황(company.json)을 corp_code 순서대로 yield. 013(데이터 없음)·개별 오류는 건너뛴다.

    건너뛴 건은 failures(있으면)에 {"corp_code", "reason"}로 기록. 한도 초과·인증 오류는 전파한다
    (이미 받은 응답은 캐시에 있어 재실행 시 이어받는다).
    """
    for code in corp_codes:
        try:
            data = _get_json_retry(client, code)
        except (DartRateLimitError, DartAuthError):
            raise
        except DartApiError as exc:
            if failures is not None:
                failures.append({"corp_code": code, "reason": getattr(exc, "status", None) or "error"})
            logger.warning("company %s failed: status=%s", code, getattr(exc, "status", None))
            continue
        if str(data.get("status")) != "000":
            if failures is not None:
                failures.append({"corp_code": code, "reason": str(data.get("status"))})
            continue
        profile = {k: v for k, v in data.items() if k not in ("status", "message")}
        profile["corp_code"] = code
        yield profile


def build_evidence(profile: dict) -> Evidence:
    """기업개황 1건 -> Evidence (DART_API, api_endpoint="company", filer_id=corp_code)."""
    code = str(profile["corp_code"])
    snippet = f"기업개황 corp_code={code} corp_cls={_clean(profile.get('corp_cls')) or ''}"
    return Evidence(
        evidence_id=make_evidence_id("DART_API", None, ENDPOINT, code, snippet),
        source_type="DART_API",
        rcept_no=None,
        report_name="기업개황",
        rcept_dt=None,
        bsns_year=None,
        api_endpoint=ENDPOINT,
        doc_locator=code,
        snippet=snippet,
        url=EVIDENCE_URL.format(corp_code=code),
        filer_id=code,
    )


def build_entities(corp_codes: list[dict], profiles: Iterable[dict]) -> Iterator[Entity]:
    """corpCode 목록 + 개황 -> Entity(corp_code 오름차순). 개황이 있는 법인은 evidence_ids에 개황 근거 1개.

    - 종목코드 보유: market = corp_cls 매핑(개황 없으면 UNKNOWN). 개황 corp_name이 있으면 corpCode명과 다를 때 alias.
    - 종목코드 없음: market = UNLISTED (개황이 있어도 corp_cls가 있으면 그 값 사용).
    """
    by_code = {str(p["corp_code"]): p for p in profiles}
    for row in sorted(corp_codes, key=lambda r: r["corp_code"]):
        code = row["corp_code"]
        stock = _clean(row.get("stock_code"))
        prof = by_code.get(code)
        market: Market = "UNLISTED" if not stock else "UNKNOWN"
        name = row.get("corp_name") or ""
        name_en = _clean(row.get("corp_eng_name"))
        aliases: list[str] = []
        induty = corp_reg = biz_reg = None
        evidence_ids: list[str] = []
        if prof:
            cls = _clean(prof.get("corp_cls"))
            if cls in CORP_CLS_MARKET:
                market = CORP_CLS_MARKET[cls]
            stock = stock or _clean(prof.get("stock_code"))
            name = _clean(prof.get("corp_name")) or name
            name_en = _clean(prof.get("corp_name_eng")) or name_en
            for a in (row.get("corp_name"), _clean(prof.get("stock_name"))):
                if a and a != name and a not in aliases:
                    aliases.append(a)
            induty = _clean(prof.get("induty_code"))
            corp_reg = _clean(prof.get("jurir_no"))
            biz_reg = _clean(prof.get("bizr_no"))
            evidence_ids.append(build_evidence({**prof, "corp_code": code}).evidence_id)
        yield Entity(
            entity_id=code,
            kind="ORG",
            name_ko=name,
            name_en=name_en,
            aliases=aliases,
            stock_code=stock,
            market=market,
            induty_code=induty,
            corp_reg_no=corp_reg,
            biz_reg_no=biz_reg,
            is_resolved=True,
            evidence_ids=evidence_ids,
        )


def run(client: DartClient, data_dir: Path, listed_only: bool = True) -> dict:
    """전체 파이프라인. 통계 dict 반환(수치·실패 목록)."""
    t0 = time.monotonic()
    corps = fetch_corp_codes(client)
    listed = [r for r in corps if r["stock_code"]]
    failures: list[dict] = []
    profiles = list(fetch_company_profiles(client, [r["corp_code"] for r in listed], failures))
    targets = listed if listed_only else corps
    entities = list(build_entities(targets, profiles))
    evidences = [build_evidence(p) for p in sorted(profiles, key=lambda p: p["corp_code"])]
    n_ent = write_jsonl(Path(data_dir) / ENTITIES_REL, entities)
    n_ev = write_jsonl(Path(data_dir) / EVIDENCE_REL, evidences)
    listed_ids = {r["corp_code"] for r in listed}
    listed_entities = [e for e in entities if e.entity_id in listed_ids]
    return {
        "corp_codes_total": len(corps),
        "with_stock_code": len(listed),
        "entities": n_ent,
        "evidence": n_ev,
        "entities_by_market": dict(Counter(e.market for e in entities)),
        "listed_entities_by_market": dict(Counter(e.market for e in listed_entities)),
        "profile_failures": failures,
        "listed_entity_ratio": (len(listed_entities) / len(listed)) if listed else 1.0,
        "listed_with_profile": len(profiles),
        "elapsed_s": round(time.monotonic() - t0, 1),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m kgraph.ingest.dart.corp_master")
    ap.add_argument("--listed-only", action="store_true", help="종목코드 보유 법인만 Entity로 생성")
    ap.add_argument("--daily-limit", type=int, default=19000)
    args = ap.parse_args(argv)
    logging.basicConfig(level=logging.WARNING)
    settings = get_settings()
    data_dir = Path(settings.data_dir)
    with DartClient(settings, data_dir / "raw" / "dart", daily_limit=args.daily_limit) as client:
        try:
            stats = run(client, data_dir, listed_only=args.listed_only)
        except DartRateLimitError as exc:
            print(f"STOPPED: rate limit ({exc}); 재실행하면 캐시로 이어받습니다.", file=sys.stderr)
            return 2
        usage = client.usage_today()
    for k, v in stats.items():
        if k == "profile_failures":
            print(f"profile_failures: {len(v)}")
        else:
            print(f"{k}: {v}")
    print(f"dart_usage_today: {usage}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
