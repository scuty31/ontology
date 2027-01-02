"""Check Markdown claims against evidence and path IDs from tool outputs."""

import re
import unicodedata
from collections.abc import Iterator

from pydantic import BaseModel

from kgraph.common.models import Evidence, Path


class Claim(BaseModel):
    claim_id: str
    text: str
    evidence_ids: list[str]
    path_ids: list[str]


class VerificationResult(BaseModel):
    passed: bool
    unsupported_claims: list[str]
    unknown_ids: list[str]


_VALID = re.compile(r"\[(?P<id>(?:ev|path):[A-Za-z0-9_-]+)\]")
_PREFIX = r"(?<![A-Za-z])(?:ev|path|rel)[^\S\r\n]*[:：]"
_BRACKET = re.compile(r"\[[^\[\]\n]*\]")
_OTHER_PREFIX = re.compile(r"\[[^\S\r\n]*[A-Za-z]+[^\S\r\n]*[:：]")
_BARE = re.compile(_PREFIX + r"(?:[^\S\r\n]*[^\s,)\]]+)?")
_LIST = re.compile(r"^(?:[-+*]|\d+[.)])\s+")
_HEADING = re.compile(r"^#+\s*")
_RULE = re.compile(r"(?:(?:-\s*){3,}|(?:\*\s*){3,}|(?:_\s*){3,})")
_TABLE_RULE = re.compile(r"\|?\s*:?-+:?\s*(?:\|\s*:?-+:?\s*)*\|?")
_HEADING_PAIRS = dict("() [] {} <> （） ［］ ｛｝ ＜＞ 【】 〔〕 「」 『』 〈〉 《》".split())
_PERIOD_EXCEPTION = re.compile(
    r"(?<!\d)\d{4}\.\d{1,2}\.\d{1,2}\.|(?<![A-Za-z])(?:Co\.,\s*Ltd\.|Inc\.|Corp\.)|\d\.\d"
)
_END = re.compile(r"[.!?]")
_DATE = r"\d{4}(?:-\d{1,2}-\d{1,2}|\.\d{1,2}\.\d{1,2}\.?)"
_AS_OF = re.compile(rf"(?:\(\s*{_DATE}\s+기준\s*\)|{_DATE}\s+기준)")
_AS_OF_IN_TOPIC = re.compile(rf" *(?:{_AS_OF.pattern}) *")
_HEADING_NUMBER = re.compile(r"^\s*\d+\s*[.)]\s*")
_HEADING_YEAR = re.compile(r"(?<!\d)(?:19|20)\d{2}년")
_HEADING_DATE = re.compile(rf"{_DATE}|\d{{4}}년\s*\d{{1,2}}월\s*\d{{1,2}}일")
_NUMBER = re.compile(r"\d")
_INTRO = re.compile(r"(?:다음은|아래는)\s+(.*?)(?:결과|목록|표|요약)입니다[.]?")
_INTRO_WORDS = frozenset(
    "조회 검색 분석 관계 기업 경로 재무 공시 데이터 근거 결과 목록 표 요약 내역 정보 현황".split()
)
_COUNT = re.compile(r"\d+(?:건|곳)")
FIXED_SENTENCES = frozenset({
    "이 답변은 투자 권유가 아닙니다.",
    "이 답변은 투자 조언이 아닙니다.",
    "이 답변은 투자 자문이 아닙니다.",
    "이 답변은 참고용입니다.",
    "이 답변은 참고 자료입니다.",
    "투자의견과 목표주가는 제공하지 않습니다.",
    "어느 회사를 말씀하시나요?",
})
_UNCONFIRMED = re.compile(r"(?:(?P<topic>.+[은는이가]) )?공시 데이터에서 확인되지 (?:않음|않습니다)[.]?")
_NAME_CORE = r"[가-힣A-Za-z&·-]+"
_NAME = rf"(?:(?:\(주\)|㈜){_NAME_CORE}|{_NAME_CORE}(?:\(주\)|㈜)?)"
_TOPIC_WORD = (
    r"(?:해당|지분|주주|최대주주|관계|공급|거래|계약|채무보증|신용보강|담보|매출|매출처|"
    r"매입처|공급처|재무|내역|정보|자료|현황|여부|경로|근거)"
)
_TOPIC_WORDS = rf"{_TOPIC_WORD}(?: {_TOPIC_WORD})*"
_TOPIC = re.compile(rf"(?:{_NAME}|(?:(?:{_NAME}[와과] )?{_NAME}의 (?:{_NAME}에 대한 )?)?"
                    rf"{_TOPIC_WORDS})[은는이가]")


def _citations(text: str) -> Iterator[tuple[re.Match[str], str, bool]]:
    """Yield each citation token, its reported ID, and whether its syntax is valid."""
    tokens = []
    end = 0
    for bracket in _BRACKET.finditer(text):
        valid = _VALID.fullmatch(bracket.group())
        broken = _OTHER_PREFIX.match(bracket.group()) or _BARE.search(bracket.group())
        if not (valid or broken):
            continue
        tokens.extend((bare, bare.group(), False) for bare in _BARE.finditer(text, end, bracket.start()))
        tokens.append((bracket, valid["id"] if valid else bracket.group(), bool(valid)))
        end = bracket.end()
    tokens.extend((bare, bare.group(), False) for bare in _BARE.finditer(text, end))
    yield from tokens


def _sentences(line: str) -> Iterator[str]:
    citations = [match for match, _, _ in _citations(line)]
    protected = {position for match in (*citations, *_PERIOD_EXCEPTION.finditer(line))
                 for position in range(match.start(), match.end())}
    if heading := _HEADING.match(line):
        if number := _HEADING_NUMBER.match(line[heading.end():]):
            protected.update(range(heading.end(), heading.end() + number.end()))
    citation_starts = {match.start(): match.end() for match in citations}
    # An opening delimiter belongs to an adjacent malformed citation as well.
    citation_starts.update({match.start() - 1: match.end() + (line[match.end():match.end() + 1] == ")")
                            for match in citations if match.start() and line[match.start() - 1] in "[("})
    start = 0
    for punctuation in _END.finditer(line):
        pos = punctuation.start()
        if pos < start or pos in protected:
            continue
        end = punctuation.end()
        if end < len(line) and not line[end].isspace() and end not in citation_starts:
            continue
        while (next_start := re.match(r"\s*", line[end:]).end() + end) in citation_starts:
            end = citation_starts[next_start]
        sentence = line[start:end].strip()
        if sentence:
            yield sentence
        start = end
    if tail := line[start:].strip():
        yield tail


def _heading_is_label(text: str) -> bool:
    heading = _HEADING.sub("", text, count=1)
    # Combine outer and inner endings until new text follows the trailing groups.
    before = {close: [] for close in _HEADING_PAIRS.values()}
    factual = False
    for char in heading:
        if char in _HEADING_PAIRS:
            before[_HEADING_PAIRS[char]].append(factual)
        elif before.get(char):
            outer = before[char].pop()
            factual = outer or factual
        elif not char.isspace() and unicodedata.category(char)[0] not in {"P", "S"}:
            factual = char in "다요음함"
    if factual:
        return False
    heading = _HEADING_NUMBER.sub("", heading, count=1)
    heading = _HEADING_YEAR.sub("", _HEADING_DATE.sub("", heading))
    return _NUMBER.search(heading) is None


def _excluded(text: str) -> bool:
    if text in FIXED_SENTENCES:
        return True
    if not _NUMBER.search(text) and "가설" in text and "공시 근거 없음" in text:
        return True
    if _HEADING.match(text) and _heading_is_label(text):
        return True
    without_date = " ".join(_AS_OF.sub(" ", text).split())
    if intro := _INTRO.fullmatch(without_date):
        return all(word in _INTRO_WORDS or _COUNT.fullmatch(word) for word in intro[1].split())
    if unconfirmed := _UNCONFIRMED.fullmatch(_AS_OF_IN_TOPIC.sub(" ", text).strip()):
        topic = unconfirmed["topic"] or ""
        return not topic or bool(_TOPIC.fullmatch(topic))
    return False


def _table_separator(line: str) -> bool:
    return "|" in line and bool(_TABLE_RULE.fullmatch(line))


class EvidenceVerifier:
    def split_claims(self, answer_markdown: str) -> list[Claim]:
        lines = answer_markdown.splitlines()
        claims = []
        table_start = None
        for index, raw in enumerate(lines):
            line = raw.strip()
            if "|" not in line:
                table_start = None
            elif (index == 0 or "|" not in lines[index - 1]) and index + 1 < len(lines):
                if _table_separator(lines[index + 1].strip()):
                    table_start = index
            if not line or _RULE.fullmatch(line):
                continue
            in_table = table_start is not None
            header = table_start is not None and index <= table_start + 1
            units = (raw,) if in_table else _sentences(_LIST.sub("", line, count=1))
            for unit in units:
                tokens = list(_citations(unit))
                if not tokens and (header or _excluded(unit)):
                    continue
                ids = list(dict.fromkeys(value for _, value, valid in tokens if valid))
                claims.append(Claim(
                    claim_id=f"c{len(claims) + 1}", text=unit,
                    evidence_ids=[value for value in ids if value.startswith("ev:")],
                    path_ids=[value for value in ids if value.startswith("path:")],
                ))
        return claims

    def verify(self, claims: list[Claim], registry: dict) -> VerificationResult:
        unsupported = []
        unknown = {}
        for claim in claims:
            expected = {value: Evidence for value in claim.evidence_ids}
            expected.update({value: Path for value in claim.path_ids})
            tokens = list(_citations(claim.text))
            problems = []
            for _, value, valid in tokens:
                if not valid or (value in expected and not isinstance(registry.get(value), expected[value])):
                    problems.append(value)
            for value, model in expected.items():
                if not isinstance(registry.get(value), model):
                    problems.append(value)
            if not expected or problems:
                unsupported.append(claim.text)
                unknown.update(dict.fromkeys(problems))
        return VerificationResult(passed=not (unsupported or unknown),
                                  unsupported_claims=unsupported, unknown_ids=list(unknown))
