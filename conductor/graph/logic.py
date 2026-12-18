"""LogicGraph — an entity's state machine."""
from __future__ import annotations
from .base import Graph


class LogicGraph(Graph):
    """FSM: states are nodes; transitions are edges."""

    def add_state(self, state: str, *, initial: bool = False,
                  terminal: bool = False, **attrs) -> None:
        self.add_node(state, initial=initial, terminal=terminal, **attrs)

    def add_transition(self, src: str, dst: str, *, event: str,
                       guard: str = "", actions: list[str] | None = None,
                       **attrs) -> None:
        self.add_edge(src, dst, event=event, guard=guard,
                      actions=actions or [], **attrs)

    # ---- validity --------------------------------------------------------
    def is_valid_fsm(self) -> list[str]:
        issues: list[str] = []
        initial = [n for n, a in self.nodes.items() if a.get("initial")]
        if len(initial) != 1:
            issues.append(f"expected exactly one initial state, got {len(initial)}")
        for n in self.nodes:
            exits = self.neighbors(n)
            if not exits and not self.nodes[n].get("terminal"):
                issues.append(f"state '{n}' has no exit and is not terminal")
        # every state must be reachable from initial
        if initial:
            init = initial[0]
            for n in self.nodes:
                if n != init and not self.reachable(init, n):
                    issues.append(f"state '{n}' is unreachable from '{init}'")
        return issues

    def initial_state(self) -> str | None:
        for n, a in self.nodes.items():
            if a.get("initial"):
                return n
        return None
