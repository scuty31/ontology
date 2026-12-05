"""T-33 동명 법인 보정은 확인한 제출회사 공시에서만 적용한다."""
from kgraph.ingest.dart.ownership import EntityRef, config_dir
from kgraph.resolve.resolver import Resolver

from kgraph.common.models import Entity


def test_t33_same_name_override_stays_with_filer():
    first = Entity(entity_id="00189732", kind="ORG", name_ko="티에스개발", market="UNLISTED")
    second = Entity(entity_id="00976518", kind="ORG", name_ko="티에스개발", market="UNLISTED")
    resolver = Resolver([], config_dir() / "alias_overrides.csv", directory=[first, second],
                        unknown_override="skip")
    ref = EntityRef(corp_code=None, name_raw="㈜티에스 개발", kind_hint="ORG")
    assert resolver.resolve(ref, "00113234").entity_id == first.entity_id
    assert resolver.resolve(ref, "00999999").method == "UNRESOLVED"

