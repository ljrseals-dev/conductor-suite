"""WorldModelGraph — the latent dynamics of a game, as a graph.

States are nodes; transitions are edges. This is what DreamerLite's
imagination rollouts are indexed by, and it is what evaluation queries
for 'no-progress' and 'loop' pathologies.
"""
from __future__ import annotations
from .base import Graph


class WorldModelGraph(Graph):
    def add_state(self, state_id: str, *, progress: float = 0.0,
                  is_terminal: bool = False, **attrs) -> None:
        self.add_node(state_id, progress=progress,
                      is_terminal=is_terminal, **attrs)

    def add_transition(self, src: str, dst: str, *, action: str,
                       reward: float = 0.0, **attrs) -> None:
        self.add_edge(src, dst, action=action, reward=reward, **attrs)

    def max_progress(self) -> float:
        return max((a.get("progress", 0.0) for a in self.nodes.values()),
                   default=0.0)

    def infinite_loops(self) -> list[list[str]]:
        return self.cycles()

    def dead_ends(self) -> list[str]:
        return [n for n, a in self.nodes.items()
                if not self.neighbors(n) and not a.get("is_terminal")]
