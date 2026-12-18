"""Cross-cutting queries: playability, determinism, corpus similarity."""
from __future__ import annotations
from .scene import SceneGraph
from .level import LevelGraph
from .corpus import CorpusGraph
from .provenance import ProvenanceGraph


def playable(scene: SceneGraph, level: LevelGraph,
             spawn_room: str, goal_room: str) -> list[str]:
    """Return all playability issues for a game."""
    issues: list[str] = []
    issues.extend(scene.validate())
    issues.extend(level.playable(spawn_room, goal_room))
    for entity_id in scene.entities_with_tag("player"):
        if entity_id not in scene.nodes:
            issues.append(f"player entity '{entity_id}' missing")
    return issues


def corpus_similarity(a: CorpusGraph, b: CorpusGraph) -> float:
    """Jaccard similarity over (source, license, contributes) tuples."""
    def features(g: CorpusGraph) -> set[tuple]:
        out = set()
        for n, attrs in g.nodes.items():
            if attrs.get("kind") == "source":
                out.add((n, attrs.get("license"),
                         tuple(sorted(attrs.get("contributes", [])))))
        return out
    fa, fb = features(a), features(b)
    if not fa and not fb:
        return 1.0
    return len(fa & fb) / len(fa | fb)


def provenance_audit(prov: ProvenanceGraph) -> dict:
    ok, violations = prov.is_shippable()
    return {
        "shippable": ok,
        "violations": violations,
        "checkpoints": sum(1 for a in prov.nodes.values()
                           if a.get("kind") == "checkpoint"),
        "sources": sum(1 for a in prov.nodes.values()
                       if a.get("kind") == "source"),
    }
