"""The shipping gate: check every checkpoint's provenance before shipping."""
from __future__ import annotations
from pathlib import Path
from typing import Any
import json
import hmac
import hashlib

from ..graph.provenance import ProvenanceGraph


class Auditor:
    def __init__(self, corpus_path: Path, sign_key: bytes | None = None) -> None:
        self.corpus_path = corpus_path
        self.corpus = self._load_corpus()
        self.sign_key = sign_key

    def _load_corpus(self) -> dict[str, dict]:
        import yaml
        data = yaml.safe_load(self.corpus_path.read_text())
        return {s["id"]: s for s in data["sources"]}

    def audit(self, prov: ProvenanceGraph) -> dict[str, Any]:
        """Audit a provenance graph. Returns {shippable, violations, manifest}."""
        for n, attrs in prov.nodes.items():
            if attrs.get("kind") == "source" and n in self.corpus:
                prov.nodes[n]["tier"] = self.corpus[n]["tier"]
                prov.nodes[n]["ship_weights"] = self.corpus[n]["ship_weights"]
        ok, violations = prov.is_shippable()
        return {
            "shippable": ok,
            "violations": violations,
            "sources_checked": [
                n for n, a in prov.nodes.items() if a.get("kind") == "source"
            ],
            "checkpoints_checked": [
                n for n, a in prov.nodes.items() if a.get("kind") == "checkpoint"
            ],
        }

    def audit_game(self, game_path: Path) -> dict[str, Any]:
        """Audit a .conductor file's embedded provenance."""
        data = json.loads(game_path.read_text())
        prov_dict = data.get("provenance", {})
        if not prov_dict:
            return {"shippable": False,
                    "violations": ["game has no embedded provenance"]}
        prov = ProvenanceGraph.from_dict(prov_dict)
        return self.audit(prov)

    def sign_manifest(self, manifest) -> None:
        if self.sign_key:
            manifest.sign(self.sign_key)

    def verify_manifest(self, manifest) -> bool:
        if not self.sign_key:
            return False
        return manifest.verify(self.sign_key)
