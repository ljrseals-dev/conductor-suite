"""Tier-2 evaluation: the offline playtest."""
from __future__ import annotations
from ..format.game import ConductorGame
from ..graph.world import WorldModelGraph
from ..tools.world_playground import WorldPlayground


def run(game: ConductorGame, world_model_path: str,
        n_episodes: int = 100) -> dict:
    pw = WorldPlayground(world_model_path)
    g = pw.imagine(n_episodes=n_episodes)
    p = pw.pathologies(g)

    n_progress = sum(
        1 for n, a in g.nodes.items()
        if a.get("progress", 0.0) > 0.3)
    progress_rate = n_progress / max(1, len(g.nodes))

    return {
        "progress_rate": progress_rate,
        "infinite_loops": p["infinite_loops"],
        "dead_ends": p["dead_ends"],
        "max_progress": p["max_progress"],
        "passed": progress_rate > 0.5 and p["infinite_loops"] < 3,
    }
