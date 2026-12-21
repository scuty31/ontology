"""T-92 stage A cross-QA: v1 stays the default, v2 differs only by the two documented additions."""
import hashlib
import inspect
from pathlib import Path

import yaml

from kgraph.extract import sections
from kgraph.extract.llm import PROMPTS

ROOT = Path(__file__).resolve().parents[2]


def _rules(name):
    return yaml.safe_load((ROOT / "config" / name).read_text(encoding="utf-8"))


def test_default_version_is_v2_and_v1_config_has_no_new_keys():
    assert sections.DEFAULT_RULES_VERSION == "v2"
    v1 = _rules("extract_sections.yaml")
    assert all("min_untabled_chars" not in rule for rule in v1)
    assert "disclosed_supply_contracts" not in {rule["name"] for rule in v1}


def test_v2_is_v1_plus_exactly_two_additions():
    v1, v2 = _rules("extract_sections.yaml"), _rules("extract_sections_v2.yaml")
    v1_by, v2_by = {r["name"]: r for r in v1}, {r["name"]: r for r in v2}
    assert set(v2_by) - set(v1_by) == {"disclosed_supply_contracts"}
    changed = {n for n in v1_by if v1_by[n] != v2_by[n]}
    assert changed == {"consolidated_notes"}
    assert {k: v for k, v in v2_by["consolidated_notes"].items() if k != "min_untabled_chars"} == v1_by["consolidated_notes"]
    assert v2_by["consolidated_notes"]["min_untabled_chars"] == 200
    assert v2_by["disclosed_supply_contracts"] == {
        "name": "disclosed_supply_contracts", "level": 2, "parent": "투자자 보호",
        "include": ["공시내용 진행"], "target_rel_types": ["SUPPLIES_TO"]}


def test_no_environment_switch_for_rules_version():
    assert "environ" not in inspect.getsource(sections) and "getenv" not in inspect.getsource(sections)


def test_v1_prompt_bytes_pinned():
    data = (PROMPTS / "v1.md").read_bytes()
    assert hashlib.md5(data).hexdigest() == "b42c3aa1529c41a4be5df48053e19389"  # equals HEAD at T-92 QA
    v2 = (PROMPTS / "v2.md").read_text(encoding="utf-8")
    assert "건별 수주현황" in v2 and "0보다 큰" in v2
