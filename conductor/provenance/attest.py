"""Training-data attestation.

Answers: who trained what, on which clean sources, with which seed.
"""
from __future__ import annotations
from pathlib import Path
from typing import Any
import json
from datetime import datetime, timezone


def attest(run_json_path: Path, corpus_yaml_path: Path) -> dict[str, Any]:
    run = json.loads(run_json_path.read_text())
    import yaml
    corpus = yaml.safe_load(corpus_yaml_path.read_text())
    by_id = {s["id"]: s for s in corpus["sources"]}

    source_ids = run.get("source_ids", [])
    sources = []
    all_ship = True
    for sid in source_ids:
        s = by_id.get(sid, {})
        ship = bool(s.get("ship_weights", False))
        sources.append({
            "id": sid,
            "tier": s.get("tier", "unknown"),
            "license": s.get("license", "unknown"),
            "ship_weights": ship,
        })
        if not ship:
            all_ship = False

    return {
        "attested_at": datetime.now(timezone.utc).isoformat(),
        "run_id": run.get("run_id", ""),
        "stage": run.get("stage", ""),
        "seed": run.get("seed", 0),
        "git_commit": run.get("git_commit", ""),
        "sources": sources,
        "shippable": all_ship,
        "metrics": run.get("metrics", {}),
    }
