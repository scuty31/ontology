"""ID 생성 (F-00). 모든 ID는 내용 해시로 결정론적으로 만든다(0.3-5)."""
from __future__ import annotations

import hashlib
import json
import math
import re
import unicodedata
from datetime import date, datetime
from decimal import Decimal


def _sha1(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def make_id(prefix: str, *parts: str) -> str:
    """prefix + ":" + sha1("|".join(parts))[:16]"""
    return f"{prefix}:{_sha1('|'.join(parts))[:16]}"


def make_relation_id(rel_type: str, src_id: str, dst_id: str, basis_date: date,
                     share_class: str | None, primary_evidence_id: str,
                     merge_key: str | None = None) -> str:
    """[v0.2, CR-02] share_class가 None이면 빈 문자열과 동일 취급.

    [CR-20] merge_key가 None/""이면 6개 값 공식(M1·DART_API·FTC ID 불변), 값이 있으면
    7번째 해시 입력으로 덧붙인다. merge_key는 llm_merge_key()로만 만든다.
    """
    parts = [rel_type, src_id, dst_id, basis_date.isoformat(), share_class or "",
             primary_evidence_id]
    if merge_key:
        parts.append(merge_key)
    return make_id("rel", *parts)


def _mk_amount(x: object) -> str:
    if x is None:
        return ""
    if isinstance(x, bool) or not isinstance(x, (int, float, Decimal)):
        raise TypeError(f"amount_orig 타입 오류: {type(x).__name__}")
    f = float(x)
    if not math.isfinite(f):
        raise ValueError("amount_orig는 유한한 수여야 합니다")
    d = Decimal(repr(f)).normalize()
    return "0" if d == 0 else format(d, "f")


def _mk_str(x: object, name: str) -> str:
    if x is None:
        return ""
    if not isinstance(x, str):
        raise TypeError(f"{name} 타입 오류: {type(x).__name__}")
    return x


def _mk_date(x: object, name: str) -> str:
    if x is None:
        return ""
    if isinstance(x, datetime) or not isinstance(x, date):
        raise TypeError(f"{name} 타입 오류: {type(x).__name__}")
    return x.isoformat()


def llm_merge_key(amount_orig: object, currency: object, creditor_name: object,
                  start_date: object, end_date: object) -> str:
    """[CR-20] F-16 병합 키 정규 문자열 = JSON 배열 [금액, 통화, 채권자, 시작일, 종료일].

    금액: None -> "", int/float/Decimal -> 정규 십진 문자열(지수 표기 없음, -0 -> "0"),
    bool/그 밖 -> TypeError, NaN/inf -> ValueError. 통화·채권자: None -> "", str 그대로
    (대소문자·공백 가공 없음, 정규화는 F-16 몫). 날짜: None -> "", date -> isoformat
    (datetime·문자열은 TypeError). 모든 칸이 비어도 '["","","","",""]'.
    float로 바꾼 뒤 정규화하므로 2^53 넘는 정수는 float 정밀도를 따른다
    (F-16 저장값이 float라 일치).
    """
    cells = [_mk_amount(amount_orig), _mk_str(currency, "currency"),
             _mk_str(creditor_name, "creditor_name"),
             _mk_date(start_date, "start_date"), _mk_date(end_date, "end_date")]
    return json.dumps(cells, ensure_ascii=False, separators=(",", ":"))


def make_anonymous_id(reporter_corp_code: str, name_raw: str) -> str:
    """[v0.2, CR-06] "ANO:" + sha1(reporter_corp_code + name_raw)[:12]"""
    return "ANO:" + _sha1(reporter_corp_code + name_raw)[:12]


# ---- 아래는 0.4절 주석에 정의된 ID 규칙을 한곳에 모은 보조 함수(인터페이스 추가분) ----
def make_evidence_id(source_type: str, rcept_no: str | None, api_endpoint: str | None,
                     doc_locator: str | None, snippet: str | None) -> str:
    """"ev:"+sha1(source_type|rcept_no|api_endpoint|doc_locator|snippet)[:16]; None은 빈 문자열."""
    return make_id("ev", source_type, rcept_no or "", api_endpoint or "",
                   doc_locator or "", snippet or "")


def make_unresolved_id(name_raw: str) -> str:
    """"UNR:"+sha1(정규화명)[:12]"""
    return "UNR:" + _sha1(normalize_corp_name(name_raw))[:12]


def make_person_id(reporter_corp_code: str, name: str) -> str:
    """"PER:"+sha1(소속법인 corp_code+이름)[:12]"""
    return "PER:" + _sha1(reporter_corp_code + name)[:12]


def make_path_id(relation_ids: list[str]) -> str:
    """"path:"+sha1(relation_id들)[:16] (relation_id를 "|"로 이은 문자열의 해시)"""
    return make_id("path", *relation_ids)


def make_fact_id(entity_id: str, fiscal_year: int, account: str, fs_div: str) -> str:
    return make_id("fin", entity_id, str(fiscal_year), account, fs_div)


def make_extraction_id(model_id: str | None, prompt_version: str | None, pipeline_version: str,
                       rule_version: str | None = None) -> str:
    """[CR-22] rule_version이 없으면 3개 값 공식(기존 ID 불변), 있으면 해시 입력 끝에 더한다."""
    parts = [model_id or "", prompt_version or "", pipeline_version]
    if rule_version:
        parts.append(rule_version)
    if any("|" in part for part in parts):
        raise ValueError("버전 문자열에 '|'를 쓸 수 없습니다")
    return make_id("ext", *parts)


def make_group_id(ftc_group_code: str | None, group_name: str | None = None) -> str:
    if ftc_group_code and ftc_group_code.strip():
        return "GRP:" + ftc_group_code
    normalized = normalize_corp_name(group_name or "")
    if not normalized:
        raise ValueError("집단 코드 또는 집단명이 필요합니다")
    return "GRP:NAME-" + _sha1(normalized)[:12]


# ---- 법인명 정규화 ----
_CORP_FORM_RE = re.compile(r"[\(\[]\s*주\s*[\)\]]|주식회사")


def normalize_corp_name(name: str) -> str:
    """매칭용 키. NFKC(전각→반각, ㈜→(주)) → 공백 제거 → (주)/[주]/주식회사 제거 → 영문 소문자.

    다른 법인 형태(유한회사, (유), (재) 등)는 의미가 달라질 수 있어 건드리지 않는다.
    """
    text = unicodedata.normalize("NFKC", name)
    text = re.sub(r"\s+", "", text)
    text = _CORP_FORM_RE.sub("", text)
    return text.casefold()
