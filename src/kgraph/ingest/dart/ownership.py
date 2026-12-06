"""F-03 지분 데이터 수집: 타법인 출자현황(otrCprInvstmntSttus)·최대주주현황(hyslrSttus) -> RawRelation.

- RawRelation/EntityRef 는 F-08(엔터티 해소)의 입력 포맷이다. 상대방 식별은 하지 않고 원문 이름을 보존한다.
- ID 는 직접 해시하지 않는다(D-29/D-46): evidence_id 는 ids.make_evidence_id 로만 만든다.
  (relation_id 는 F-08 이 끝점 해소 후 ids.make_relation_id 로 만든다. 여기서는 만들지 않는다.)
- 실데이터에서 확인되지 않은 필드·값은 "[미확인]" 주석으로 표시했다(T-16에서 확인).
- 진행 상태: {out_dir}/ownership_{year}.parts/{corp_code}.meta.json (회사별 원자 기록) -> 한도 오류 후 재개.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import os
import re
import sys
from collections.abc import Iterable, Iterator
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel

from kgraph.common.ids import make_evidence_id
from kgraph.common.models import EntityKind, Evidence, RelType
from kgraph.ingest.dart.client import CallInfo
from kgraph.ingest.dart.errors import DartApiError, DartAuthError, DartError, DartRateLimitError

logger = logging.getLogger(__name__)
_KST = timezone(timedelta(hours=9))

EP_INVESTMENT = "otrCprInvstmntSttus"
EP_MAJOR = "hyslrSttus"
Kind = Literal["investment", "major_shareholder"]

CONFIG_DIR_ENV = "KGRAPH_CONFIG_DIR"
_DEFAULT_CONFIG_DIR = Path(__file__).resolve().parents[4] / "config"

_REPORT_NAMES = {"11011": "사업보고서", "11012": "반기보고서", "11013": "1분기보고서", "11014": "3분기보고서"}
_TOTAL_NAMES = {"합계", "계", "소계", "총계", "합산"}
# D-80/2.7: nm 자리에 주식 종류 단어가 들어온 열 어긋남(column_shift) 행은 건너뛴다
_STOCK_WORD_NAMES = {"보통주", "보통주식", "우선주", "우선주식", "종류주식"}
_DEFAULT_DITTO: tuple = ()
# D-108: 실제 피출자 이름이 없는 자리표시 값(scripts/t34_sc02_gap.py PLACEHOLDER 와 같은 집합)
_INVESTEE_PLACEHOLDERS = {"-", "", "해당사항없음", "해당사항 없음", "없음", "N/A"}


def has_actual_investee_row(rows: list[dict]) -> bool:
    """타법인출자현황 응답에 실제 피출자 이름 행이 1개 이상 있는가(D-108).
    inv_prm 앞뒤 공백 제거 값이 자리표시 값이 아니고, 공백을 모두 뺀 값이 '합계'가 아닌 행."""
    for r in rows:
        n = str(r.get("inv_prm", "")).strip()
        if n not in _INVESTEE_PLACEHOLDERS and n.replace(" ", "") != "합계":
            return True
    return False


# --------------------------------------------------------------------------- 모델 (F-08 입력 포맷)
class EntityRef(BaseModel):
    corp_code: str | None        # 이미 알면
    name_raw: str
    kind_hint: EntityKind | None  # 최대주주의 개인/법인 구분 등


class RawRelation(BaseModel):
    rel_type: RelType
    src_ref: EntityRef
    dst_ref: EntityRef
    props: dict
    basis_date: date
    disclosed_at: date
    evidence: Evidence


# --------------------------------------------------------------------------- 숫자·날짜 정규화
_NUM_RE = re.compile(r"^\(?-?\d+(\.\d+)?\)?$")


def parse_number(value: Any) -> float | None:
    """"1,234" -> 1234.0, "-"/""/None -> None, "(1,234)" 와 "-1,234" -> 음수. 해석 불가면 None."""
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    s = str(value).strip().replace(",", "").replace(" ", "")
    if s in ("", "-", "--", "N/A", "해당없음"):
        return None
    if not _NUM_RE.match(s):
        return None
    neg = s.startswith("(") and s.endswith(")")
    s = s.strip("()")
    n = float(s)
    return -n if neg else n


def parse_int(value: Any) -> int | None:
    n = parse_number(value)
    return None if n is None else int(round(n))


def _norm_space(s: Any) -> str:
    return re.sub(r"\s+", "", str(s)) if s is not None else ""


def _clean(s: Any) -> str | None:
    if s is None:
        return None
    t = str(s).strip()
    return t or None


def _none_if_dash(s: str | None) -> str | None:
    """실데이터 결측 표기 "-"(T-16 확인)는 None."""
    return None if s in (None, "-") else s


def parse_date(value: Any) -> date | None:
    """"2025-12-31", "2025.12.31", "20251231" 형식. 해석 불가면 None."""
    if not value:
        return None
    m = re.match(r"^\s*(\d{4})[-./]?(\d{2})[-./]?(\d{2})", str(value))
    if not m:
        return None
    try:
        return date(int(m[1]), int(m[2]), int(m[3]))
    except ValueError:
        return None


def disclosed_at_from_rcept_no(rcept_no: str | None) -> date | None:
    """rcept_no 앞 8자리(YYYYMMDD) = 접수일."""
    if not rcept_no or len(rcept_no) < 8 or not rcept_no[:8].isdigit():
        return None
    return parse_date(rcept_no[:8])


# --------------------------------------------------------------------------- 매핑 설정
def config_dir() -> Path:
    return Path(os.environ[CONFIG_DIR_ENV]) if os.environ.get(CONFIG_DIR_ENV) else _DEFAULT_CONFIG_DIR


class ShareClassMap:
    """stock_knd -> COMMON/PREFERRED/OTHER. classify() 는 (분류, 명시 매핑 여부)를 돌려준다."""

    def __init__(self, exact: dict[str, str] | None = None, contains: list[tuple[str, str]] | None = None,
                 default: str = "OTHER", provisional: bool = True, ditto_marks: Iterable[str] = _DEFAULT_DITTO):
        self.ditto = {_norm_space(x) for x in ditto_marks}
        self.exact = {_norm_space(k): v for k, v in (exact or {}).items()}
        self.contains = [(_norm_space(k), v) for k, v in (contains or [])]
        self.default = default
        self.provisional = provisional

    @classmethod
    def load(cls, path: Path | None = None) -> "ShareClassMap":
        data = yaml.safe_load(Path(path or config_dir() / "share_class_map.yaml").read_text(encoding="utf-8")) or {}
        return cls(data.get("exact"), [tuple(x) for x in data.get("contains", [])],
                   data.get("default", "OTHER"), bool(data.get("provisional", False)),
                   data.get("ditto_marks") or ())

    def is_ditto(self, raw: Any) -> bool:
        key = _norm_space(raw)
        return key != "" and key in self.ditto

    def classify(self, raw: Any) -> tuple[str, bool]:
        key = _norm_space(raw)
        if key in self.exact:
            return self.exact[key], True
        for sub, cls_ in self.contains:
            if sub and sub in key:
                return cls_, True
        return self.default, False


class HolderRoleMap:
    """relate -> LARGEST_SHAREHOLDER/RELATED_PARTY. classify() 는 (역할, 명시 목록 포함 여부)."""

    def __init__(self, largest: Iterable[str] = (), related: Iterable[str] = (),
                 default: str = "RELATED_PARTY", provisional: bool = True,
                 ditto_marks: Iterable[str] = _DEFAULT_DITTO, fallback_first_row_if_none: bool = False):
        self.ditto = {_norm_space(x) for x in ditto_marks}
        self.fallback_first_row = fallback_first_row_if_none
        self.largest = {_norm_space(x) for x in largest}
        self.related = {_norm_space(x) for x in related}
        self.default = default
        self.provisional = provisional

    @classmethod
    def load(cls, path: Path | None = None) -> "HolderRoleMap":
        data = yaml.safe_load(Path(path or config_dir() / "holder_role_map.yaml").read_text(encoding="utf-8")) or {}
        return cls(data.get("largest_shareholder", []), data.get("related_party", []),
                   data.get("default", "RELATED_PARTY"), bool(data.get("provisional", False)),
                   data.get("ditto_marks") or (), bool(data.get("fallback_first_row_if_none", False)))

    def is_ditto(self, raw: Any) -> bool:
        key = _norm_space(raw)
        return key != "" and key in self.ditto

    def classify(self, raw: Any) -> tuple[str, bool]:
        key = _norm_space(raw)
        if key in self.largest:
            return "LARGEST_SHAREHOLDER", True
        return self.default, key in self.related


# --------------------------------------------------------------------------- 집계(빈도표·U-06)
class OwnershipTally:
    """stock_knd·relate 빈도표, 건너뛴 행, U-06(같은 보고서 내 같은 피출자 다중 행) 집계. JSON 직렬화 가능."""

    def __init__(self, data: dict | None = None):
        d = data or {}
        self.stock_knd: dict[str, dict] = d.get("stock_knd", {})
        self.relate: dict[str, dict] = d.get("relate", {})
        self.skipped: dict[str, int] = d.get("skipped", {})
        self.dup_investee: dict = d.get("dup_investee", {"reports": 0, "extra_rows": 0, "examples": []})
        self.anomalies: dict[str, int] = d.get("anomalies", {})
        self.largest_inferred: list[dict] = d.get("largest_inferred", [])   # fallback 적용 보고서(D-80)
        self.column_shift: list[dict] = d.get("column_shift", [])           # column_shift 행을 건너뛴 보고서(T-18b)
        self.ratio_out_of_range_rows: list[dict] = d.get("ratio_out_of_range_rows", [])   # R-1(D-109): 범위 밖 원문 행

    def to_dict(self) -> dict:
        return {"stock_knd": self.stock_knd, "relate": self.relate, "skipped": self.skipped,
                "dup_investee": self.dup_investee, "anomalies": self.anomalies,
                "largest_inferred": self.largest_inferred, "column_shift": self.column_shift,
                "ratio_out_of_range_rows": self.ratio_out_of_range_rows}

    def count_value(self, table: str, raw: Any, mapped: str, matched: bool) -> None:
        t = getattr(self, table)
        e = t.setdefault("" if raw is None else str(raw), {"count": 0, "mapped": mapped, "matched": matched})
        e["count"] += 1

    def skip(self, reason: str) -> None:
        self.skipped[reason] = self.skipped.get(reason, 0) + 1

    def anomaly(self, reason: str) -> None:
        self.anomalies[reason] = self.anomalies.get(reason, 0) + 1

    def merge(self, other: "OwnershipTally") -> None:
        for table in ("stock_knd", "relate"):
            mine = getattr(self, table)
            for k, v in getattr(other, table).items():
                e = mine.setdefault(k, {"count": 0, "mapped": v["mapped"], "matched": v["matched"]})
                e["count"] += v["count"]
        for k, v in other.skipped.items():
            self.skipped[k] = self.skipped.get(k, 0) + v
        for k, v in other.anomalies.items():
            self.anomalies[k] = self.anomalies.get(k, 0) + v
        self.largest_inferred.extend(other.largest_inferred)
        self.column_shift.extend(other.column_shift)
        self.ratio_out_of_range_rows.extend(other.ratio_out_of_range_rows)
        self.dup_investee["reports"] += other.dup_investee["reports"]
        self.dup_investee["extra_rows"] += other.dup_investee["extra_rows"]
        room = 30 - len(self.dup_investee["examples"])
        self.dup_investee["examples"].extend(other.dup_investee["examples"][:max(room, 0)])

    def unmapped(self, table: str) -> list[str]:
        return sorted(k for k, v in getattr(self, table).items() if not v["matched"])


# --------------------------------------------------------------------------- 파싱
_CORP_MARKERS = ("(주)", "㈜", "주식회사", "유한회사", "유한책임", "합자회사", "합명회사", "재단", "조합", "은행",
                 "공사", "공단", "펀드", "투자", "홀딩스", "파트너스", "Co.", "Inc", "Ltd", "Corp", "LLC", "L.P",
                 "학원", "학교법인", "(학)", "기금", "센터", "사우회", "회사", "협회", "보험", "증권", "캐피탈", "자산운용", "연합회", "(유)", "(재)", "(사)", "(합)")


def guess_kind_hint(name: str) -> EntityKind | None:
    """최대주주 이름으로 개인/법인 힌트. 확신 없으면 None(F-08이 판단). [미확인] 실데이터로 정확도 확인 필요."""
    if any(m.lower() in name.lower() for m in _CORP_MARKERS):
        return "ORG"
    if re.fullmatch(r"[가-힣]{2,4}", name.replace(" ", "")):
        return "PERSON"
    return None


def _report_name(reprt_code: str, basis: date) -> str:
    return f"{_REPORT_NAMES.get(reprt_code, '정기보고서')} ({basis.year}.{basis.month:02d})"


def _make_evidence(rcept_no: str, endpoint: str, corp_code: str, bsns_year: int, reprt_code: str,
                   basis: date) -> Evidence:
    """(보고서, API) 단위 Evidence 1개. doc_locator·snippet 은 비워 같은 보고서 행들이 공유한다(CR-05)."""
    return Evidence(
        evidence_id=make_evidence_id("DART_API", rcept_no, endpoint, None, None),
        source_type="DART_API",
        rcept_no=rcept_no,
        report_name=_report_name(reprt_code, basis),
        rcept_dt=disclosed_at_from_rcept_no(rcept_no),
        bsns_year=bsns_year,
        api_endpoint=endpoint,
        doc_locator=None,
        snippet=None,
        url=f"https://dart.fss.or.kr/dsaf001/main.do?rcpNo={rcept_no}",
        filer_id=corp_code,
    )


def _ratio(tally: OwnershipTally, value: Any, ctx: dict | None = None) -> float | None:
    """지분율 파싱. 0~100 밖이면 None(R-1, D-109: 관계 행은 남기고 값만 null) + 건수·원문 행 목록 기록."""
    r = parse_number(value)
    if value not in (None, "", "-") and r is None:
        tally.anomaly("unparsable_number")
    if r is not None and not (0 <= r <= 100):
        tally.anomaly("ratio_out_of_range")
        tally.ratio_out_of_range_rows.append({**(ctx or {}), "raw_value": value})
        return None
    return r


def to_raw_relations(rows: list[dict], kind: Kind, corp_code: str, bsns_year: int, *,
                     reprt_code: str = "11011",
                     share_class_map: ShareClassMap | None = None,
                     holder_role_map: HolderRoleMap | None = None,
                     tally: OwnershipTally | None = None,
                     book_value_multiplier: int = 1) -> Iterator[RawRelation]:
    """API 응답 행 -> RawRelation.

    investment        : src=corp_code(출자자, 제출 회사), dst=inv_prm(피출자 원문명). props 에 share_class 등 3키 없음.
    major_shareholder : src=nm(주주 원문명), dst=corp_code(제출 회사). share_class/holder_role/holder_relation_raw 필수.
    book_value_multiplier: 장부가액 -> 원 환산 배수(U-07 미결정, 기본 1 = 응답 값이 원 단위라고 가정 [미확인]).
    """
    if kind not in ("investment", "major_shareholder"):
        raise ValueError(f"unknown kind: {kind}")
    tally = tally if tally is not None else OwnershipTally()
    sc_map = share_class_map or ShareClassMap.load()
    hr_map = holder_role_map or HolderRoleMap.load()
    endpoint = EP_INVESTMENT if kind == "investment" else EP_MAJOR
    evidences: dict[str, Evidence] = {}
    seen_dst: dict[str, dict[str, int]] = {}   # rcept_no -> {정규화 피출자명: 행 수} (U-06)
    prev_row: dict[str, dict] = {}              # rcept_no -> 앞 행 유효 값(ditto 승계용)
    major_by_report: dict[str, list[RawRelation]] = {}
    shift_by_report: dict[str, int] = {}        # rcept_no -> column_shift 로 건너뛴 행 수

    for row in rows:
        rcept_no = _clean(row.get("rcept_no"))
        disclosed = disclosed_at_from_rcept_no(rcept_no)
        if disclosed is None:
            tally.skip("no_valid_rcept_no")
            continue
        # 기준일: stlm_dt 사용 [미확인: 두 API 모두 stlm_dt 제공 여부]. 없으면 사업연도말(사업보고서 가정).
        basis = parse_date(row.get("stlm_dt")) or date(bsns_year, 12, 31)
        if rcept_no not in evidences:
            evidences[rcept_no] = _make_evidence(rcept_no, endpoint, corp_code, bsns_year, reprt_code, basis)
        ev = evidences[rcept_no]

        if kind == "investment":
            name = _clean(row.get("inv_prm"))
            if name is None or name == "-":
                tally.skip("empty_name")
                continue
            if _norm_space(name) in _TOTAL_NAMES:
                tally.skip("total_row")
                continue
            counts = seen_dst.setdefault(rcept_no, {})
            key = _norm_space(name)
            counts[key] = counts.get(key, 0) + 1
            if counts[key] == 2:
                tally.dup_investee["reports"] += 1
                if len(tally.dup_investee["examples"]) < 30:
                    tally.dup_investee["examples"].append({"filer": corp_code, "rcept_no": rcept_no, "name": name})
            if counts[key] >= 2:
                tally.dup_investee["extra_rows"] += 1
            bv = parse_int(row.get("trmend_blce_acntbk_amount"))
            props = {
                "share_ratio": _ratio(tally, row.get("trmend_blce_qota_rt"), {
                    "corp_code": corp_code, "rcept_no": rcept_no, "api": endpoint,
                    "name_raw": _clean(row.get("inv_prm"))}),
                "shares": parse_int(row.get("trmend_blce_qy")),
                "book_value_krw": None if bv is None else bv * book_value_multiplier,
                "acquisition_purpose": _none_if_dash(_clean(row.get("invstmnt_purps"))),
            }
            yield RawRelation(
                rel_type="HOLDS_SHARES",
                src_ref=EntityRef(corp_code=corp_code, name_raw=_clean(row.get("corp_name")) or corp_code,
                                  kind_hint="ORG"),
                dst_ref=EntityRef(corp_code=None, name_raw=name, kind_hint="ORG"),
                props=props, basis_date=basis, disclosed_at=disclosed, evidence=ev)
        else:
            name = _clean(row.get("nm"))
            if name is None or name == "-":
                tally.skip("empty_name")
                continue
            if _norm_space(name) in _TOTAL_NAMES:
                tally.skip("total_row")
                continue
            if _norm_space(name) in _STOCK_WORD_NAMES:
                tally.skip("column_shift")   # D-80: 주주명 자리에 주식 종류 단어(열 어긋남)
                shift_by_report[rcept_no] = shift_by_report.get(rcept_no, 0) + 1
                continue
            raw_knd = _clean(row.get("stock_knd"))
            raw_rel = _clean(row.get("relate"))
            prev = prev_row.get(rcept_no)   # 같은 보고서의 바로 앞(처리된) 행의 유효 값
            if hr_map.is_ditto(name):
                # (a) 주주명 ditto: 앞 행의 nm·relate 승계(같은 주주의 다른 주식 종류 행). 앞 행이 없으면 원문 그대로.
                if prev is not None:
                    name, raw_rel = prev["nm"], prev["relate"]
                    tally.anomaly("ditto_nm_inherited")
                else:
                    tally.anomaly("ditto_nm_first_row")
            if sc_map.is_ditto(raw_knd):
                if prev is not None:
                    raw_knd = prev["stock_knd"]   # stock_knd ditto: 앞 행의 원문 stock_knd
                    tally.anomaly("ditto_stock_knd_inherited")
                else:
                    tally.anomaly("ditto_stock_knd_first_row")   # 승계할 앞 행 없음(T-19 이슈 3): 원문 그대로
            share_class, sc_ok = sc_map.classify(raw_knd)
            if hr_map.is_ditto(raw_rel):
                # (b) relate만 ditto: 승계하지 않고 RELATED_PARTY(앞 행이 본인이어도 다른 사람). 원문 기호 보존.
                role, hr_ok = "RELATED_PARTY", True
                tally.anomaly("ditto_relate_related_party")
            else:
                role, hr_ok = hr_map.classify(raw_rel)
            prev_row[rcept_no] = {"nm": name, "relate": raw_rel, "stock_knd": raw_knd}
            tally.count_value("stock_knd", raw_knd, share_class, sc_ok)
            tally.count_value("relate", raw_rel, role, hr_ok)
            props = {
                "share_ratio": _ratio(tally, row.get("trmend_posesn_stock_qota_rt"), {
                    "corp_code": corp_code, "rcept_no": rcept_no, "api": endpoint,
                    "name_raw": _clean(row.get("nm"))}),
                "shares": parse_int(row.get("trmend_posesn_stock_co")),
                "share_class": share_class,
                "holder_role": role,
                "holder_relation_raw": raw_rel,
            }
            major_by_report.setdefault(rcept_no, []).append(RawRelation(
                rel_type="HOLDS_SHARES",
                src_ref=EntityRef(corp_code=None, name_raw=name, kind_hint=guess_kind_hint(name)),
                dst_ref=EntityRef(corp_code=corp_code, name_raw=_clean(row.get("corp_name")) or corp_code,
                                  kind_hint="ORG"),
                props=props, basis_date=basis, disclosed_at=disclosed, evidence=ev))

    for rcept_no, n in shift_by_report.items():
        tally.column_shift.append({"corp_code": corp_code, "rcept_no": rcept_no, "skipped_rows": n})
    if kind == "major_shareholder":
        for rcept_no, rels in major_by_report.items():
            if hr_map.fallback_first_row:
                _apply_largest_fallback(rels, corp_code, rcept_no, tally)
            yield from rels


def _apply_largest_fallback(rels: list[RawRelation], corp_code: str, rcept_no: str, tally: OwnershipTally) -> None:
    """D-80 / neo4j_mapping 2.7-3: 보고서에 LARGEST 0명이면 첫 행 주주(정규화 이름 같은 행 전부)를 LARGEST 로.
    단 그 주주의 행별 지분율 최댓값이 보고서 최댓값과 같을 때만. 적용하면 tally.largest_inferred 에 기록."""
    if not rels or any(r.props["holder_role"] == "LARGEST_SHAREHOLDER" for r in rels):
        return
    first = _norm_space(rels[0].src_ref.name_raw)
    ratios_all = [r.props["share_ratio"] for r in rels if r.props["share_ratio"] is not None]
    ratios_first = [r.props["share_ratio"] for r in rels
                    if _norm_space(r.src_ref.name_raw) == first and r.props["share_ratio"] is not None]
    if not ratios_all or not ratios_first or max(ratios_first) != max(ratios_all):
        return
    for r in rels:
        if _norm_space(r.src_ref.name_raw) == first:
            r.props["holder_role"] = "LARGEST_SHAREHOLDER"
    tally.largest_inferred.append({"corp_code": corp_code, "rcept_no": rcept_no,
                                   "holder_name": rels[0].src_ref.name_raw})


# --------------------------------------------------------------------------- 수집
def _fetch(client: Any, endpoint: str, corp_code: str, bsns_year: int, reprt_code: str) -> list[dict]:
    data = client.get_json(endpoint, {"corp_code": corp_code, "bsns_year": bsns_year, "reprt_code": reprt_code})
    return list(data.get("list") or [])   # 013(데이터 없음)은 클라이언트가 빈 list 로 돌려준다


def cache_json_path(cache_dir: Path, endpoint: str, params: dict) -> Path:
    """DartClient 원응답 캐시 경로 {cache_dir}/{endpoint}/{sha1(키 제외 정렬 params)}.json (client._cache_base 와 같은 규칙)."""
    clean = {str(k): str(v) for k, v in sorted(params.items()) if str(k) != "crtfc_key" and v is not None}
    digest = hashlib.sha1(json.dumps(clean, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
    return Path(cache_dir) / endpoint / f"{digest}.json"


def _cached_requested_at(path: Path) -> str | None:
    try:
        v = json.loads(path.with_suffix(".meta.json").read_text(encoding="utf-8")).get("requested_at")
    except (OSError, ValueError, AttributeError):
        return None
    return v if isinstance(v, str) else None


class CacheOnlyClient:
    """DartClient 의 원응답 캐시({cache_dir}/{endpoint}/{sha1(정렬 params)}.json)만 읽는다. 네트워크·사용량 기록 없음.
    캐시에 없으면 DartApiError(재생성 중 호출 0 보장). 013 은 DartClient 처럼 빈 list.
    last_call(T-52): from_cache=True, attempts=0, requested_at=캐시 .meta.json 값, 캐시 없음 = error_kind CACHE_MISS."""

    def __init__(self, cache_dir: Path):
        self.cache_dir = Path(cache_dir)
        self.calls = 0
        self.last_call: CallInfo | None = None

    def get_json(self, endpoint: str, params: dict, use_cache: bool = True) -> dict:
        path = cache_json_path(self.cache_dir, endpoint, params)
        corp = params.get("corp_code")
        if not path.exists():
            self.last_call = CallInfo(True, 0, None, "CACHE_MISS")
            raise DartApiError(f"{endpoint}: cache miss for {corp} (cache-only mode)")
        data = json.loads(path.read_text(encoding="utf-8"))
        status = str(data.get("status", ""))
        requested_at = _cached_requested_at(path)
        if status == "000":
            self.last_call = CallInfo(True, 0, requested_at, None)
            return data
        if status == "013":
            self.last_call = CallInfo(True, 0, requested_at, None)
            return {"status": "013", "list": []}
        kind = "RATE_LIMIT" if status == "020" else "AUTH" if status in ("010", "011", "012") else "API"
        self.last_call = CallInfo(True, 0, requested_at, kind)
        raise DartApiError(f"{endpoint}: cached DART status {status}", status=status or None)


def fetch_investments(client: Any, corp_code: str, bsns_year: int, reprt_code: str = "11011") -> list[dict]:
    return _fetch(client, EP_INVESTMENT, corp_code, bsns_year, reprt_code)


def fetch_major_shareholders(client: Any, corp_code: str, bsns_year: int, reprt_code: str = "11011") -> list[dict]:
    return _fetch(client, EP_MAJOR, corp_code, bsns_year, reprt_code)


REGULAR_WINDOW_DAYS = 120   # 정기 제출 기간: 기준일 다음 날 ~ 기준일 + 120일(12월 결산이면 다음 해 4/30, D-70)


def report_facts(rels: list[RawRelation]) -> list[dict]:
    """보고서((rcept_no, API)) 단위 사실: 기준일·접수일·정기 기간 밖 여부, 최대주주 보고서는 LARGEST 인원 수."""
    out: dict[tuple[str, str], dict] = {}
    for r in rels:
        ev = r.evidence
        key = (ev.rcept_no or "", ev.api_endpoint or "")
        e = out.setdefault(key, {
            "rcept_no": key[0], "api": key[1], "basis_date": r.basis_date.isoformat(),
            "disclosed_at": r.disclosed_at.isoformat(),
            "out_of_window": not (0 < (r.disclosed_at - r.basis_date).days <= REGULAR_WINDOW_DAYS),
            "largest_names": []})
        if key[1] == EP_MAJOR and r.props.get("holder_role") == "LARGEST_SHAREHOLDER":
            n = _norm_space(r.src_ref.name_raw)
            if n not in e["largest_names"]:
                e["largest_names"].append(n)
    res = []
    for e in out.values():
        e["largest_count"] = len(e.pop("largest_names")) if e["api"] == EP_MAJOR else None
        res.append(e)
    return res


def _atomic_write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8", newline="\n")
    os.replace(tmp, path)


def _stem(year: int, reprt_code: str) -> str:
    return f"ownership_{year}" + ("" if reprt_code == "11011" else f"_{reprt_code}")


INTERRUPT_FILE = "_interrupt.json"   # 한도·인증 오류로 중단된 원인(매니페스트의 미처리 행 error_kind 용). 회사 meta 가 아니다.
_KEY_RE = re.compile(r"(crtfc_key=)[^&\s'\"]*")


def _safe_msg(msg: Any) -> str:
    """error_message: crtfc_key 값 제거(F-01 규칙) 후 300자."""
    return _KEY_RE.sub(r"\1***", str(msg))[:300]


def _call(client: Any, endpoint: str, corp_code: str, bsns_year: int, reprt_code: str) -> tuple[list[dict], str | None]:
    """_fetch 와 같되 응답 status 원문도 돌려준다(013 은 클라이언트가 {"status":"013","list":[]} 로 줌)."""
    data = client.get_json(endpoint, {"corp_code": corp_code, "bsns_year": bsns_year, "reprt_code": reprt_code})
    st = data.get("status")
    return list(data.get("list") or []), (str(st) if st is not None else None)


def _last_call(client: Any) -> CallInfo:
    lc = getattr(client, "last_call", None)
    return lc if isinstance(lc, CallInfo) else CallInfo()


def _to_kst_iso(utc_iso: str | None) -> str | None:
    if not utc_iso:
        return None
    try:
        dt = datetime.fromisoformat(utc_iso)
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(_KST).isoformat()


def _blank_ep(status: str) -> dict:
    return {"status": status, "dart_status": None, "reason": None, "error_kind": None, "error_message": None,
            "attempts": 0, "rcept_nos": [], "source_rows": 0, "relation_rows": 0, "skipped_rows": {},
            "called_at": None, "from_cache": False}


def _ok_ep(client: Any, rows: list[dict], dart_status: str | None, prior_attempts: int) -> dict:
    lc = _last_call(client)
    e = _blank_ep("OK" if rows else "EMPTY")
    e.update(dart_status=dart_status, attempts=prior_attempts + lc.attempts, from_cache=lc.from_cache,
             called_at=_to_kst_iso(lc.requested_at), source_rows=len(rows),
             rcept_nos=sorted({_clean(r.get("rcept_no")) for r in rows if _clean(r.get("rcept_no"))}))
    return e


def _error_kind(client: Any, exc: Exception) -> str:
    k = _last_call(client).error_kind
    if k:
        return k
    if isinstance(exc, DartRateLimitError):
        return "RATE_LIMIT"
    if isinstance(exc, DartAuthError):
        return "AUTH"
    return "API"


def _failed_ep(client: Any, exc: Exception, prior_attempts: int) -> dict:
    lc = _last_call(client)
    kind = _error_kind(client, exc)
    e = _blank_ep("FAILED")
    e.update(dart_status=getattr(exc, "status", None), reason=kind, error_kind=kind,
             error_message=_safe_msg(f"{type(exc).__name__}: {exc}"),
             attempts=prior_attempts + lc.attempts, from_cache=lc.from_cache)
    return e


def _skipped_ep(kind: str, reason: str, prior_attempts: int) -> dict:
    """hyslrSttus 실패로 타법인출자를 부르지 못한 행: FAILED(같은 error_kind), reason=hyslr_failed."""
    e = _blank_ep("FAILED")
    e.update(reason=reason, error_kind=kind, attempts=prior_attempts)
    return e


def _write_interrupt(parts: Path, corp_code: str, kind: str, exc: Exception) -> None:
    _atomic_write_text(parts / INTERRUPT_FILE, json.dumps(
        {"corp_code": corp_code, "error_kind": kind, "error_message": _safe_msg(f"{type(exc).__name__}: {exc}")},
        ensure_ascii=False))


def collect_ownership(client: Any, corp_codes: list[str], bsns_year: int, out_dir: Path, *,
                      reprt_code: str = "11011", restart: bool = False,
                      share_class_map: ShareClassMap | None = None,
                      holder_role_map: HolderRoleMap | None = None,
                      book_value_multiplier: int = 1) -> dict:
    """대상 회사를 정렬 순서로 수집한다. 회사마다 `{stem}.parts/{corp}.jsonl` + `.meta.json` 을 원자적으로 남기고,
    재실행 시 meta 가 data/013 인 회사는 건너뛴다(error 는 재시도). 한도(DartRateLimitError)에서 중단하면
    interrupted=True 로 리포트하고, 전부 처리됐을 때만 최종 `{stem}.jsonl` 을 쓴다. 리포트 dict 반환.
    """
    out_dir = Path(out_dir)
    stem = _stem(bsns_year, reprt_code)
    parts = out_dir / f"{stem}.parts"
    if restart and parts.exists():
        for f in parts.glob("*"):
            f.unlink()
    parts.mkdir(parents=True, exist_ok=True)
    sc_map = share_class_map or ShareClassMap.load()
    hr_map = holder_role_map or HolderRoleMap.load()
    targets = sorted(set(corp_codes))
    interrupted = False
    fatal: Exception | None = None

    (parts / INTERRUPT_FILE).unlink(missing_ok=True)
    try:
        for cc in targets:
            meta_path = parts / f"{cc}.meta.json"
            prior_attempts: dict[str, int] = {}
            if meta_path.exists():
                try:
                    prior = json.loads(meta_path.read_text(encoding="utf-8"))
                    if prior.get("status") in ("data", "013"):
                        continue
                    prior_attempts = {ep: int(v.get("attempts", 0)) for ep, v in (prior.get("endpoints") or {}).items()}
                except (ValueError, AttributeError, TypeError):
                    pass   # 깨진 meta 는 재수집
            eps: dict[str, dict] = {}
            sh: list[dict] = []
            inv: list[dict] = []
            try:
                # 최대주주현황을 먼저 받고, 013(없음)이면 타법인출자 호출을 생략한다(T-16 표본 194쌍에서
                # 두 API의 013 여부가 100% 일치 -> 호출 약 절반 절감, 상장폐지·미제출 회사에서 특히 큼).
                try:
                    sh, sh_status = _call(client, EP_MAJOR, cc, bsns_year, reprt_code)
                except DartError as e:
                    eps[EP_MAJOR] = _failed_ep(client, e, prior_attempts.get(EP_MAJOR, 0))
                    eps[EP_INVESTMENT] = _skipped_ep(eps[EP_MAJOR]["error_kind"], "hyslr_failed",
                                                     prior_attempts.get(EP_INVESTMENT, 0))
                    raise
                eps[EP_MAJOR] = _ok_ep(client, sh, sh_status, prior_attempts.get(EP_MAJOR, 0))
                if sh:
                    try:
                        inv, inv_status = _call(client, EP_INVESTMENT, cc, bsns_year, reprt_code)
                    except DartError as e:
                        eps[EP_INVESTMENT] = _failed_ep(client, e, prior_attempts.get(EP_INVESTMENT, 0))
                        raise
                    eps[EP_INVESTMENT] = _ok_ep(client, inv, inv_status, prior_attempts.get(EP_INVESTMENT, 0))
                else:
                    eps[EP_INVESTMENT] = {**_blank_ep("SKIPPED"), "reason": "hyslr_013",
                                          "attempts": prior_attempts.get(EP_INVESTMENT, 0)}
            except DartRateLimitError as e:
                logger.warning("rate limit at %s: %s", cc, e)
                interrupted = True
                kind = (eps.get(EP_MAJOR) or {}).get("error_kind") or _error_kind(client, e)
                if EP_INVESTMENT in eps and eps[EP_INVESTMENT].get("status") == "FAILED":
                    kind = eps[EP_INVESTMENT]["error_kind"]
                _write_interrupt(parts, cc, kind, e)
                break
            except DartAuthError as e:
                fatal = e
                _write_interrupt(parts, cc, "AUTH", e)
                break
            except DartError as e:
                _atomic_write_text(meta_path, json.dumps(
                    {"corp_code": cc, "status": "error", "error": _safe_msg(f"{type(e).__name__}: {e}"),
                     "endpoints": eps}, ensure_ascii=False))
                continue
            tally_inv, tally_sh = OwnershipTally(), OwnershipTally()
            inv_rels = list(to_raw_relations(inv, "investment", cc, bsns_year, reprt_code=reprt_code,
                                             share_class_map=sc_map, holder_role_map=hr_map, tally=tally_inv,
                                             book_value_multiplier=book_value_multiplier))
            sh_rels = list(to_raw_relations(sh, "major_shareholder", cc, bsns_year, reprt_code=reprt_code,
                                            share_class_map=sc_map, holder_role_map=hr_map, tally=tally_sh))
            for ep, rels_ep, t_ep in ((EP_INVESTMENT, inv_rels, tally_inv), (EP_MAJOR, sh_rels, tally_sh)):
                eps[ep]["relation_rows"] = len(rels_ep)
                eps[ep]["skipped_rows"] = dict(t_ep.skipped)
            tally = OwnershipTally()
            tally.merge(tally_inv)
            tally.merge(tally_sh)
            rels = [*inv_rels, *sh_rels]
            _atomic_write_text(parts / f"{cc}.jsonl", "".join(r.model_dump_json() + "\n" for r in rels))
            status = "data" if (inv or sh) else "013"
            # shard 를 먼저, meta 를 나중에 쓴다(meta 가 있으면 shard 는 완결).
            _atomic_write_text(meta_path, json.dumps(
                {"corp_code": cc, "status": status, "inv_rows": len(inv), "sh_rows": len(sh),
                 "relations": len(rels), "inv_actual": has_actual_investee_row(inv), "tally": tally.to_dict(), "reports": report_facts(rels),
                 "endpoints": eps},
                ensure_ascii=False))
    finally:
        report = build_report(parts, targets, bsns_year, reprt_code, sc_map, hr_map, interrupted)
        if fatal is not None:
            report["fatal_error"] = f"{type(fatal).__name__}: {fatal}"[:300]
        if not interrupted and fatal is None and report["pending"] == 0:
            lines = []
            for cc in targets:
                shard = parts / f"{cc}.jsonl"
                if shard.exists():
                    lines.append(shard.read_text(encoding="utf-8"))
            _atomic_write_text(out_dir / f"{stem}.jsonl", "".join(lines))
            report["output"] = str(out_dir / f"{stem}.jsonl")
        _atomic_write_text(out_dir / f"{stem}.report.json", json.dumps(report, ensure_ascii=False, indent=2))
        _atomic_write_text(out_dir / f"{stem}.report.md", render_report_md(report))
    if fatal is not None:
        raise fatal
    return report


def build_report(parts: Path, targets: list[str], bsns_year: int, reprt_code: str, sc_map: ShareClassMap,
                 hr_map: HolderRoleMap, interrupted: bool) -> dict:
    """실행 리포트(SC-02 근거): 대상·데이터 반환·013·오류 회사 수 + 빈도표·매핑 미적용 값."""
    counts = {"data": 0, "013": 0, "error": 0}
    errors: list[dict] = []
    tally = OwnershipTally()
    relations = inv_corps = sh_corps = inv_actual_corps = 0
    zero_largest: list[dict] = []
    largest_dist: dict[str, int] = {}
    out_window: list[dict] = []
    n_reports = 0
    for cc in targets:
        p = parts / f"{cc}.meta.json"
        if not p.exists():
            continue
        try:
            m = json.loads(p.read_text(encoding="utf-8"))
        except ValueError:
            continue
        st = m.get("status")
        if st in counts:
            counts[st] += 1
        if st == "error":
            errors.append({"corp_code": cc, "error": m.get("error")})
            continue
        relations += m.get("relations", 0)
        inv_corps += 1 if m.get("inv_rows") else 0
        inv_actual_corps += 1 if m.get("inv_actual") else 0
        sh_corps += 1 if m.get("sh_rows") else 0
        tally.merge(OwnershipTally(m.get("tally")))
        for rp in m.get("reports", []):
            n_reports += 1
            if rp["api"] == EP_MAJOR:
                n = str(rp["largest_count"])
                largest_dist[n] = largest_dist.get(n, 0) + 1
                if rp["largest_count"] == 0:
                    zero_largest.append({"corp_code": cc, "rcept_no": rp["rcept_no"]})
            if rp["out_of_window"]:
                out_window.append({"corp_code": cc, **{k: rp[k] for k in ("api", "rcept_no", "basis_date", "disclosed_at")}})
    done = sum(counts.values())
    return {
        "bsns_year": bsns_year, "reprt_code": reprt_code,
        "targets": len(targets), "data_returned": counts["data"], "no_data_013": counts["013"],
        "errors": counts["error"], "pending": len(targets) - counts["data"] - counts["013"] - counts["error"],
        "processed": done, "interrupted": interrupted,
        "relations": relations,
        # 의미: 타법인출자현황 API 행(자리표시 "-"·"합계" 포함)이 1개 이상인 회사 수. SC-02 분모가 아니다.
        "corps_with_investment_rows": inv_corps,
        # D-108: 실제 피출자 이름 행(자리표시·합계 제외)이 1개 이상인 회사 수 = SC-02 분모(D-106)
        "corps_with_actual_investment_rows": inv_actual_corps,
        "corps_with_major_shareholder_rows": sh_corps,
        "error_samples": errors[:20],
        "mapping_provisional": {"share_class_map": sc_map.provisional, "holder_role_map": hr_map.provisional},
        "stock_knd": tally.stock_knd, "relate": tally.relate,
        "unmapped_stock_knd": tally.unmapped("stock_knd"), "unmapped_relate": tally.unmapped("relate"),
        "skipped_rows": tally.skipped, "anomalies": tally.anomalies,
        "u06_dup_investee": tally.dup_investee,
        "reports_total": n_reports,
        "largest_count_distribution": largest_dist,
        "reports_without_largest": zero_largest,
        "largest_inferred_reports": tally.largest_inferred,
        "column_shift_reports": tally.column_shift,
        "ratio_out_of_range_rows": tally.ratio_out_of_range_rows,
        "out_of_window_count": len(out_window),
        "out_of_window_corps": len({o["corp_code"] for o in out_window}),
        "out_of_window_reports": out_window,
    }


def _freq_table(title: str, table: dict[str, dict]) -> list[str]:
    out = [f"### {title}", "", "| 원문 | 건수 | 적용 값 | 명시 매핑 |", "|---|---:|---|---|"]
    for k, v in sorted(table.items(), key=lambda kv: (-kv[1]["count"], kv[0])):
        out.append(f"| {k or '(빈 값)'} | {v['count']} | {v['mapped']} | {'Y' if v['matched'] else '**N (미적용)**'} |")
    return out + [""]


def render_report_md(r: dict) -> str:
    L = [f"# F-03 지분 수집 실행 리포트 (FY{r['bsns_year']}, reprt {r['reprt_code']})", "",
         f"- 대상 회사 수: {r['targets']}",
         f"- 데이터 반환 회사 수: {r['data_returned']}",
         f"- 013(데이터 없음) 회사 수: {r['no_data_013']}",
         f"- 오류 회사 수: {r['errors']}",
         f"- 미처리(대기) 회사 수: {r['pending']}" + ("  (한도 등으로 중단됨 - 재실행하면 이어서 수집)" if r["interrupted"] else ""),
         f"- 생성 RawRelation 수: {r['relations']}",
         f"- corps_with_investment_rows: {r['corps_with_investment_rows']} "
         "(타법인출자현황 API 행이 1개 이상인 회사 수 - \"-\"·합계 행 포함, SC-02 분모 아님)",
         f"- corps_with_actual_investment_rows: {r['corps_with_actual_investment_rows']} "
         "(실제 피출자 이름 행이 1개 이상인 회사 수 - 자리표시·합계 제외, SC-02 분모 D-108)",
         f"- 매핑 임시값 여부: share_class_map={r['mapping_provisional']['share_class_map']}, "
         f"holder_role_map={r['mapping_provisional']['holder_role_map']}", ""]
    L += _freq_table("stock_knd 빈도표 (최대주주현황)", r["stock_knd"])
    L += _freq_table("relate 빈도표 (최대주주현황)", r["relate"])
    L += ["### 매핑 미적용 값", "",
          f"- stock_knd: {r['unmapped_stock_knd']}", f"- relate: {r['unmapped_relate']}", "",
          "### 건너뛴 행·이상치", "", f"- skipped: {r['skipped_rows']}", f"- anomalies: {r['anomalies']}", "",
          "### U-06 같은 보고서 내 같은 피출자 다중 행", "",
          f"- 해당 보고서 수: {r['u06_dup_investee']['reports']}, 추가 행 수: {r['u06_dup_investee']['extra_rows']}",
          f"- 예시: {r['u06_dup_investee']['examples'][:10]}", ""]
    rows_oor = r.get("ratio_out_of_range_rows", [])
    L += ["### 범위 밖 지분율 원문 행 (R-1: share_ratio 는 null 로 저장)", "",
          f"- {len(rows_oor)}건",
          *[f"  - {x['corp_code']} rcept_no={x['rcept_no']} {x['api']} 이름={x['name_raw']} 원문값={x['raw_value']}"
            for x in rows_oor[:100]], ""]
    L += ["### 최대주주 0명 보고서 (부록 B 보강 대상)", "",
          f"- 보고서당 LARGEST 인원 분포(인원: 보고서 수): {r.get('largest_count_distribution', {})}",
          f"- 0명 보고서 {len(r.get('reports_without_largest', []))}건: {r.get('reports_without_largest', [])[:50]}",
          f"- fallback(첫 행 주주=최대 지분, D-80) 적용 보고서 {len(r.get('largest_inferred_reports', []))}건: "
          f"{r.get('largest_inferred_reports', [])[:50]}", "",
          f"- column_shift(주주명 자리에 주식 종류 단어) 행을 건너뛴 보고서 {len(r.get('column_shift_reports', []))}건"
          f"(건너뛴 행 합계 {sum(x['skipped_rows'] for x in r.get('column_shift_reports', []))}):",
          *[f"  - {x['corp_code']} rcept_no={x['rcept_no']} 건너뛴 행={x['skipped_rows']}"
            for x in r.get("column_shift_reports", [])[:50]], "",
          "### 정기 제출 기간 밖 접수 보고서 (U-04 근거)", "",
          f"- 기준: 접수일이 기준일 다음 날 ~ +{REGULAR_WINDOW_DAYS}일 밖. 전체 보고서 {r.get('reports_total', 0)}건 중 "
          f"{r.get('out_of_window_count', 0)}건({r.get('out_of_window_corps', 0)}사)",
          *[f"  - {o['corp_code']} {o['api']} rcept_no={o['rcept_no']} 기준일={o['basis_date']} 접수일={o['disclosed_at']}"
            for o in r.get("out_of_window_reports", [])[:50]], ""]
    if r["error_samples"]:
        L += ["### 오류 회사 (최대 20)", ""] + [f"- {e['corp_code']}: {e['error']}" for e in r["error_samples"]] + [""]
    return "\n".join(L)


# --------------------------------------------------------------------------- CLI
def _listed_corp_codes(master_path: Path, markets: set[str] | None = None) -> list[str]:
    """F-02 산출물(entities/dart_master.jsonl)에서 종목코드 보유 corp_code 추출."""
    out = []
    with open(master_path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                d = json.loads(line)
                if d.get("stock_code") and (markets is None or d.get("market") in markets):
                    out.append(d["entity_id"])
    return out


def _load_universe(master_path: Path) -> list[dict]:
    """U = dart_master.jsonl 의 종목코드 보유 행(dict)."""
    out = []
    with open(master_path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                d = json.loads(line)
                if d.get("stock_code"):
                    out.append(d)
    return out


def _file_md5(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def target_set_id(master_md5: str, markets: set[str] | None, corps: list[str] | None) -> str:
    """"stock_code_all@md5[:8]"(T=종목코드 보유 전체) / "markets_YKN@md5[:8]"(KOSPI,KOSDAQ,KONEX) / 그 밖은 이름을 직접 적는다."""
    tag = master_md5[:8]
    if corps:
        return f"corps_subset@{tag}"
    if not markets:
        return f"stock_code_all@{tag}"
    if markets == {"KOSPI", "KOSDAQ", "KONEX"}:
        return f"markets_YKN@{tag}"
    return f"markets_{'+'.join(sorted(markets))}@{tag}"


def _read_usage_file(path: Path) -> dict | None:
    """dart_usage.json 내용 그대로(없으면 None). 읽기만 한다."""
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return d if isinstance(d, dict) else None


def plan_collection(cache_dir: Path, corp_codes: list[str], bsns_year: int, reprt_code: str = "11011", *,
                    parts_dir: Path | None = None, usage_path: Path | None = None, daily_cap: int = 18000) -> dict:
    """--dry-run: 네트워크 0·파일 쓰기 0. U 밖 T 크기, 캐시 적중 예정 수, 예상 네트워크 호출 상한, 오늘 사용량.

    이미 처리된 회사(parts meta 가 data/013)는 제외한다. 최대주주현황이 캐시에 있고 비어 있으면 타법인출자는 생략 예정,
    캐시에 없으면 두 호출 모두 네트워크 상한에 넣는다(보수적 상한).
    """
    targets = sorted(set(corp_codes))
    done = hit = net_upper = skip = pending = 0
    for cc in targets:
        if parts_dir is not None:
            m = _read_meta_status(Path(parts_dir) / f"{cc}.meta.json")
            if m in ("data", "013"):
                done += 1
                continue
        pending += 1
        params = {"corp_code": cc, "bsns_year": bsns_year, "reprt_code": reprt_code}
        p = cache_json_path(cache_dir, EP_MAJOR, params)
        if not p.exists():
            net_upper += 2
            continue
        hit += 1
        try:
            empty = not (json.loads(p.read_text(encoding="utf-8")).get("list"))
        except (OSError, ValueError):
            empty = False
        if empty:
            skip += 1
            continue
        if cache_json_path(cache_dir, EP_INVESTMENT, params).exists():
            hit += 1
        else:
            net_upper += 1
    usage = _read_usage_file(usage_path) if usage_path else None
    today = date.today().isoformat()
    used = int(usage["count"]) if usage and usage.get("date") == today and isinstance(usage.get("count"), int) else 0
    return {"targets": len(targets), "already_done": done, "pending": pending, "cache_hits_expected": hit,
            "investment_skips_expected": skip, "network_calls_upper_bound": net_upper,
            "usage_today": used, "daily_cap": daily_cap, "cap_remaining": max(daily_cap - used, 0),
            "fits_today": net_upper <= max(daily_cap - used, 0)}


def _read_meta_status(path: Path) -> str | None:
    try:
        return json.loads(path.read_text(encoding="utf-8")).get("status")
    except (OSError, ValueError, AttributeError):
        return None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="F-03 지분 데이터 수집 (otrCprInvstmntSttus, hyslrSttus)")
    ap.add_argument("--year", type=int, required=True)
    ap.add_argument("--corp", action="append", help="단일 회사 corp_code(반복 가능). 없으면 상장사 전체")
    ap.add_argument("--markets", help="쉼표 구분 시장 필터(예: KOSPI,KOSDAQ,KONEX = corp_cls Y/K/N). 기본 전체(E=UNKNOWN 포함)")
    ap.add_argument("--reprt-code", default="11011")
    ap.add_argument("--master", type=Path, help="상장사 목록 JSONL(기본 {data_dir}/normalized/entities/dart_master.jsonl)")
    ap.add_argument("--out-dir", type=Path, help="기본 {data_dir}/normalized/raw_relations")
    ap.add_argument("--manifest-dir", type=Path, help="기본 {data_dir}/normalized/manifests")
    ap.add_argument("--restart", action="store_true", help="진행 상태를 버리고 처음부터")
    ap.add_argument("--book-value-multiplier", type=int, default=1)
    ap.add_argument("--daily-cap", type=int, default=18000,
                    help="하루 DART 호출 상한(DartClient daily_limit). 그날 dart_usage.json 누계 기준. 기본 18000")
    ap.add_argument("--dry-run", action="store_true",
                    help="네트워크·쓰기 0. 대상 크기, 캐시 적중 예정, 예상 네트워크 호출 상한, 오늘 사용량만 출력")
    ap.add_argument("--from-cache", action="store_true",
                    help="DART 호출 없이 원응답 캐시로 산출물 재생성(--restart 포함). 캐시에 없으면 오류로 기록")
    args = ap.parse_args(argv)

    from kgraph.common.config import get_settings
    from kgraph.ingest.dart import manifest as mf

    settings = get_settings()
    data_dir = Path(settings.data_dir)
    markets = set(args.markets.split(",")) if args.markets else None
    master = args.master or data_dir / "normalized" / "entities" / "dart_master.jsonl"
    universe = _load_universe(master)
    corps = args.corp or _listed_corp_codes(master, markets)
    out_dir = args.out_dir or data_dir / "normalized" / "raw_relations"
    manifest_dir = args.manifest_dir or data_dir / "normalized" / "manifests"
    usage_path = data_dir / "cache" / "dart_usage.json"
    stem = _stem(args.year, args.reprt_code)

    if args.dry_run:
        plan = plan_collection(data_dir / "raw" / "dart", corps, args.year, args.reprt_code,
                               parts_dir=None if args.restart else out_dir / f"{stem}.parts",
                               usage_path=usage_path, daily_cap=args.daily_cap)
        plan.update(universe=len(universe), target_set_id=target_set_id(_file_md5(master), markets, args.corp))
        print(json.dumps(plan, ensure_ascii=False, indent=2))
        return 0

    usage_before = _read_usage_file(usage_path)
    started = datetime.now(_KST).isoformat()
    if args.from_cache:
        report = collect_ownership(CacheOnlyClient(data_dir / "raw" / "dart"), corps, args.year, out_dir,
                                   reprt_code=args.reprt_code, restart=True,
                                   book_value_multiplier=args.book_value_multiplier)
    else:
        from kgraph.ingest.dart.client import DartClient
        with DartClient(settings, data_dir / "raw" / "dart", daily_limit=args.daily_cap) as client:
            report = collect_ownership(client, corps, args.year, out_dir, reprt_code=args.reprt_code,
                                       restart=args.restart, book_value_multiplier=args.book_value_multiplier)
    finished = datetime.now(_KST).isoformat()
    rows = mf.build_manifest(out_dir / f"{stem}.parts", universe, set(corps), args.year, args.reprt_code,
                             target_set_id=target_set_id(_file_md5(master), markets, args.corp))
    mpath, spath = mf.write_manifest(rows, manifest_dir, args.year, {
        "target_set_id": target_set_id(_file_md5(master), markets, args.corp),
        "master_path": str(master), "universe_size": len(universe), "target_size": len(set(corps)),
        "started_at": started, "finished_at": finished,
        "dart_usage_before": usage_before, "dart_usage_after": _read_usage_file(usage_path),
        "from_cache_mode": bool(args.from_cache), "daily_cap": args.daily_cap,
        "interrupted": bool(report["interrupted"]), "pending": report["pending"],
        "partial": bool(args.corp),
    }, args.reprt_code)
    print(f"targets={report['targets']} data={report['data_returned']} 013={report['no_data_013']} "
          f"errors={report['errors']} pending={report['pending']} interrupted={report['interrupted']}")
    print(f"manifest={mpath} summary={spath}")
    return 2 if report["interrupted"] else 0


if __name__ == "__main__":
    sys.exit(main())
