from __future__ import annotations
from ..format.game import ConductorGame
from ..format.validate import validate


def run(game: ConductorGame) -> dict:
    return validate(game)
