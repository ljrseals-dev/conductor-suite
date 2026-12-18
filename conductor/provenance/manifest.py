"""Signed provenance manifest. One per shipped game or checkpoint."""
from __future__ import annotations
import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


@dataclass
class Manifest:
    version: int = 1
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    checkpoints: list[dict[str, Any]] = field(default_factory=list)
    sources: list[dict[str, Any]] = field(default_factory=list)
    game_hash: str = ""
    seed: int = 0
    signature: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "version": self.version,
            "created_at": self.created_at,
            "checkpoints": self.checkpoints,
            "sources": self.sources,
            "game_hash": self.game_hash,
            "seed": self.seed,
            "signature": self.signature,
        }

    def canonical_bytes(self) -> bytes:
        d = self.to_dict()
        d.pop("signature", None)
        return json.dumps(d, sort_keys=True).encode()

    def sign(self, key: bytes) -> None:
        """HMAC-SHA256 over the canonical bytes. Real builds use Ed25519."""
        import hmac
        self.signature = hmac.new(
            key, self.canonical_bytes(), hashlib.sha256).hexdigest()

    def verify(self, key: bytes) -> bool:
        import hmac
        expected = hmac.new(
            key, self.canonical_bytes(), hashlib.sha256).hexdigest()
        return hmac.compare_digest(self.signature, expected)

    def save(self, path: Path) -> None:
        path.write_text(json.dumps(self.to_dict(), indent=2))

    @classmethod
    def load(cls, path: Path) -> "Manifest":
        d = json.loads(path.read_text())
        return cls(**d)
