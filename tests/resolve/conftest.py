"""F-08 테스트 공용 픽스처: 작은 마스터·이름표·RawRelation 생성기(실데이터·네트워크 미사용)."""
from __future__ import annotations

from datetime import date

import pytest

from kgraph.common.ids import make_evidence_id
from kgraph.common.models import Entity, Evidence
from kgraph.ingest.dart.ownership import EntityRef, RawRelation

EP_INV = "otrCprInvstmntSttus"
EP_MAJ = "hyslrSttus"


def ent(eid: str, name: str, *, market: str = "KOSPI", aliases: list[str] | None = None,
        stock: str | None = "000001") -> Entity:
    return Entity(entity_id=eid, kind="ORG", name_ko=name, aliases=aliases or [], market=market,
                  stock_code=stock if market != "UNLISTED" else None)


def evidence(filer: str, endpoint: str = EP_INV, rcept_no: str = "20260318000001") -> Evidence:
    return Evidence(
        evidence_id=make_evidence_id("DART_API", rcept_no, endpoint, None, None), source_type="DART_API",
        rcept_no=rcept_no, report_name="사업보고서 (2025.12)", rcept_dt=date(2026, 3, 18), bsns_year=2025,
        api_endpoint=endpoint, doc_locator=None, snippet=None,
        url=f"https://dart.fss.or.kr/dsaf001/main.do?rcpNo={rcept_no}", filer_id=filer)


def inv(filer: str, filer_name: str, dst_name: str, *, ratio=None, shares=None, book=None, purpose=None,
        rcept_no: str = "20260318000001") -> RawRelation:
    """타법인출자현황 행: src=제출회사(corp_code 있음), dst=원문명."""
    return RawRelation(
        rel_type="HOLDS_SHARES",
        src_ref=EntityRef(corp_code=filer, name_raw=filer_name, kind_hint="ORG"),
        dst_ref=EntityRef(corp_code=None, name_raw=dst_name, kind_hint="ORG"),
        props={"share_ratio": ratio, "shares": shares, "book_value_krw": book, "acquisition_purpose": purpose},
        basis_date=date(2025, 12, 31), disclosed_at=date(2026, 3, 18),
        evidence=evidence(filer, EP_INV, rcept_no))


def maj(filer: str, filer_name: str, holder: str, *, hint="PERSON", ratio=None, shares=None,
        share_class="COMMON", role="RELATED_PARTY", relate="특수관계인",
        rcept_no: str = "20260318000002") -> RawRelation:
    """최대주주현황 행: src=주주 원문명, dst=제출회사."""
    return RawRelation(
        rel_type="HOLDS_SHARES",
        src_ref=EntityRef(corp_code=None, name_raw=holder, kind_hint=hint),
        dst_ref=EntityRef(corp_code=filer, name_raw=filer_name, kind_hint="ORG"),
        props={"share_ratio": ratio, "shares": shares, "share_class": share_class, "holder_role": role,
               "holder_relation_raw": relate},
        basis_date=date(2025, 12, 31), disclosed_at=date(2026, 3, 18),
        evidence=evidence(filer, EP_MAJ, rcept_no))


@pytest.fixture
def master() -> list[Entity]:
    return [
        ent("00126380", "삼성전자(주)", aliases=["삼성전자"]),
        ent("00149655", "삼성물산(주)", aliases=["삼성물산"]),
        ent("00126229", "삼성물산(주)", market="UNKNOWN", aliases=["삼성물산"]),   # 구 삼성물산(E)
        ent("00148540", "CJ(주)"),
        ent("00266961", "네이버(주)", aliases=["NAVER"]),
        ent("00244455", "(주)케이티앤지", aliases=["케이티앤지"]),
        ent("00356361", "(주)LG화학"),
        ent("00106641", "기아(주)", aliases=["기아"]),
        ent("00302801", "(주)디아이디", market="KOSDAQ"),
        ent("00164742", "현대자동차(주)"),
    ]


@pytest.fixture
def directory() -> list[Entity]:
    """corpCode 이름표 흉내(비상장). 마스터와 같은 corp_code는 corpCode 이름만 더해진다."""
    return [
        ent("00126380", "삼성전자", market="UNKNOWN"),
        ent("01000001", "충주보라매", market="UNLISTED"),
        ent("01000002", "대원", market="UNLISTED"),
        ent("01000003", "대원", market="UNLISTED"),                     # 동명 법인
        ent("01000004", "송도랜드마크시티유한회사", market="UNLISTED"),
        ent("01000005", "송도랜드마크시티", market="UNLISTED"),          # 같은 이름, 형태만 다름(주식회사)
        ent("01000006", "씨제이", market="UNLISTED"),                   # 무관한 비상장 "씨제이"
        ent("01000007", "코크렙서면위탁관리부동산투자회사", market="UNLISTED"),
        ent("01000008", "에스티엘제15호사모투자", market="UNLISTED"),
        ent("01000009", "피에이디개발", market="UNLISTED"),
        ent("01000010", "와이디엘제삼차", market="UNLISTED"),
        ent("01000011", "파스토", market="UNLISTED"),
        ent("01000012", "포스코엠씨머티리얼즈", market="UNLISTED"),
    ]


@pytest.fixture
def mk():
    """빌더 묶음(테스트 모듈끼리 import 금지 규칙 때문에 픽스처로 노출): mk.inv / mk.maj / mk.ent / mk.evidence"""
    from types import SimpleNamespace
    return SimpleNamespace(inv=inv, maj=maj, ent=ent, evidence=evidence, EP_INV=EP_INV, EP_MAJ=EP_MAJ)
