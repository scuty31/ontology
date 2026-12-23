"""T-99 (f16-0.2.0): unresolved endpoints not multiplied, SELF_REFERENCE drop. Mock resolver only."""
import hashlib
import json
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from kgraph.extract import postprocess as pp
from kgraph.extract.llm import ExtractionResult
from kgraph.extract.sections import Chunk
from kgraph.ingest.dart.filings import FilingMeta

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures/extract/postprocess/candidate.json"
KNOWN = {"가상 공급사": ("00000001", 1.0), "가상 매출처": ("00000002", 1.0), "퍼지사": ("00000003", 0.95)}


@pytest.fixture
def sample():
    raw = json.loads(FIXTURE.read_text(encoding="utf-8"))
    text = "공시\n본문  발췌 " + "가" * 600
    chunk = Chunk(chunk_id="chunk.1", rcept_no="20260331000001", section_id="XI", section_title="가상 공시",
                  text=text, char_start=0, char_end=len(text), target_rel_types=["GUARANTEES"],
                  text_sha1=hashlib.sha1(text.encode()).hexdigest())
    filing = FilingMeta(rcept_no=chunk.rcept_no, corp_code="00000001", corp_name="가상 공급사",
                        report_nm="사업보고서 (2025.12)", rcept_dt=date(2026, 3, 31))
    resolver = Mock()

    def resolve(ref, **_):
        if ref.name_raw in KNOWN:
            eid, score = KNOWN[ref.name_raw]
            return SimpleNamespace(entity_id=eid, score=score, kind="ORG", name_clean=ref.name_raw,
                                   method="EXACT" if score == 1.0 else "FUZZY")
        return SimpleNamespace(entity_id="UNR:" + hashlib.sha1(ref.name_raw.encode()).hexdigest()[:12],
                               score=0.0, kind="ORG", name_clean=ref.name_raw, method="UNRESOLVED")
    resolver.resolve.side_effect = resolve
    return raw, chunk, filing, resolver


def run(sample, **changes):
    raw, chunk, filing, resolver = sample
    res = ExtractionResult(chunk_id=chunk.chunk_id, model="mock", prompt_version="v1", relations=[{**raw, **changes}])
    return pp.postprocess([res], {chunk.chunk_id: chunk}, resolver, pp.load_policy(),
                          filings={filing.rcept_no: filing})


def test_01_one_unresolved_endpoint_not_penalized(sample):
    out = run(sample, object_name="해외법인", confidence=0.8)
    assert len(out.relations) == 1 and out.relations[0].confidence == 0.8
    unr = [e for e in out.entities if e.entity_id.startswith("UNR:")]
    assert len(unr) == 1 and unr[0].is_resolved is False and unr[0].name_ko == "해외법인"


def test_02_fuzzy_times_model(sample):
    out = run(sample, object_name="퍼지사", confidence=0.8)
    assert out.relations[0].confidence == pytest.approx(0.76)
    out = run(sample, subject_name="미지사", object_name="퍼지사", confidence=0.8)
    assert out.relations[0].confidence == pytest.approx(0.76)


def test_03_both_unresolved_boundary_passes(sample):
    out = run(sample, subject_name="미지사", object_name="해외법인", confidence=0.6)
    assert len(out.relations) == 1 and out.relations[0].confidence == 0.6
    assert sum(e.entity_id.startswith("UNR:") for e in out.entities) == 2


def test_04_unresolved_low_model_confidence_dropped(sample):
    out = run(sample, object_name="해외법인", confidence=0.5999)
    assert out.relations == [] and [d["reason"] for d in out.dropped] == ["LOW_CONFIDENCE"]


def test_05_fuzzy_pushes_06_below_threshold(sample):
    out = run(sample, object_name="퍼지사", confidence=0.6)
    assert out.relations == [] and out.dropped[0]["reason"] == "LOW_CONFIDENCE"
    assert out.dropped[0]["detail"] == f"{0.6 * 0.95:g}"


@pytest.mark.parametrize("name", ["당사", "(연결실체)", "연결 회사", "（당사）"])
def test_06_self_reference_dropped(sample, name):
    out = run(sample, subject_name=name, confidence=0.9)
    assert out.relations == [] and out.entities == []
    assert [(d["reason"], d["detail"]) for d in out.dropped] == [("SELF_REFERENCE", "subject")]
    assert [i["reason"] for i in pp.review_queue_items(out)] == ["SELF_REFERENCE"]


def test_06_self_reference_object_side_and_anonymous(sample):
    out = run(sample, object_name="회사")
    assert [(d["reason"], d["detail"]) for d in out.dropped] == [("SELF_REFERENCE", "object")]
    out = run(sample, object_name="회사", is_anonymous=True)
    assert [(d["reason"], d["detail"]) for d in out.dropped] == [("SELF_REFERENCE", "object")]


def test_07_substring_not_self_reference(sample):
    out = run(sample, object_name="가나다회사")
    assert [d for d in out.dropped] == [] and len(out.relations) == 1
    assert pp._is_self_reference("가나다회사", ("회사",)) is False
    assert pp._is_self_reference("당사", ("회사",)) is False
    assert pp._is_self_reference("((당사))", ("당사",)) is False  # only one outer pair stripped


def test_08_anonymous_object_and_unresolved_subject(sample):
    out = run(sample, subject_name="미지사", is_anonymous=True, object_name="특정 거래처", confidence=0.7)
    assert len(out.relations) == 1 and out.relations[0].confidence == 0.7
    assert out.relations[0].dst_id.startswith("ANO:")


def test_09_report_counts_by_type(sample):
    raw, chunk, filing, resolver = sample
    rows = [{**raw, "object_name": "해외법인"},
            {**raw, "rel_type": "SUPPLIES_TO", "subject_name": "미지사", "object_name": "해외법인"},
            {**raw, "object_name": "가상 매출처", "amount": 9.0}]
    res = ExtractionResult(chunk_id=chunk.chunk_id, model="mock", prompt_version="v1", relations=rows)
    out = pp.postprocess([res], {chunk.chunk_id: chunk}, resolver, pp.load_policy(),
                         filings={filing.rcept_no: filing})
    report = pp.drop_report(out)
    assert report["unresolved_endpoint_relations"] == {"GUARANTEES": 1, "SUPPLIES_TO": 1}
    assert report["unresolved_entities"] == 2  # 미지사, 해외법인 (merged)


def test_10_version_and_policy():
    pol = pp.load_policy()
    assert pp.PIPELINE_VERSION == pol.pipeline_version == "f16-0.2.0"
    assert "SELF_REFERENCE" in pol.review_reasons and "SELF_REFERENCE" in pp.REVIEW_REASONS
    assert pol.self_reference_names == ("당사", "회사", "연결회사", "연결실체", "지배회사", "지배기업")


def test_determinism(sample):
    a, b = run(sample, object_name="해외법인"), run(sample, object_name="해외법인")
    dump = lambda o: json.dumps([o.model_dump(mode="json"), pp.drop_report(o), pp.review_queue_items(o)],
                                sort_keys=True, ensure_ascii=False, default=str)
    assert dump(a) == dump(b)
