"""T-30 보정 테스트: alias_overrides.csv 형식·사유, 구상호·해외 종속법인 보정 동작, --no-directory 에서 이름표 ID 보정 행
건너뛰기(unknown_override="skip"). 실데이터 미사용(config/alias_overrides.csv 는 형식만 검사)."""
from __future__ import annotations

import csv
import json
import re
import zipfile
from pathlib import Path

import pytest

from kgraph.common.io import read_jsonl, write_jsonl
from kgraph.common.models import Relation
from kgraph.ingest.dart.ownership import EntityRef, config_dir
from kgraph.resolve.__main__ import main as resolve_main
from kgraph.resolve.names import clean_name, match_key
from kgraph.resolve.relations import ResolveLog, resolve_relations
from kgraph.resolve.resolver import RESOLVER_VERSION, Resolver

_ID_RE = re.compile(r"^(?:\d{8}|UNRESOLVED|PERSON|UNR:[0-9a-f]{12}|PER:.+)$")


def org(name: str) -> EntityRef:
    return EntityRef(corp_code=None, name_raw=name, kind_hint="ORG")


def _alias(tmp_path: Path, body: str) -> Path:
    f = tmp_path / "alias.csv"
    f.write_text("name_raw,entity_id,filer_id,note\n" + body, encoding="utf-8-sig")
    return f


# ---------------------------------------------------------------- 실제 보정 파일 형식(근거 기록)
def test_config_alias_overrides_rows_have_reason_and_valid_ids():
    path = config_dir() / "alias_overrides.csv"
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    assert rows, "보정 파일이 비어 있음"
    keys = set()
    for i, r in enumerate(rows, start=2):
        assert None not in r, f"{i}행: 열 수 초과(쉼표가 있는 이름은 따옴표로 감쌀 것)"
        name, eid = r["name_raw"].strip(), r["entity_id"].strip()
        if name.startswith("#"):
            continue
        assert _ID_RE.match(eid), f"{i}행 entity_id 형식: {eid!r}"
        assert len((r.get("note") or "").strip()) >= 10, f"{i}행: 사유(note) 없음"
        key = ((r.get("filer_id") or "").strip(), match_key(clean_name(name).main))
        assert key not in keys, f"{i}행: 같은 키 중복 {key}"
        keys.add(key)


# ---------------------------------------------------------------- 보정 동작
def test_old_name_override_and_foreign_subsidiary_block(tmp_path, master, directory, mk):
    """구상호 -> 현 법인(형태 표기 변형 포함), 해외 종속법인 괄호 이름 -> UNRESOLVED(제출회사 자기 루프로 버려지지 않음)."""
    f = _alias(tmp_path, "쌍용자동차,00164742,,구상호 테스트용 사유 문장\n"
                         "현대자동차(곤산),UNRESOLVED,,해외 종속법인 테스트용 사유\n")
    r = Resolver(master, f, directory=directory)
    for raw in ("쌍용자동차", "쌍용자동차(주)", "(주)쌍용자동차 (주1)"):
        res = r.resolve(org(raw))
        assert (res.entity_id, res.method, res.detail) == ("00164742", "ALIAS", "override"), raw
        assert res.candidate_source == "MASTER"
    # 보정 없으면 "현대자동차(곤산)"은 괄호를 떼고 제출회사 자신(00164742)으로 해소된다
    plain = Resolver(master, directory=directory).resolve(org("현대자동차(곤산)"))
    assert plain.entity_id == "00164742" and "paren_dropped" in plain.detail
    blocked = r.resolve(org("현대자동차(곤산)"))
    assert blocked.method == "UNRESOLVED" and blocked.detail == "override_unresolved"
    assert blocked.entity_id.startswith("UNR:") and blocked.candidate_source is None
    # 관계 단위: 자기 루프로 버려지지 않고 UNR 관계 1건으로 남는다
    rlog = ResolveLog()
    rels, _ents, _evs = resolve_relations([mk.inv("00164742", "현대자동차", "현대자동차(곤산)", ratio=100.0)], r,
                                          log=rlog)
    assert rlog.self_loops == 0 and len(rels) == 1 and rels[0].dst_id == blocked.entity_id


def test_override_to_existing_unr_merges_spelling_variant(tmp_path, master):
    from kgraph.common.ids import make_unresolved_id
    target = make_unresolved_id("한국비즈니스금융대부")
    f = _alias(tmp_path, f"한국비지니스금융대부,{target},,철자 변형 테스트용 사유\n")
    r = Resolver(master, f)
    assert r.resolve(org("한국비지니스\n금융대부")).entity_id == target
    assert r.resolve(org("(주)한국비즈니스금융대부")).entity_id == target      # 보정 없이도 같은 UNR


# ---------------------------------------------------------------- --no-directory 와 이름표 ID 보정 행
def test_unknown_override_error_by_default_skip_when_requested(tmp_path, master):
    f = _alias(tmp_path, "JTBC,01000099,,이름표 전용 ID 테스트용 사유\nKT&G,00244455,,마스터 ID 테스트용 사유\n")
    with pytest.raises(ValueError, match="알 수 없는 entity_id"):
        Resolver(master, f)
    r = Resolver(master, f, unknown_override="skip")
    assert r.skipped_overrides == [{"line": 2, "name_raw": "JTBC", "entity_id": "01000099"}]
    assert r.resolve(org("JTBC")).method == "UNRESOLVED"           # 건너뛴 행은 일반 규칙으로
    assert r.resolve(org("KT&G")).detail == "override"               # 나머지 행은 그대로 적용
    assert RESOLVER_VERSION.startswith("0.2.")


def _zip(path: Path, rows: list[tuple[str, str, str]]) -> Path:
    xml = "<result>" + "".join(
        f"<list><corp_code>{c}</corp_code><corp_name>{n}</corp_name><corp_eng_name></corp_eng_name>"
        f"<stock_code>{s}</stock_code><modify_date>20250101</modify_date></list>" for c, n, s in rows) + "</result>"
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("CORPCODE.xml", xml.encode("utf-8"))
    return path


def test_cli_no_directory_skips_directory_overrides(tmp_path, master, mk, monkeypatch):
    data = tmp_path / "data"
    write_jsonl(data / "normalized" / "entities" / "dart_master.jsonl", master)
    zp = _zip(data / "raw" / "dart" / "corpCode" / "a.zip", [("01000099", "제이티비씨", " ")])
    write_jsonl(tmp_path / "raw" / "ownership_2025.jsonl",
                [mk.inv("00164742", "현대자동차", "JTBC", ratio=1.0), mk.inv("00164742", "현대자동차", "KT&G", ratio=2.0)])
    alias = _alias(tmp_path, "JTBC,01000099,,이름표 전용 ID 테스트용 사유\nKT&G,00244455,,마스터 ID 테스트용 사유\n")
    monkeypatch.setenv("DATA_DIR", str(data))
    monkeypatch.setenv("KGRAPH_ENV_FILE", "")
    from kgraph.common.config import get_settings
    get_settings.cache_clear()
    try:
        base = ["--in", str(tmp_path / "raw"), "--master", str(data / "normalized/entities/dart_master.jsonl"),
                "--corpcode-zip", str(zp), "--alias-file", str(alias)]
        assert resolve_main([*base, "--out", str(tmp_path / "full")]) == 0
        assert resolve_main([*base, "--out", str(tmp_path / "nodir"), "--no-directory"]) == 0
    finally:
        get_settings.cache_clear()
    full = {r.dst_id for r in read_jsonl(tmp_path / "full/relations/ownership_2025.jsonl", Relation)}
    nodir = {r.dst_id for r in read_jsonl(tmp_path / "nodir/relations/ownership_2025.jsonl", Relation)}
    assert full == {"01000099", "00244455"}
    assert "00244455" in nodir and any(d.startswith("UNR:") for d in nodir)
    meta = json.loads((tmp_path / "nodir/resolve_summary.json").read_text(encoding="utf-8"))["meta"]
    assert meta["no_directory"] is True and meta["skipped_overrides"][0]["entity_id"] == "01000099"
    meta_full = json.loads((tmp_path / "full/resolve_summary.json").read_text(encoding="utf-8"))["meta"]
    assert meta_full["no_directory"] is False and meta_full["skipped_overrides"] == []


# ---------------------------------------------------------------- D-87 출생 표기 분리 (neo4j_mapping 2.6-3)
def _persons(master, mk, names, relate="특수관계인", filer="01199727"):
    rlog = ResolveLog()
    raw = [mk.maj(filer, "제출회사", n, ratio=1.0 + i, shares=10 + i, relate=relate) for i, n in enumerate(names)]
    rels, ents, _ = resolve_relations(raw, Resolver(master), log=rlog)
    return rels, ents, rlog


def test_birth_tag_extraction_keeps_main_core():
    for raw, tag in [("박상준(72년생)", "72년생"), ("박상준 (1972년생)", "1972년생"), ("박상준(1972.03)", "1972.03"),
                     ("박상준(1972)", "1972"), ("박상준(60년)", "60년"), ("박상준(朴相俊)", ""), ("박상준(JIN TAO)", ""),
                     ("조에밀리리(조현민)", ""), ("박상준(등기)", ""), ("박상준(36)", ""), ("박상준(前 대표)", "")]:
        cn = clean_name(raw)
        assert cn.birth_tag == tag, raw
    cn = clean_name("박상준(72년생)")
    assert (cn.main, cn.core) == ("박상준 (72년생)", "박상준")            # 정리명·UNR 입력 불변


def test_d87_birth_years_split_two_persons(master, mk):
    """01199727 박상준(72년생)/(60년생): 같은 보고서·같은 relate·각주 없음 -> 2명(이전에는 same_person_indistinct)."""
    from kgraph.common.ids import make_person_id
    rels, _ents, rlog = _persons(master, mk, ["박상준(72년생)", "박상준(60년생)"])
    srcs = {r.src_id for r in rels}
    assert len(rels) == 2 and len(srcs) == 2
    assert srcs == {make_person_id("01199727", "박상준#특수관계인||72년생"),
                    make_person_id("01199727", "박상준#특수관계인||60년생")}
    g = rlog.person_groups[0]
    assert g["decision"] == "split" and g["combos"] == ["특수관계인||72년생", "특수관계인||60년생"]


@pytest.mark.parametrize("names", [["박상준", "박상준(朴相俊)"], ["JIN TAO", "JIN TAO(JIN TAO)"],
                                   ["조에밀리리(조현민)", "조에밀리리"], ["박상준(등기)", "박상준"]])
def test_d87_labels_do_not_split(master, mk, names):
    from kgraph.common.ids import make_person_id
    rels, _ents, rlog = _persons(master, mk, names)
    assert rlog.person_groups and rlog.person_groups[0]["decision"] != "split", names
    assert len({r.src_id for r in rels}) == 1
    # 기본 이름키(정리명) 그대로 — make_person_id 입력 불변
    assert rels[0].src_id == make_person_id("01199727", rlog.person_groups[0]["name_clean"])


def test_d87_existing_split_ids_unchanged(master, mk):
    """출생 표기가 없는 분리(relate 다름)는 이름키에 '|' 가 덧붙지 않아 기존 PER ID 그대로."""
    from kgraph.common.ids import make_person_id
    raw = [mk.maj("00164835", "두산에너빌리티", "박상현", ratio=1.0, relate="특수관계인"),
           mk.maj("00164835", "두산에너빌리티", "박상현", ratio=2.0, relate="등기 임원")]
    rels, _e, _ = resolve_relations(raw, Resolver(master), log=ResolveLog())
    assert {r.src_id for r in rels} == {make_person_id("00164835", "박상현#특수관계인|"),
                                        make_person_id("00164835", "박상현#등기임원|")}
