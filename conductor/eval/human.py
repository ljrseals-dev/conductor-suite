"""Tier-3 evaluation: the human loop."""
from __future__ import annotations
from pathlib import Path
from dataclasses import dataclass
import json
from datetime import datetime, timezone


@dataclass
class HumanReview:
    playable: int        # 1-5
    coherent: int        # 1-5
    interesting: int     # 1-5
    reviewer: str = "self"
    notes: str = ""

    def to_dict(self) -> dict:
        return self.__dict__ | {
            "recorded_at": datetime.now(timezone.utc).isoformat()
        }


def record(game_id: str, review: HumanReview,
           out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"human_{game_id}.json"
    path.write_text(json.dumps(review.to_dict(), indent=2))
    return path
