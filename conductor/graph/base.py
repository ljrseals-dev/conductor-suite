"""The Conductor graph base class.

Every artifact in Conductor is a graph: games, corpora, provenance, world
models. This module defines the smallest useful directed graph with
attributes on nodes and edges, plus the query primitives that the rest
of the system builds on.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from typing import Any, Callable, Iterator


@dataclass
class Edge:
    src: str
    dst: str
    attrs: dict[str, Any] = field(default_factory=dict)


class Graph:
    """Directed graph with node and edge attributes."""

    def __init__(self) -> None:
        self.nodes: dict[str, dict[str, Any]] = {}
        self.edges: dict[tuple[str, str], dict[str, Any]] = {}

    # ---- mutation --------------------------------------------------------
    def add_node(self, node: str, **attrs) -> None:
        self.nodes.setdefault(node, {}).update(attrs)

    def add_edge(self, src: str, dst: str, **attrs) -> None:
        self.nodes.setdefault(src, {})
        self.nodes.setdefault(dst, {})
        self.edges.setdefault((src, dst), {}).update(attrs)

    def remove_node(self, node: str) -> None:
        self.nodes.pop(node, None)
        for key in list(self.edges):
            if node in key:
                self.edges.pop(key)

    def remove_edge(self, src: str, dst: str) -> None:
        self.edges.pop((src, dst), None)

    # ---- queries ---------------------------------------------------------
    def neighbors(self, node: str) -> list[str]:
        return [dst for (src, dst) in self.edges if src == node]

    def predecessors(self, node: str) -> list[str]:
        return [src for (src, dst) in self.edges if dst == node]

    def reachable(self, src: str, dst: str) -> bool:
        if src not in self.nodes or dst not in self.nodes:
            return False
        seen: set[str] = {src}
        q: deque[str] = deque([src])
        while q:
            cur = q.popleft()
            if cur == dst:
                return True
            for nxt in self.neighbors(cur):
                if nxt not in seen:
                    seen.add(nxt)
                    q.append(nxt)
        return False

    def shortest_path(self, src: str, dst: str) -> list[str] | None:
        if src not in self.nodes or dst not in self.nodes:
            return None
        prev: dict[str, str | None] = {src: None}
        q: deque[str] = deque([src])
        while q:
            cur = q.popleft()
            if cur == dst:
                path = []
                while cur is not None:
                    path.append(cur)
                    cur = prev[cur]
                return list(reversed(path))
            for nxt in self.neighbors(cur):
                if nxt not in prev:
                    prev[nxt] = cur
                    q.append(nxt)
        return None

    def cycles(self) -> list[list[str]]:
        """Return all elementary cycles (Johnson-style, simplified)."""
        found: list[list[str]] = []
        for start in self.nodes:
            stack = [(start, [start])]
            while stack:
                node, path = stack.pop()
                for nxt in self.neighbors(node):
                    if nxt == start:
                        found.append(path + [nxt])
                    elif nxt not in path:
                        stack.append((nxt, path + [nxt]))
        return found

    def is_dag(self) -> bool:
        return not self.cycles()

    def subgraph(self, predicate: Callable[[str, dict], bool]) -> "Graph":
        out = Graph()
        for n, attrs in self.nodes.items():
            if predicate(n, attrs):
                out.add_node(n, **attrs)
        for (u, v), attrs in self.edges.items():
            if u in out.nodes and v in out.nodes:
                out.add_edge(u, v, **attrs)
        return out

    def merge(self, other: "Graph") -> "Graph":
        out = Graph()
        for n, attrs in {**self.nodes, **other.nodes}.items():
            out.add_node(n, **attrs)
        for e, attrs in {**self.edges, **other.edges}.items():
            out.add_edge(*e, **attrs)
        return out

    # ---- similarity ------------------------------------------------------
    def similarity(self, other: "Graph") -> float:
        """Jaccard similarity over edges. Cheap baseline."""
        a = set(self.edges)
        b = set(other.edges)
        if not a and not b:
            return 1.0
        return len(a & b) / len(a | b)

    # ---- iteration -------------------------------------------------------
    def __len__(self) -> int:
        return len(self.nodes)

    def __iter__(self) -> Iterator[str]:
        return iter(self.nodes)

    def __contains__(self, node: str) -> bool:
        return node in self.nodes

    # ---- serialization ---------------------------------------------------
    def to_dict(self) -> dict[str, Any]:
        return {
            "nodes": {n: dict(a) for n, a in self.nodes.items()},
            "edges": [
                {"src": u, "dst": v, "attrs": dict(a)}
                for (u, v), a in self.edges.items()
            ],
        }

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "Graph":
        g = cls()
        for n, attrs in d.get("nodes", {}).items():
            g.add_node(n, **attrs)
        for e in d.get("edges", []):
            g.add_edge(e["src"], e["dst"], **e.get("attrs", {}))
        return g
