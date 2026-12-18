"""ProvenanceGraph — checkpoints, their training sources, their seeds."""
from __future__ import annotations
from .base import Graph
from .corpus import CorpusGraph


class ProvenanceGraph(Graph):
    def add_checkpoint(self, checkpoint_id: str, *, stage: str,
                       seed: int, source_ids: list[str],
                       metrics: dict | None = None, **attrs) -> None:
        self.add_node(checkpoint_id, kind="checkpoint", stage=stage,
                      seed=seed, source_ids=source_ids,
                      metrics=metrics or {}, **attrs)
        for sid in source_ids:
            self.add_edge(checkpoint_id, sid, kind="trained_on")

    def add_source(self, source_id: str, *, tier: str, license: str,
                   ship_weights: bool) -> None:
        self.add_node(source_id, kind="source", tier=tier,
                      license=license, ship_weights=ship_weights)

    def is_shippable(self) -> tuple[bool, list[str]]:
        """A graph is shippable iff no checkpoint used any non-shippable source."""
        violations: list[str] = []
        for ckpt, attrs in self.nodes.items():
            if attrs.get("kind") != "checkpoint":
                continue
            for sid in attrs.get("source_ids", []):
                src = self.nodes.get(sid, {})
                if not src.get("ship_weights", False):
                    violations.append(
                        f"checkpoint '{ckpt}' trained on non-shippable "
                        f"source '{sid}' (tier={src.get('tier')})")
        return (len(violations) == 0, violations)

    def from_corpus(self, corpus: CorpusGraph) -> "ProvenanceGraph":
        for n, a in corpus.nodes.items():
            if a.get("kind") == "source":
                self.add_source(n, tier=a["tier"], license=a["license"],
                                ship_weights=a["ship_weights"])
        return self
