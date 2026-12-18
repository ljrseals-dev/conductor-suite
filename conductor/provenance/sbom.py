"""Software-Bill-of-Materials export for a shipped game."""
from __future__ import annotations
from pathlib import Path
from typing import Any
import json
from datetime import datetime, timezone

from ..graph.provenance import ProvenanceGraph


def export_sbom(prov: ProvenanceGraph, out_path: Path) -> dict[str, Any]:
    """Export a CycloneDX-style SBOM for a shipped game."""
    components = []
    for n, a in prov.nodes.items():
        if a.get("kind") == "source":
            components.append({
                "type": "library",
                "name": n,
                "licenses": [{"license": {"id": a.get("license", "unknown")}}],
                "properties": [
                    {"name": "tier", "value": a.get("tier", "unknown")},
                    {"name": "ship_weights",
                     "value": str(a.get("ship_weights", False))},
                ],
            })
        elif a.get("kind") == "checkpoint":
            components.append({
                "type": "ml-model",
                "name": n,
                "properties": [
                    {"name": "stage", "value": a.get("stage", "")},
                    {"name": "seed", "value": str(a.get("seed", 0))},
                    {"name": "trained_on",
                     "value": ",".join(a.get("source_ids", []))},
                ],
            })
    sbom = {
        "bomFormat": "CycloneDX",
        "specVersion": "1.5",
        "version": 1,
        "metadata": {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "tools": [{"name": "conductor-sbom", "version": "0.1.0"}],
        },
        "components": components,
    }
    out_path.write_text(json.dumps(sbom, indent=2))
    return sbom
