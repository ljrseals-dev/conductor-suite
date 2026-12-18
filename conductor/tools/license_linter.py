"""CI step: block dirty weights before they leave the machine."""
from __future__ import annotations
from pathlib import Path
import json
import yaml


def lint(checkpoint_dir: Path, corpus_path: Path) -> tuple[bool, list[str]]:
    corpus = {s["id"]: s for s in yaml.safe_load(corpus_path.read_text())["sources"]}
    issues: list[str] = []

    for run_json in checkpoint_dir.glob("*.run.json"):
        run = json.loads(run_json.read_text())
        for sid in run.get("source_ids", []):
            src = corpus.get(sid)
            if not src:
                issues.append(f"{run_json.name}: unknown source '{sid}'")
            elif not src.get("ship_weights", False):
                issues.append(
                    f"{run_json.name}: uses non-shippable source '{sid}' "
                    f"(tier={src.get('tier')})")
    return (len(issues) == 0, issues)


def lint_game(game_path: Path, corpus_path: Path) -> tuple[bool, list[str]]:
    corpus = {s["id"]: s for s in yaml.safe_load(corpus_path.read_text())["sources"]}
    data = json.loads(game_path.read_text())
    issues: list[str] = []
    for ckpt in data.get("provenance", {}).get("nodes", {}).values():
        if ckpt.get("kind") != "checkpoint":
            continue
        for sid in ckpt.get("source_ids", []):
            src = corpus.get(sid)
            if not src or not src.get("ship_weights", False):
                issues.append(
                    f"checkpoint used non-shippable source '{sid}'")
    return (len(issues) == 0, issues)
