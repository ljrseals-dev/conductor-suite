"""Validation: mechanical checks over a .conductor game."""
from __future__ import annotations
from ..graph.queries import playable, provenance_audit
from .game import ConductorGame


def validate(game: ConductorGame) -> dict:
    issues = playable(game.scene, game.level,
                      game.spawn_room, game.goal_room)
    prov = provenance_audit(game.provenance)
    return {
        "syntax_ok": True,
        "playability_issues": issues,
        "playable": len(issues) == 0,
        "provenance": prov,
        "ready_to_ship": len(issues) == 0 and prov["shippable"],
    }
