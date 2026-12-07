"""F-05 공시 목록 조회(`list.json`)와 사업보고서 접수번호 선택 (T-70).

- `list_filings`: DART 공시검색 `list.json`을 `page_count=100`으로 `total_page`까지 모두 읽는다.
  상태 `013`(조회 결과 없음)은 DartClient가 `{"status": "013", "list": []}`로 바꿔 주므로 빈 목록이 된다.
  응답 원문은 DartClient 캐시(`{cache_dir}/list/{sha1(params)}.json`)에 한 벌만 남는다.
- `pick_annual_report`: 사업보고서 선택 규칙(아래 docstring). `FilingMeta.corp_code`는 이후 DART_DOC 근거의
  `filer_id`(CR-05)가 된다.
"""
from __future__ import annotations

import re
from datetime import date, datetime
from typing import Iterable, Protocol

from pydantic import BaseModel

LIST_ENDPOINT = "list"
PAGE_COUNT = 100          # DART list.json page_count 최대값
MAX_PAGES = 1000          # 무한 반복 방지(100건 × 1000쪽 = 10만 건)

# "[기재정정]사업보고서 (2023.12)", "사업보고서 (2023.12)", "[첨부정정] 사업보고서(2023.03)" 등
_ANNUAL_RE = re.compile(r"^\s*(?:\[[^\]]*\]\s*)*사업보고서\s*\(\s*(\d{4})\s*\.\s*(\d{1,2})\s*\)")
_PREFIX_RE = re.compile(r"^\s*((?:\[[^\]]*\]\s*)*)")


class _JsonClient(Protocol):
    def get_json(self, endpoint: str, params: dict, use_cache: bool = True) -> dict: ...


class FilingMeta(BaseModel):
    """F-05 공시 메타. `pblntf_ty`는 list.json 응답 항목에 없으므로 조회 때 준 값(없으면 None)을 넣는다."""

    rcept_no: str
    corp_code: str
    corp_name: str
    report_nm: str
    rcept_dt: date
    pblntf_ty: str | None = None


def _yyyymmdd(d: date) -> str:
    return d.strftime("%Y%m%d")


def _parse_dt(value: object) -> date:
    return datetime.strptime(str(value).strip(), "%Y%m%d").date()


def list_filings(
    client: _JsonClient,
    corp_code: str | None,
    bgn_de: date,
    end_de: date,
    pblntf_ty: str | None = None,
) -> list[FilingMeta]:
    """`list.json`을 모든 쪽 읽어 `FilingMeta` 목록을 돌려준다(응답 순서 유지, 같은 rcept_no 중복은 첫 번째만).

    - 요청 params: `corp_code`(있을 때), `bgn_de`·`end_de`(YYYYMMDD), `pblntf_ty`(있을 때), `page_no`, `page_count=100`.
    - `total_page`(없으면 1)까지 `page_no`를 1씩 올린다. 쪽마다 호출 1회(캐시 적중이면 0회).
    - 상태 `013` → 빈 목록. 그 밖의 오류 상태는 DartClient 예외가 그대로 올라간다.
    - 항목에 `report_nm`이 공백을 포함해 오면 앞뒤 공백만 제거한다(본문 공백은 원문 유지).
    """
    if bgn_de > end_de:
        raise ValueError("bgn_de must be <= end_de")
    base: dict[str, str] = {"bgn_de": _yyyymmdd(bgn_de), "end_de": _yyyymmdd(end_de), "page_count": str(PAGE_COUNT)}
    if corp_code:
        base["corp_code"] = corp_code
    if pblntf_ty:
        base["pblntf_ty"] = pblntf_ty

    out: list[FilingMeta] = []
    seen: set[str] = set()
    page_no = 1
    while page_no <= MAX_PAGES:
        data = client.get_json(LIST_ENDPOINT, {**base, "page_no": str(page_no)})
        if str(data.get("status", "")) == "013":
            break
        for item in data.get("list") or []:
            rcept_no = str(item.get("rcept_no", "")).strip()
            if not rcept_no or rcept_no in seen:
                continue
            seen.add(rcept_no)
            out.append(
                FilingMeta(
                    rcept_no=rcept_no,
                    corp_code=str(item.get("corp_code", "")).strip(),
                    corp_name=str(item.get("corp_name", "")).strip(),
                    report_nm=str(item.get("report_nm", "")).strip(),
                    rcept_dt=_parse_dt(item.get("rcept_dt", "")),
                    pblntf_ty=pblntf_ty,
                )
            )
        try:
            total_page = int(data.get("total_page") or 1)
        except (TypeError, ValueError):
            total_page = 1
        if page_no >= total_page:
            break
        page_no += 1
    return out


def annual_report_period(report_nm: str) -> tuple[int, int] | None:
    """`report_nm`이 사업보고서면 (결산 연도, 결산 월)을, 아니면 None을 돌려준다."""
    m = _ANNUAL_RE.match(report_nm or "")
    if not m:
        return None
    return int(m.group(1)), int(m.group(2))


def report_prefixes(report_nm: str) -> list[str]:
    """`[기재정정]`·`[첨부정정]` 등 앞 꼬리표 목록(괄호 제외). 없으면 빈 목록."""
    m = _PREFIX_RE.match(report_nm or "")
    return re.findall(r"\[([^\]]*)\]", m.group(1)) if m else []


def pick_annual_report(filings: Iterable[FilingMeta], fiscal_year: int) -> FilingMeta | None:
    """사업연도 `fiscal_year`의 사업보고서 1건을 고른다.

    규칙(T-70, 보고서 3장과 같음):
    1. `report_nm`이 `사업보고서 (YYYY.MM)` 형식인 공시만 후보(앞에 `[기재정정]`·`[첨부정정]`·`[첨부추가]` 등
       대괄호 꼬리표가 몇 개 붙어도 된다). 반기·분기보고서와 `... 사업보고서` 아닌 이름은 제외.
    2. 사업연도 = 괄호 안 결산 연도 `YYYY`(결산월이 12월이 아니어도 그 연도). `YYYY == fiscal_year`만 남긴다.
    3. 남은 것 중 **가장 늦은 접수**(`rcept_dt`, 같으면 `rcept_no`가 큰 것)를 고른다. 정정본은 원본보다 늦게
       접수되므로 최신 정정본이 선택된다(정정본은 전체 문서를 다시 제출한 것).
    4. 후보가 없으면 None.
    """
    best: FilingMeta | None = None
    for f in filings:
        period = annual_report_period(f.report_nm)
        if period is None or period[0] != fiscal_year:
            continue
        if best is None or (f.rcept_dt, f.rcept_no) > (best.rcept_dt, best.rcept_no):
            best = f
    return best
