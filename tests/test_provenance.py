from conductor.graph.provenance import ProvenanceGraph
from conductor.provenance.manifest import Manifest


def test_shippable():
    p = ProvenanceGraph()
    p.add_source("kenney", tier="A", license="CC0", ship_weights=True)
    p.add_checkpoint("ckpt1", stage="logic", seed=42,
                     source_ids=["kenney"])
    ok, violations = p.is_shippable()
    assert ok and not violations


def test_not_shippable():
    p = ProvenanceGraph()
    p.add_source("commercial", tier="C", license="proprietary",
                 ship_weights=False)
    p.add_checkpoint("ckpt1", stage="logic", seed=42,
                     source_ids=["commercial"])
    ok, violations = p.is_shippable()
    assert not ok
    assert any("commercial" in v for v in violations)


def test_manifest_sign_verify():
    m = Manifest(seed=42)
    m.sign(b"secret")
    assert m.verify(b"secret")
    assert not m.verify(b"wrong")
