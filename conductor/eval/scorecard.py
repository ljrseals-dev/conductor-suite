from __future__ import annotations
from pathlib import Path
from typing import Any
import json
from datetime import datetime, timezone

from . import mechanical, imagination, human


def build(game, world_model_path: str | None = None,
          human_review: dict | None = None) -> dict[str, Any]:
    card: dict[str, Any] = {
        "evaluated_at": datetime.now(timezone.utc).isoformat(),
        "game": game.name,
        "tier1_mechanical": mechanical.run(game),
        "tier2_imagination": None,
        "tier3_human": human_review,
    }
    if world_model_path:
        card["tier2_imagination"] = imagination.run(game, world_model_path)
    m = card["tier1_mechanical"]
    h = card["tier3_human"] or {}
    card["shipped"] = (
        m["ready_to_ship"]
        and (card["tier2_imagination"] is None
             or card["tier2_imagination"]["passed"])
        and (not h or (h.get("playable", 0) >= 3
                       and h.get("interesting", 0) >= 3))
    )
    return card


def save(card: dict, path: Path) -> None:
    path.write_text(json.dumps(card, indent=2))
