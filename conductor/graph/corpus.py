"""CorpusGraph — sources, sessions, and their derivations."""
from __future__ import annotations
from .base import Graph


class CorpusGraph(Graph):
    def add_source(self, source_id: str, *, tier: str, license: str,
                   ship_weights: bool, contributes: list[str], **attrs) -> None:
        self.add_node(source_id, kind="source", tier=tier, license=license,
                      ship_weights=ship_weights, contributes=contributes,
                      **attrs)

    def add_session(self, session_id: str, *, source: str,
                    n_frames: int, **attrs) -> None:
        self.add_node(session_id, kind="session", n_frames=n_frames, **attrs)
        self.add_edge(source, session_id, kind="has_session")

    def shippable_sources(self) -> list[str]:
        return [n for n, a in self.nodes.items()
                if a.get("kind") == "source" and a.get("ship_weights")]

    def dirty_sources(self) -> list[str]:
        return [n for n, a in self.nodes.items()
                if a.get("kind") == "source" and not a.get("ship_weights")]
