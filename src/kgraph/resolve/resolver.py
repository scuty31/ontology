"""F-08 엔터티 해소기: EntityRef(원문명) -> entity_id.

규칙(우선순위 순, 02_features F-08)
  (0) 수작업 보정 `config/alias_overrides.csv` (name_raw -> entity_id, filer_id로 범위 한정 가능)   -> ALIAS(detail=override)
  (1) corp_code 직접 제공                                                                       -> CORP_CODE
  개인(kind_hint=PERSON): 상장사 마스터 이름 완전 일치면 법인(힌트 약신뢰, T-16 권고), 아니면 PER: (해소 시도 안 함)
  해외 법인명(영문+해외 접미사·국가 표기·유한공사): 해소 시도 안 함 -> UNR: (foreign_like=True)
  영문 전용 이름(접미사 없음, 예: "KT&G"): 상장사 마스터 완전 일치만 허용, 아니면 UNR:
  (2) 정리명 엄격 키 완전 일치가 유일(동명 후보는 형태·상장 여부로만 결정, 그 밖은 모호 -> UNR:) -> EXACT
  (3) 별칭(Entity.aliases)·변형 키(LG=엘지, 제3차=제삼차)·원문의 구상호 "(구, X)" 일치        -> ALIAS
  (4) 편집 유사도 >= threshold 이고 2위와 격차 >= gap, 앞 2자·숫자열 동일 (기본 master 후보만, D-76) -> FUZZY(score<1)
  (5) 실패 -> UNR: (ids.make_unresolved_id(clean_name(raw).main) — 각주·상태·종류 꼬리표를 뗀 정리명, D-77)

후보 풀: `entities`(그래프에 들어가는 상장사 마스터, 출처 MASTER) + 선택 `directory`(corpCode 전체 이름표 — 비상장 피출자
해소용, 출처 DIRECTORY). D-76: 이름표 후보는 EXACT·ALIAS(엄격 키·별칭·변형 키 완전 일치)만, FUZZY는 master만
(`FuzzyParams.pool` 기본 master). 같은 키 후보가 여럿이면 법인 형태 일치 1개 -> 상장사 1개 -> 아니면 UNR(모호).
directory 엔터티로 해소되면 resolve_relations가 그 Entity를 신규 엔터티로 내보낸다. Resolution.candidate_source = 출처.
"""
from __future__ import annotations

import csv
import hashlib
import math
import re
from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from pydantic import BaseModel

from kgraph.common.ids import make_person_id, make_unresolved_id
from kgraph.common.models import Entity, EntityKind
from kgraph.ingest.dart.ownership import EntityRef
from kgraph.resolve.names import (
    PREF_TICKER_RE,
    CleanName,
    clean_name,
    foreign_like,
    match_key,
    name_form,
    person_name,
    variant_key,
)

RESOLVER_VERSION = "0.2.2"   # T-20a: D-75~D-79. 0.2.1(T-30): --no-directory 보정 행 skip. 0.2.2(T-30 후속): D-87 출생 표기 분리

Method = Literal["CORP_CODE", "EXACT", "ALIAS", "FUZZY", "UNRESOLVED", "PERSON"]
LISTED_MARKETS = frozenset({"KOSPI", "KOSDAQ", "KONEX"})
FORCE_UNRESOLVED = "UNRESOLVED"   # alias_overrides.csv에서 잘못된 매칭을 막을 때
FORCE_PERSON = "PERSON"
SOURCE_MASTER = "MASTER"
SOURCE_DIRECTORY = "DIRECTORY"
CandidateSource = Literal["MASTER", "DIRECTORY"]


class Resolution(BaseModel):
    entity_id: str
    method: Method
    score: float
    candidates: list[tuple[str, float]]   # 상위 3개 (entity_id, 점수)
    # ---- 아래는 인터페이스 추가 필드(기본값 있음, 리포트·검수 시트용) ----
    detail: str = ""                      # 세부 경로(override, variant, old_name, tiebreak_listed, ambiguous, foreign …)
    foreign_like: bool = False
    name_clean: str = ""                  # 정리명(UNR/PER 이름·ID 입력)
    kind: EntityKind = "ORG"
    share_class_hint: str | None = None   # 원문명에 붙은 주식 종류 표기(예: "롯데칠성음료 우선주" -> PREFERRED)
    candidate_source: CandidateSource | None = None
    # 선택된 entity_id 의 출처(D-76 조건 5, D-84): master 에 있으면 MASTER, 이름표에만 있으면 DIRECTORY,
    # UNRESOLVED·PERSON(·이름표에도 없는 corp_code)이면 None. resolve_report.csv·SC-03 시트에 같은 이름의 열.


@dataclass(frozen=True)
class FuzzyParams:
    """FUZZY 규칙(4). 유사도 = 1 - 편집거리/긴 쪽 길이 (variant_key 기준).

    T-20 표본: 2-gram Dice는 접두·포함 차이("이엔에스시스템"/"엔에스시스템" 0.91, "에이디개발"/"피에이디개발" 0.89)를
    오타와 구분하지 못해 편집거리 + 가드로 바꿨다. 가드: 키 길이 >= min_len, 앞 prefix_len 글자 동일, 숫자열 동일
    (제18호/제15호, 제일차/제이차 구분), 1위-2위 격차 >= gap. 2-gram은 후보 생성에만 쓴다.
    """
    threshold: float = 0.9
    gap: float = 0.05
    min_len: int = 6
    prefix_len: int = 2
    pool: Literal["master", "all"] = "master"    # 유사도 후보 풀. 기본 master(D-76 조건 2). all = + corpCode 이름표
    display_threshold: float = 0.6               # 리포트 후보 표시 하한
    probe_dice: float = 0.5                      # 후보 생성용 2-gram Dice 하한


def _levenshtein(a: str, b: str) -> int:
    if a == b:
        return 0
    if len(a) < len(b):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def edit_similarity(a: str, b: str) -> float:
    if not a and not b:
        return 1.0
    return 1 - _levenshtein(a, b) / max(len(a), len(b))


def _bigrams(key: str) -> frozenset[str]:
    if len(key) < 2:
        return frozenset({key}) if key else frozenset()
    return frozenset(key[i:i + 2] for i in range(len(key) - 1))


def _digits(key: str) -> tuple[str, ...]:
    return tuple(re.findall(r"\d+", key))


def file_digest(path: Path | None) -> str:
    if path is None or not Path(path).exists():
        return "none"
    return hashlib.sha1(Path(path).read_bytes()).hexdigest()[:8]


class Resolver:
    def __init__(self, entities: Iterable[Entity], alias_file: Path | None = None, *,
                 directory: Iterable[Entity] | None = None,
                 fuzzy: FuzzyParams | None = None,
                 unknown_override: Literal["error", "skip"] = "error"):
        """entities: 상장사 마스터(F-02). directory(인터페이스 추가, 선택): corpCode 전체 이름표 Entity(비상장 포함).
        alias_file: config/alias_overrides.csv (name_raw,entity_id[,filer_id][,note]).
        unknown_override(T-30 추가): 보정 파일의 entity_id 가 후보 풀에 없을 때 error(기본, 오타 방지) | skip(그 행을
        건너뛰고 skipped_overrides 에 기록 — 이름표 ID를 가리키는 보정 행이 있는 상태에서 --no-directory 참고 실행용)."""
        self.fuzzy = fuzzy or FuzzyParams()
        self._entities: dict[str, Entity] = {}
        self._master: set[str] = set()
        self._form: dict[str, str] = {}
        self._primary: dict[str, set[str]] = defaultdict(set)    # match_key -> ids (name_ko·corpCode 이름)
        self._alias: dict[str, set[str]] = defaultdict(set)      # match_key -> ids (aliases)
        self._variant: dict[str, set[str]] = defaultdict(set)    # variant_key -> ids (전부)
        self._fz_keys: list[tuple[str, str, frozenset[str], tuple[str, ...]]] = []   # (key, id, bigrams, digits)
        self._fz_index: dict[str, list[int]] = defaultdict(list)
        self._cache: dict[tuple, Resolution] = {}

        for e in entities:
            self._add(e, master=True)
        for e in directory or ():
            if e.entity_id in self._master:
                # 같은 corp_code: corpCode 이름을 1차 이름으로 추가만 한다(마스터 Entity 유지)
                self._index_name(e.name_ko, e.entity_id, primary=True)
                continue
            self._add(e, master=False)
        self._build_fuzzy()

        self.alias_file = Path(alias_file) if alias_file else None
        self._overrides: dict[tuple[str, str], str] = {}   # (filer_id 또는 "", match_key) -> entity_id
        self.unknown_override = unknown_override
        self.skipped_overrides: list[dict] = []            # unknown_override="skip" 으로 건너뛴 행
        if self.alias_file is not None and self.alias_file.exists():
            self._load_overrides(self.alias_file)
        self.version = f"{RESOLVER_VERSION}+ov.{file_digest(self.alias_file)}+fz.{self.fuzzy.pool}" \
                       f"{self.fuzzy.threshold:g}/{self.fuzzy.gap:g}"

    # ------------------------------------------------------------------ 색인
    def _index_name(self, name: str | None, eid: str, *, primary: bool) -> None:
        if not name:
            return
        cn = clean_name(name)
        for text in dict.fromkeys((cn.main, cn.core)):
            k = match_key(text)
            if k:
                (self._primary if primary else self._alias)[k].add(eid)
            v = variant_key(text)
            if v:
                self._variant[v].add(eid)

    def _add(self, e: Entity, *, master: bool) -> None:
        if e.kind != "ORG":
            return
        self._entities[e.entity_id] = e
        if master:
            self._master.add(e.entity_id)
        self._form[e.entity_id] = name_form(e.name_ko) or "STOCK"   # corpCode 이름은 주식회사를 뗀다 -> 기본 STOCK
        self._index_name(e.name_ko, e.entity_id, primary=True)
        for a in e.aliases:
            self._index_name(a, e.entity_id, primary=False)

    def _build_fuzzy(self) -> None:
        seen: set[tuple[str, str]] = set()
        for v, ids in self._variant.items():
            if len(v) < self.fuzzy.min_len:
                continue
            for eid in ids:
                if self.fuzzy.pool == "master" and eid not in self._master:
                    continue
                if (v, eid) in seen:
                    continue
                seen.add((v, eid))
                idx = len(self._fz_keys)
                bg = _bigrams(v)
                self._fz_keys.append((v, eid, bg, _digits(v)))
                for b in bg:
                    self._fz_index[b].append(idx)

    def _load_overrides(self, path: Path) -> None:
        with open(path, "r", encoding="utf-8-sig", newline="") as f:
            for lineno, row in enumerate(csv.DictReader(f), start=2):
                name = (row.get("name_raw") or "").strip()
                eid = (row.get("entity_id") or "").strip()
                if not name or name.startswith("#"):
                    continue
                if not eid:
                    raise ValueError(f"{path}:{lineno}: entity_id 비어 있음")
                if eid not in (FORCE_UNRESOLVED, FORCE_PERSON) and eid not in self._entities \
                        and not eid.startswith(("UNR:", "PER:")):
                    if self.unknown_override == "skip":
                        self.skipped_overrides.append({"line": lineno, "name_raw": name, "entity_id": eid})
                        continue
                    raise ValueError(f"{path}:{lineno}: 알 수 없는 entity_id {eid!r}")
                filer = (row.get("filer_id") or "").strip()
                self._overrides[(filer, match_key(clean_name(name).main))] = eid

    # ------------------------------------------------------------------ 조회 보조
    def get_entity(self, entity_id: str) -> Entity | None:
        return self._entities.get(entity_id)

    def is_master(self, entity_id: str) -> bool:
        return entity_id in self._master

    def source_of(self, entity_id: str) -> CandidateSource | None:
        """후보 출처(D-76 조건 5): MASTER(상장사 마스터) / DIRECTORY(corpCode 이름표에만 있음) / None(그 밖)."""
        if entity_id in self._master:
            return SOURCE_MASTER
        if entity_id in self._entities:
            return SOURCE_DIRECTORY
        return None

    def _with_sources(self, res: Resolution) -> Resolution:
        if res.method in ("UNRESOLVED", "PERSON"):
            return res
        return res.model_copy(update={"candidate_source": self.source_of(res.entity_id)})

    def _name(self, eid: str) -> str:
        e = self._entities.get(eid)
        return e.name_ko if e else eid

    def _tiebreak(self, ids: set[str], query_form: str | None) -> tuple[str | None, str]:
        if len(ids) == 1:
            return next(iter(ids)), ""
        pool = sorted(ids)
        if query_form:
            same = [i for i in pool if self._form.get(i) == query_form]
            if len(same) == 1:
                return same[0], "tiebreak_form"
            if same:
                pool = same
        listed = [i for i in pool if self._entities[i].market in LISTED_MARKETS]
        if len(listed) == 1:
            return listed[0], "tiebreak_listed"
        return None, "ambiguous"

    def _fuzzy_scores(self, key: str) -> list[tuple[str, float, str]]:
        """(entity_id, 편집 유사도, 일치한 후보 키) 내림차순(동점은 id 순). 엔터티별 최고 키 1개."""
        fz = self.fuzzy
        qb = _bigrams(key)
        if not qb or len(key) < fz.min_len:
            return []
        n = len(qb)
        need = math.ceil(fz.probe_dice * n / (2 - fz.probe_dice) - 1e-9)      # 최소 공유 2-gram 수
        probe = sorted(qb, key=lambda b: (len(self._fz_index.get(b, ())), b))[: max(1, n - need + 1)]
        cand: set[int] = set()
        for b in probe:
            cand.update(self._fz_index.get(b, ()))
        best: dict[str, tuple[float, str]] = {}
        for idx in cand:
            ckey, eid, bg, _d = self._fz_keys[idx]
            if 2 * len(qb & bg) / (len(qb) + len(bg)) < fz.probe_dice:
                continue
            if abs(len(ckey) - len(key)) > max(len(ckey), len(key)) * (1 - fz.display_threshold):
                continue
            s = edit_similarity(key, ckey)
            if s >= fz.display_threshold and (eid not in best or (s, ckey) > best[eid]):
                best[eid] = (s, ckey)
        return sorted(((i, sk[0], sk[1]) for i, sk in best.items()), key=lambda t: (-t[1], t[0]))

    @staticmethod
    def _top(ids: Iterable[str], score: float = 1.0) -> list[tuple[str, float]]:
        return [(i, score) for i in sorted(ids)][:3]

    # ------------------------------------------------------------------ 해소
    def resolve(self, ref: EntityRef, context_corp_code: str | None = None) -> Resolution:
        """context_corp_code: 그 행을 보고한 회사(Evidence.filer_id). PER: ID와 범위 한정 보정에 쓴다."""
        ck = (ref.corp_code, ref.name_raw, ref.kind_hint, context_corp_code)
        hit = self._cache.get(ck)
        if hit is None:
            hit = self._with_sources(self._resolve(ref, context_corp_code))
            self._cache[ck] = hit
        return hit

    def _unr(self, cn: CleanName, *, detail: str, fl: bool, cands: list[tuple[str, float]]) -> Resolution:
        return Resolution(entity_id=make_unresolved_id(cn.main), method="UNRESOLVED", score=0.0,
                          candidates=cands[:3], detail=detail, foreign_like=fl, name_clean=cn.main, kind="ORG",
                          share_class_hint=cn.share_class_hint)

    def _person(self, cn: CleanName, ctx: str | None, detail: str = "") -> Resolution:
        # 인명은 설명 괄호를 뗀 core 사용("조에밀리리(조현민)" -> "조에밀리리"), 한글 음절 사이 공백 제거("이 재 용")
        name = person_name(cn.core)
        return Resolution(entity_id=make_person_id(ctx or "", name), method="PERSON", score=1.0, candidates=[],
                          detail=detail or ("" if ctx else "no_context"), name_clean=name, kind="PERSON")

    def _master_exact(self, cn: CleanName, *, allow_variant: bool = True) -> tuple[str | None, Method, str]:
        """상장사 마스터 안에서만 엄격 키 -> 별칭 -> (allow_variant) 변형 키 완전 일치.
        영문 전용 이름은 allow_variant=False: "D-ID"(해외 스타트업)가 "(주)디아이디"로 읽히는 오매칭 방지(T-20 표본)."""
        for text, tag in dict.fromkeys(((cn.main, ""), (cn.core, "paren_dropped"))):
            k, v = match_key(text), variant_key(text)
            tiers = [(self._primary, k, "EXACT", ""), (self._alias, k, "ALIAS", "")]
            if allow_variant:
                tiers.append((self._variant, v, "ALIAS", "variant"))
            for tier, key, method, vtag in tiers:
                ids = {i for i in tier.get(key, ()) if i in self._master}
                if ids:
                    pick, why = self._tiebreak(ids, name_form(text))
                    if tag and pick:
                        method = "ALIAS"
                    return pick, method, ",".join(x for x in (tag, vtag, why) if x)   # type: ignore[return-value]
        return None, "UNRESOLVED", ""

    def _listed_variant(self, v: str, pick: str) -> str | None:
        """이름표(비마스터) 법인으로 해소됐지만 같은 변형 키에 상장사가 정확히 1개면 그 상장사.
        예: "씨제이(주)" — 엄격 키는 무관한 비상장 "씨제이"와 일치하지만 의도는 상장 "CJ(주)"(T-20 표본)."""
        if pick in self._master:
            return None
        listed = sorted(i for i in self._variant.get(v, ()) if i in self._master
                        and self._entities[i].market in LISTED_MARKETS)
        return listed[0] if len(listed) == 1 else None

    def _resolve(self, ref: EntityRef, ctx: str | None) -> Resolution:
        cn = clean_name(ref.name_raw)
        fl, strong = foreign_like(cn)
        # (1) corp_code
        if ref.corp_code:
            code = ref.corp_code.strip().zfill(8)
            return Resolution(entity_id=code, method="CORP_CODE", score=1.0, candidates=[(code, 1.0)],
                              detail="" if code in self._entities else "unknown_corp_code",
                              name_clean=cn.main, kind="ORG")
        keys = list(dict.fromkeys((match_key(cn.main), match_key(cn.core))))
        # (0) 수작업 보정 (제출회사 한정 > 전역, 정체성 이름 > core)
        for scope, key in [(sc, k) for sc in (ctx or "", "") for k in keys]:
            eid = self._overrides.get((scope, key))
            if eid is None:
                continue
            if eid == FORCE_UNRESOLVED:
                return self._unr(cn, detail="override_unresolved", fl=fl, cands=[])
            if eid == FORCE_PERSON:
                return self._person(cn, ctx, "override_person")
            kind: EntityKind = "PERSON" if eid.startswith("PER:") else "ORG"
            return Resolution(entity_id=eid, method="ALIAS", score=1.0, candidates=[(eid, 1.0)],
                              detail="override" + ("_filer" if scope else ""), foreign_like=fl,
                              name_clean=cn.main, kind=kind, share_class_hint=cn.share_class_hint)
        # 개인: 마스터 완전 일치만 법인으로 뒤집는다
        if ref.kind_hint == "PERSON":
            pick, method, why = self._master_exact(cn)
            if pick:
                return Resolution(entity_id=pick, method=method, score=1.0, candidates=[(pick, 1.0)],
                                  detail="person_hint_master" + (f",{why}" if why else ""), name_clean=cn.main)
            return self._person(cn, ctx)
        # 해외 법인명
        if strong:
            return self._unr(cn, detail="foreign", fl=True, cands=[])
        if fl:
            pick, method, why = self._master_exact(cn, allow_variant=False)
            if pick:
                return Resolution(entity_id=pick, method=method, score=1.0, candidates=[(pick, 1.0)],
                                  detail="latin_master" + (f",{why}" if why else ""), foreign_like=True,
                                  name_clean=cn.main, share_class_hint=cn.share_class_hint)
            return self._unr(cn, detail="latin_only", fl=True, cands=[])

        qform = name_form(cn.main)
        names = [(cn.main, "")]
        if cn.core != cn.main:
            names.append((cn.core, "paren_dropped"))
        names += [(o, "old_name") for o in cn.old_names]
        # (2) EXACT / (3) ALIAS
        for text, tag in names:
            k = match_key(text)
            v = variant_key(text)
            tiers = (
                (self._primary.get(k), "EXACT" if not tag else "ALIAS", tag),
                (self._alias.get(k), "ALIAS", tag or "alias"),
                (self._variant.get(v), "ALIAS", ",".join(x for x in (tag, "variant") if x)),
            )
            for ids, method, why in tiers:
                if not ids:
                    continue
                pick, tb = self._tiebreak(set(ids), qform)
                detail = ",".join(x for x in (why, tb) if x)
                if pick is None:
                    return self._unr(cn, detail=detail, fl=False, cands=self._top(ids))
                alt = self._listed_variant(v, pick)
                if alt is not None:
                    return Resolution(entity_id=alt, method="ALIAS", score=1.0,
                                      candidates=self._top({alt, pick}), detail="variant_listed_over_directory",
                                      name_clean=cn.main, share_class_hint=cn.share_class_hint)
                return Resolution(entity_id=pick, method=method, score=1.0,  # type: ignore[arg-type]
                                  candidates=self._top({pick} | set(ids)) if len(ids) > 1 else [(pick, 1.0)],
                                  detail=detail, name_clean=cn.main, share_class_hint=cn.share_class_hint)
        # (3b) 상장 우선주 종목명("삼성전자우", "삼성물산우B"): 어간이 상장사 마스터와 완전 일치할 때만
        m = PREF_TICKER_RE.match(cn.core.replace(" ", ""))
        if m:
            stem = CleanName(raw=m.group("stem"), main=m.group("stem"), core=m.group("stem"))
            pick, _method, why = self._master_exact(stem)
            if pick and self._entities[pick].market in LISTED_MARKETS:
                return Resolution(entity_id=pick, method="ALIAS", score=1.0, candidates=[(pick, 1.0)],
                                  detail=",".join(x for x in ("pref_ticker", why) if x), name_clean=cn.main,
                                  share_class_hint="PREFERRED")
        # (4) FUZZY
        v = variant_key(cn.core)
        scores = self._fuzzy_scores(v)
        top = [(i, round(sc, 4)) for i, sc, _k in scores[:3]]
        if scores and scores[0][1] >= self.fuzzy.threshold:
            best_id, best, best_key = scores[0]
            second = scores[1][1] if len(scores) > 1 else 0.0
            p = self.fuzzy.prefix_len
            why = ""
            if best_key[:p] != v[:p]:
                why = "fuzzy_prefix"
            elif _digits(best_key) != _digits(v):
                why = "fuzzy_digits"
            elif best - second < self.fuzzy.gap:
                why = "fuzzy_gap"
            if not why:
                return Resolution(entity_id=best_id, method="FUZZY", score=min(round(best, 4), 0.9999),
                                  candidates=top, detail="", name_clean=cn.main,
                                  share_class_hint=cn.share_class_hint)
            return self._unr(cn, detail=why, fl=False, cands=top)
        return self._unr(cn, detail="no_match", fl=False, cands=top)
