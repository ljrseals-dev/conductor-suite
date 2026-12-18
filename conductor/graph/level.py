"""LevelGraph — rooms and their connectivity."""
from __future__ import annotations
from .base import Graph


class LevelGraph(Graph):
    """Rooms are nodes; doors/gaps are edges."""

    def add_room(self, room: str, *, tiles: list[list[int]] | None = None,
                 entities: list[str] | None = None, **attrs) -> None:
        self.add_node(room, tiles=tiles or [], entities=entities or [], **attrs)

    def add_passage(self, src: str, dst: str, *, direction: str = "east",
                    one_way: bool = False, locked: bool = False, **attrs) -> None:
        self.add_edge(src, dst, direction=direction,
                      one_way=one_way, locked=locked, **attrs)

    def playable(self, spawn: str, goal: str) -> list[str]:
        issues: list[str] = []
        if spawn not in self.nodes:
            issues.append(f"spawn room '{spawn}' does not exist")
            return issues
        if goal not in self.nodes:
            issues.append(f"goal room '{goal}' does not exist")
            return issues
        if not self.reachable(spawn, goal):
            issues.append(f"goal '{goal}' not reachable from '{spawn}'")
        return issues
