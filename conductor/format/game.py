"""The .conductor file format. Games are graphs, serialized as JSON."""
from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
import json

from ..graph.scene import SceneGraph
from ..graph.level import LevelGraph
from ..graph.provenance import ProvenanceGraph


@dataclass
class ConductorGame:
    name: str
    viewport: tuple[int, int] = (320, 240)
    fps: int = 60
    palette: list[str] = field(default_factory=list)
    input_map: dict[str, str] = field(default_factory=dict)

    scene: SceneGraph = field(default_factory=SceneGraph)
    level: LevelGraph = field(default_factory=LevelGraph)
    provenance: ProvenanceGraph = field(default_factory=ProvenanceGraph)

    spawn_room: str = "start"
    goal_room: str = "goal"
    win_condition: str = "reach_goal"
    lose_condition: str = "player_dead"
    seed: int = 0

    # ---- serialization ---------------------------------------------------
    def to_dict(self) -> dict[str, Any]:
        return {
            "conductor_version": 1,
            "name": self.name,
            "viewport": list(self.viewport),
            "fps": self.fps,
            "palette": self.palette,
            "input_map": self.input_map,
            "scene": self.scene.to_dict(),
            "level": self.level.to_dict(),
            "provenance": self.provenance.to_dict(),
            "spawn_room": self.spawn_room,
            "goal_room": self.goal_room,
            "win_condition": self.win_condition,
            "lose_condition": self.lose_condition,
            "seed": self.seed,
        }

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "ConductorGame":
        g = cls(name=d["name"])
        g.viewport = tuple(d.get("viewport", [320, 240]))
        g.fps = d.get("fps", 60)
        g.palette = d.get("palette", [])
        g.input_map = d.get("input_map", {})
        g.scene = SceneGraph.from_dict(d.get("scene", {}))
        g.level = LevelGraph.from_dict(d.get("level", {}))
        g.provenance = ProvenanceGraph.from_dict(d.get("provenance", {}))
        g.spawn_room = d.get("spawn_room", "start")
        g.goal_room = d.get("goal_room", "goal")
        g.win_condition = d.get("win_condition", "reach_goal")
        g.lose_condition = d.get("lose_condition", "player_dead")
        g.seed = d.get("seed", 0)
        return g

    def save(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps(self.to_dict(), indent=2))

    @classmethod
    def load(cls, path: str | Path) -> "ConductorGame":
        return cls.from_dict(json.loads(Path(path).read_text()))
