"""SceneGraph — entities and their spatial relationships."""
from __future__ import annotations
from .base import Graph
from .logic import LogicGraph


class SceneGraph(Graph):
    """Entities are nodes; spatial/relational edges."""

    def add_entity(self, entity_id: str, *, tag: str, sprite_ref: str,
                   position: tuple[float, float] = (0.0, 0.0),
                   collider: dict | None = None,
                   logic: LogicGraph | None = None,
                   **attrs) -> None:
        self.add_node(entity_id, tag=tag, sprite_ref=sprite_ref,
                      position=position, collider=collider or {},
                      logic=logic, **attrs)

    def add_relationship(self, src: str, dst: str, *, kind: str, **attrs) -> None:
        self.add_edge(src, dst, kind=kind, **attrs)

    def entities_with_tag(self, tag: str) -> list[str]:
        return [n for n, a in self.nodes.items() if a.get("tag") == tag]

    def validate(self) -> list[str]:
        issues: list[str] = []
        for n, a in self.nodes.items():
            if not a.get("sprite_ref"):
                issues.append(f"entity '{n}' has no sprite")
            logic = a.get("logic")
            if logic is not None:
                for issue in logic.is_valid_fsm():
                    issues.append(f"{n}: {issue}")
        return issues
