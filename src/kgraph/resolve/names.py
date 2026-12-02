"""F-08 매칭용 이름 처리. `ids.normalize_corp_name`은 바꾸지 않고(D-47) 그 결과 위에 규칙을 더한다.

단계
1. `clean_name(raw)`  : 표시·ID용 정리. 공백·개행 정리, 각주 꼬리표((주1)·(*2)·(1)·(**))·상태 (비상장)·주식 종류
                         (보통주)·(우선주)·(우1,2) 등 괄호 주석 제거, 구상호 "(구, X)"·"(舊 X)"·"(現 X)" 추출, 국가 표기 수집.
                         법인 형태 표기 (주)·(유) 등은 남긴다. `(우1)`·`(우1,2)`는 각주가 아니라 상장 우선주 표기다
                         (T-18 원문 "솔루스첨단소재(우1,2)(주6)(주7)" = 1우·2우B, D-75) -> share_class_hint=PREFERRED.
                         떼어 낸 각주 표기만 `footnotes`에 원문 순서대로 남긴다(PER 동명이인 분리키, D-78).
   `main`은 UNR:/PER: ID 이름 인자다(D-77, neo4j_mapping 2.6). 규칙을 바꾸면 ID가 바뀌므로 architect 사전 통지.
2. `match_key(name)`  : 엄격 키(EXACT). normalize_corp_name + 법인 형태 표기 제거 + 기호 제거.
3. `variant_key(name)`: 변형 키(ALIAS). match_key + 영문 약어 한글 읽기(LG→엘지, SK→에스케이) + "제N호/제삼차" 숫자 통일.
4. `foreign_like(...)`: 해외 법인명 판정(영문 전용·해외 법인 접미사·국가 표기·유한공사).
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field

from kgraph.common.ids import normalize_corp_name

# --------------------------------------------------------------------------- 상수
# 괄호 안 단일 글자 법인 형태 표기: (주)식회사 (유)한회사 (재)단법인 (사)단법인 (학)교법인 (합)자/명 (자)합자 (복)지 (의)료
FORM_MARK_CHARS = frozenset("주유재사학합자복의")
# 이름 앞·뒤의 법인 형태 단어(공백 제거 후 비교). 긴 것부터.
FORM_WORDS = (
    "농업회사법인", "영농조합법인", "사회복지법인", "유한책임회사", "학교법인", "재단법인", "사단법인", "의료법인",
    "주식회사", "유한회사", "합자회사", "합명회사",
)
# 법인 형태 그룹(동명 후보 구분용). corpCode 이름은 주식회사를 떼고 유한회사 등은 남긴다(T-20 실측).
_FORM_GROUP = {
    "주": "STOCK", "주식회사": "STOCK",
    "유": "LLC", "유한회사": "LLC", "유한책임회사": "LLC",
    "재": "FOUNDATION", "재단법인": "FOUNDATION",
    "사": "ASSOCIATION", "사단법인": "ASSOCIATION",
    "학": "SCHOOL", "학교법인": "SCHOOL",
    "합": "PARTNERSHIP", "자": "PARTNERSHIP", "합자회사": "PARTNERSHIP", "합명회사": "PARTNERSHIP",
    "복": "WELFARE", "사회복지법인": "WELFARE",
    "의": "MEDICAL", "의료법인": "MEDICAL",
    "농업회사법인": "AGRI", "영농조합법인": "AGRI",
}

# 괄호 주석 분류 (내부 문자열, 공백 제거 후 fullmatch)
#   형태 표기 (주)(유)…     -> 이름에 남김
#   구상호 (구, X)(舊X)(現X) -> old_names
#   각주 (주1)(*2)(**)(1)    -> 버림 + footnotes
#   상태 (비상장)(상장)(신주) -> 버림
#   주식 종류 (보통주)(우선주)(우A)(우1,2)(1종종류주)(RCPS) -> 버림 + share_class_hint ((우1,2) = 상장 우선주 표기, D-75)
#   그 밖(국가·도시·약칭·설명) -> main(정체성)에는 남기고 core(매칭 보조)에서만 뗀다
#     예: "Lotte Department Store (Shenyang)"와 "(Chengdu)"는 다른 법인(T-20 표본에서 확인)
_OLD_NAME_RE = re.compile(r"^(?:(?:구|現|현|전|前)\s*(?:[,.:·)\]]\s*|\s+)|舊\s*[,.:·]?\s*)(?P<name>.+)$")
_FOOTNOTE_RE = re.compile(r"(?:(?:주|註|\*+|※)\d*(?:[,~\-](?:주|\*+)?\d+)*|\d{1,3}(?:,\d{1,3})*|\*+)")
_STATUS_RE = re.compile(r"(?:비상장|상장|해외상장|코스닥상장|유가증권시장상장|신주|구주|구|舊|現|현)")
_SC_COMMON_RE = re.compile(r"(?:보통주?|보통주식|의결권있는주식)")
_SC_PREF_RE = re.compile(r"(?:우선주?|우선주식|우[A-Z]?|우\d+(?:,\d+)*|RCPS|CPS|전환상환|전환상환우선주|상환전환우선주"
                         r"|전환우선주|상환우선주)", re.IGNORECASE)
_SC_OTHER_RE = re.compile(r"(?:제?\d+종(?:종류주식?|종류주)?|종류주식?|후배주|기타주식)")
# 괄호 없이 뒤에 붙는 꼬리표: "XX*", "XX*1", "XX 주1)"
_TRAIL_NOTE_RE = re.compile(r"(?:\s*\*+\d*(?:,\d+)*|(?:\s+|(?<=\)))주\d+(?:,\d+)*\))+$")
# 밑줄 설명 꼬리: "엔플랫폼(주)_건설", "경기철도(주)_수익증권" (core에서만 뗀다)
# 출생 표기(D-87, neo4j_mapping 2.6-3): 괄호 내용(공백 제거)이 19xx/20xx 연도(·월·일) 또는 두 자리+년생/년/생
_BIRTH_RE = re.compile(r"(?:(?:19|20)\d{2}(?:[.\-/]\d{1,2}){0,2}\.?(?:년생|년|생)?|\d{2}(?:년생|년|생))")
_UNDERSCORE_DESC_RE = re.compile(r"\s*_[^_]{1,12}$")
_TRAIL_SC_RE = re.compile(r"(?:\s*[-–]\s*|\s+|(?<=\)))(보통주식|보통주|우선주식|우선주|종류주식|상환전환우선주|전환우선주)\d*$")
# 상장 우선주 종목명 꼴: "삼성전자우", "현대차2우B", "삼성물산우B" (어간이 상장사 마스터와 일치할 때만 쓴다)
PREF_TICKER_RE = re.compile(r"^(?P<stem>.+?)(?:\d?우[A-C]?|\(\d?우[A-C]?\))$")
_TRAIL_SC = {"보통주식": "COMMON", "보통주": "COMMON", "우선주식": "PREFERRED", "우선주": "PREFERRED",
             "상환전환우선주": "PREFERRED", "전환우선주": "PREFERRED", "종류주식": "OTHER"}

_HANGUL_RE = re.compile(r"[가-힣]")
_LATIN_RE = re.compile(r"[A-Za-z]")

# 해외 표기(괄호 주석 또는 이름 끝 "~법인")
_COUNTRIES_KO = (
    "중국", "미국", "일본", "베트남", "필리핀", "인도네시아", "인니", "인도", "태국", "말레이시아", "싱가포르", "싱가폴",
    "홍콩", "대만", "사우디", "사우디아라비아", "아랍에미리트", "쿠웨이트", "카타르", "이란", "이라크", "알제리", "이집트",
    "튀르키예", "터키", "미얀마", "캄보디아", "라오스", "몽골", "카자흐스탄", "우즈베키스탄", "러시아", "폴란드", "헝가리",
    "체코", "슬로바키아", "독일", "영국", "프랑스", "네덜란드", "스페인", "이탈리아", "스웨덴", "호주", "뉴질랜드",
    "캐나다", "멕시코", "브라질", "칠레", "페루", "콜롬비아", "아르헨티나", "파푸아뉴기니", "남아공", "나이지리아",
    "케냐", "상해", "북경", "남경", "천진", "산동", "광주(중국)", "심양", "소주", "무석", "창저우", "청도", "해외상장",
)
_COUNTRIES_EN = (
    "china", "usa", "u.s.a", "america", "japan", "vietnam", "viet nam", "thailand", "india", "indonesia", "philippines",
    "malaysia", "singapore", "hong kong", "hk", "taiwan", "europe", "germany", "uk", "france", "netherlands",
    "poland", "hungary", "czech", "slovakia", "russia", "mexico", "brazil", "chile", "australia", "canada", "lux",
    "luxembourg", "bermuda", "cayman", "beijing", "shanghai", "guangzhou", "nanjing", "tianjin", "shenyang",
    "chengdu", "wuxi", "suzhou", "shenzhen", "shenzen", "chongqing", "huizhou", "quzhou", "ningbo", "changshu",
    "pinghu", "shandong", "hunan", "xi'an", "hanoi", "saudi", "uae", "dubai", "turkey",
)
_FOREIGN_SUFFIX_RE = re.compile(
    r"(?:\bco\s*[.,]*\s*,?\s*ltd\b|\bltd\b|\blimited\b|\binc\b|\bincorporated\b|\bcorp\b|\bcorporation\b|\bllc\b"
    r"|\bl\.?l\.?c\b|\bl\.?p\b|\bplc\b|\bgmbh\b|\bs\.?a\.?s?\b|\bs\.?r\.?[ol]\b|\bb\.?v\b|\bn\.?v\b|\bpte\b"
    r"|\bpty\b|\bsdn\b|\bbhd\b|\bjsc\b|\bjoint stock\b|\bpvt\b|\bkft\b|\bsp\.?\s*z\b|\bllp\b|\bk\.?k\b"
    r"|^pt\b|\bpt\b\.?\s|\bs\.?p\.?a\b|\bag\b|\bco\b\.?$)",
    re.IGNORECASE,
)
_FOREIGN_KO_RE = re.compile(r"(?:유한공사|유한책임공사|고분유한공사|유한회사\(중국\)|有限公司|股份|[가-힣]+법인\((?:" +
                            "|".join(_COUNTRIES_KO[:40]) + r")\))")
_COUNTRY_CORP_RE = re.compile(r"(?:" + "|".join(_COUNTRIES_KO) + r")(?:현지)?(?:법인|지사|지점)$")

# 영문 글자 한글 읽기 (LG→엘지, SK→에스케이 …)
_LETTER_KO = {
    "a": "에이", "b": "비", "c": "씨", "d": "디", "e": "이", "f": "에프", "g": "지", "h": "에이치", "i": "아이",
    "j": "제이", "k": "케이", "l": "엘", "m": "엠", "n": "엔", "o": "오", "p": "피", "q": "큐", "r": "알", "s": "에스",
    "t": "티", "u": "유", "v": "브이", "w": "더블유", "x": "엑스", "y": "와이", "z": "지",
}
_KO_DIGIT = {"일": 1, "이": 2, "삼": 3, "사": 4, "오": 5, "육": 6, "칠": 7, "팔": 8, "구": 9}
_NUM_ORD_RE = re.compile(r"제?([일이삼사오육칠팔구십]{1,3}|\d+)(호|차)")


# --------------------------------------------------------------------------- 정리
@dataclass
class CleanName:
    raw: str
    main: str                                   # 정체성 이름(표시·UNR ID 입력). 형태 표기·설명 괄호 유지
    core: str = ""                              # 매칭 보조: main에서 설명 괄호까지 뗀 이름(형태 표기는 유지)
    old_names: list[str] = field(default_factory=list)   # (구, X)·(舊 X)·(現 X)
    notes: list[str] = field(default_factory=list)       # 버린 괄호 주석(진단용)
    share_class_hint: str | None = None         # 이름에 붙은 주식 종류(COMMON/PREFERRED/OTHER)
    country_tag: bool = False                   # 괄호 주석에 국가·도시 표기
    footnotes: list[str] = field(default_factory=list)   # 떼어 낸 각주 표기만, 원문 순서, 공백 제거("(주1)", "*2")
    births: list[str] = field(default_factory=list)      # 괄호 출생 표기(D-87), 원문 순서, 공백 제거("72년생"). main/core 불변

    @property
    def footnote_tag(self) -> str:
        """PER 동명이인 분리키의 각주 꼬리표(D-78): 각주 표기를 공백 없이 이어 붙인 문자열. 종류·상태 표기 제외."""
        return "".join(self.footnotes)

    @property
    def birth_tag(self) -> str:
        """PER 동명이인 분리 조합의 출생 표기(D-87): 출생연도·생년월일 꼴 괄호 내용. 한자·로마자·본명·(등기) 등은 제외."""
        return "".join(self.births)


def _split_groups(text: str) -> list[tuple[str, str]]:
    """최상위 괄호 그룹 분해. [(종류, 문자열)], 종류 = "T"(일반 텍스트) | "G"(괄호 내부). 중첩·짝 안 맞는 괄호 허용."""
    out: list[tuple[str, str]] = []
    buf: list[str] = []
    depth = 0
    inner: list[str] = []
    opens, closes = "([{", ")]}"
    for ch in text:
        if ch in opens:
            if depth == 0:
                if buf:
                    out.append(("T", "".join(buf)))
                    buf = []
            else:
                inner.append(ch)
            depth += 1
        elif ch in closes and depth > 0:
            depth -= 1
            if depth == 0:
                out.append(("G", "".join(inner)))
                inner = []
            else:
                inner.append(ch)
        elif depth > 0:
            inner.append(ch)
        else:
            buf.append(ch)
    if depth > 0 and inner:            # 닫히지 않은 괄호: 내용을 그룹으로 본다
        out.append(("G", "".join(inner)))
    if buf:
        out.append(("T", "".join(buf)))
    return out


def _is_country(text: str) -> bool:
    t = text.strip().casefold()
    t2 = re.sub(r"\s+", "", t)
    return t2 in {c.replace(" ", "") for c in _COUNTRIES_KO} or t in _COUNTRIES_EN or t2 in {
        c.replace(" ", "") for c in _COUNTRIES_EN}


def _classify_group(inner: str) -> tuple[str, str | None]:
    """괄호 내부 -> (종류, 값). 종류: FORM | OLD | DROP | SC | KEEP"""
    compact = re.sub(r"\s+", "", inner)
    if len(compact) == 1 and compact in FORM_MARK_CHARS:
        return "FORM", compact
    m = _OLD_NAME_RE.match(inner)
    if m and not _STATUS_RE.fullmatch(compact):
        return "OLD", m.group("name")
    if not compact or _FOOTNOTE_RE.fullmatch(compact) or _STATUS_RE.fullmatch(compact):
        return "DROP", None
    if _SC_COMMON_RE.fullmatch(compact):
        return "SC", "COMMON"
    if _SC_PREF_RE.fullmatch(compact):
        return "SC", "PREFERRED"
    if _SC_OTHER_RE.fullmatch(compact):
        return "SC", "OTHER"
    return "KEEP", inner


def _tidy(text: str) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    # 형태 표기 앞뒤 공백 정리: "(주) 휴레이" -> "(주)휴레이"
    return re.sub(r"\s*(\([주유재사학합자복의]\))\s*", r"\1", text).strip()


def clean_name(raw: str) -> CleanName:
    """원문명 -> CleanName. 결정론적. 정리 결과가 비면 공백만 정리한 원문을 쓴다."""
    text = unicodedata.normalize("NFKC", raw or "")
    text = re.sub(r"\s+", " ", text).strip()
    main_parts: list[str] = []
    core_parts: list[str] = []
    old: list[str] = []
    notes: list[str] = []
    feet: list[str] = []
    sc: str | None = None
    country = False
    births: list[str] = []
    for kind, s in _split_groups(text):
        if kind == "T":
            main_parts.append(s)
            core_parts.append(s)
            continue
        inner = re.sub(r"\s+", " ", s).strip()
        what, val = _classify_group(inner)
        if what == "FORM":
            main_parts.append(f"({val})")
            core_parts.append(f"({val})")
        elif what == "OLD":
            cand = clean_name(val or "").main
            if cand:
                old.append(cand)
            notes.append(inner)
        elif what == "SC":
            sc = sc or val
            notes.append(inner)
        elif what == "DROP":
            notes.append(inner)
            compact = re.sub(r"\s+", "", inner)
            if compact and _FOOTNOTE_RE.fullmatch(compact):
                feet.append(f"({compact})")
        else:
            if _is_country(inner):
                country = True
            compact_k = re.sub(r"\s+", "", inner)
            if _BIRTH_RE.fullmatch(compact_k):
                births.append(compact_k)
            main_parts.append(f"({inner})")
    main = _tidy(" ".join(main_parts))
    core = _tidy(" ".join(core_parts))
    trail_feet: list[str] = []
    for _ in range(3):
        m_note = _TRAIL_NOTE_RE.search(main)
        if m_note:
            trail_feet.insert(0, re.sub(r"\s+", "", m_note.group(0)))
        main = _TRAIL_NOTE_RE.sub("", main).strip(" ,.-·")
        core = _TRAIL_NOTE_RE.sub("", core).strip(" ,.-·")
        m = _TRAIL_SC_RE.search(core)
        if m:
            sc = sc or _TRAIL_SC[m.group(1)]
            core = core[: m.start()].strip()
            main = _TRAIL_SC_RE.sub("", main).strip()
    core = _UNDERSCORE_DESC_RE.sub("", core).strip() or core
    if not core:
        core = main or text
    if not main:
        main = core
    return CleanName(raw=raw, main=main, core=core, old_names=old, notes=notes, share_class_hint=sc,
                     country_tag=country, footnotes=feet + [f for f in trail_feet if f], births=births)


# --------------------------------------------------------------------------- 키
def _strip_forms(text: str) -> tuple[str, str | None]:
    """공백 제거된 NFKC 문자열에서 법인 형태 표기 제거. (결과, 형태 그룹 또는 None)"""
    form: str | None = None

    def _mark(m: re.Match) -> str:
        nonlocal form
        form = form or _FORM_GROUP.get(m.group(1))
        return ""

    text = re.sub(r"\(([주유재사학합자복의])\)", _mark, text)
    changed = True
    while changed:
        changed = False
        for w in FORM_WORDS:
            if text.startswith(w) and len(text) > len(w):
                text = text[len(w):]
                form = form or _FORM_GROUP.get(w)
                changed = True
            if text.endswith(w) and len(text) > len(w):
                text = text[: -len(w)]
                form = form or _FORM_GROUP.get(w)
                changed = True
    return text, form


def name_form(name: str) -> str | None:
    """법인 형태 그룹(STOCK/LLC/FOUNDATION/…) 또는 None(표기 없음)."""
    text = re.sub(r"\s+", "", unicodedata.normalize("NFKC", name or ""))
    return _strip_forms(text)[1]


def match_key(name: str) -> str:
    """엄격 매칭 키. normalize_corp_name 결과에 법인 형태·기호 제거를 더한다."""
    base = normalize_corp_name(name or "")          # NFKC, 공백 제거, (주)/주식회사 제거, casefold
    base, _ = _strip_forms(base)
    return re.sub(r"[^\w]|_", "", base)


def _ko_num(s: str) -> str:
    if s.isdigit():
        return str(int(s))
    total, cur = 0, 0
    for ch in s:
        if ch == "십":
            total += (cur or 1) * 10
            cur = 0
        else:
            cur = _KO_DIGIT.get(ch, 0)
    return str(total + cur)


def _translit(text: str) -> str:
    return re.sub(r"[a-z]", lambda m: _LETTER_KO[m.group(0)], text)


def variant_key(name: str) -> str:
    """변형 키: 영문 글자 한글 읽기 + 서수(제N호/제삼차) 통일 + '&'->'앤'."""
    base = normalize_corp_name(name or "")
    base, _ = _strip_forms(base)
    base = base.replace("&", "앤").replace("+", "플러스")
    base = re.sub(r"[^\w]|_", "", base)
    if _HANGUL_RE.search(base):
        base = _NUM_ORD_RE.sub(lambda m: _ko_num(m.group(1)) + m.group(2), base)
    return _translit(base)


# --------------------------------------------------------------------------- 해외·인명 판정
def has_hangul(text: str) -> bool:
    return bool(_HANGUL_RE.search(text or ""))


def foreign_like(cn: CleanName) -> tuple[bool, bool]:
    """(foreign_like, strong). strong=True면 해소 시도 안 함(해외 접미사·국가 표기·유한공사).

    strong=False인 foreign_like는 영문 전용 이름(접미사 없음): 상장사 마스터 완전 일치만 허용(예: "KT&G", "NAVER").
    """
    main = cn.main
    no_form, form = _strip_forms(re.sub(r"\s+", "", main))
    domestic_form = form is not None
    if _FOREIGN_KO_RE.search(re.sub(r"\s+", "", main)) or _COUNTRY_CORP_RE.search(re.sub(r"\s+", "", main)):
        return True, True
    if cn.country_tag:
        return True, True
    if has_hangul(no_form):
        return False, False
    if not _LATIN_RE.search(main):
        return False, False
    if domestic_form:                       # "SK(주)", "(주)LG" — 국내 형태 표기가 있는 영문명
        return False, False
    if _FOREIGN_SUFFIX_RE.search(main):
        return True, True
    return True, False


def person_name(name: str) -> str:
    """인명 표기 통일: 한글만으로 된 이름의 음절 사이 공백 제거("이 재 용" -> "이재용"). 영문은 공백 1칸."""
    s = re.sub(r"\s+", " ", unicodedata.normalize("NFKC", name or "")).strip()
    if re.fullmatch(r"[가-힣 ]+", s):
        return s.replace(" ", "")
    return s


_LATIN_PERSON_RE = re.compile(r"^[A-Za-z][A-Za-z.'\-]*(?:\s+[A-Za-z][A-Za-z.'\-]*){1,3}$")


def person_like(main: str) -> bool:
    """인명 모양: 한글 2~4자 또는 법인 접미사 없는 영문 2~4단어(최대주주 행에서만 쓴다)."""
    s = re.sub(r"\s+", "", main)
    if re.fullmatch(r"[가-힣]{2,4}", s):
        return True
    if _LATIN_PERSON_RE.match(main.strip()) and not _FOREIGN_SUFFIX_RE.search(main):
        return True
    return False
