"""Offline 'what if' simulator for level design and AI behavior."""
from __future__ import annotations
from pathlib import Path
import torch
from ..graph.world import WorldModelGraph


class WorldPlayground:
    def __init__(self, model_path: str, device: str = "cpu") -> None:
        self.device = torch.device(device)
        from models.world_model import DreamerLite
        ckpt = torch.load(model_path, map_location=self.device)
        self.model = DreamerLite(
            action_dim=ckpt["action_dim"],
            embed_dim=ckpt.get("embed_dim", 256),
            state_dim=ckpt.get("state_dim", 256),
        ).to(self.device).eval()
        self.model.load_state_dict(ckpt["model"])
        self.action_dim = ckpt["action_dim"]

    def imagine(self, n_episodes: int = 10,
                steps: int = 300) -> WorldModelGraph:
        """Roll out the world model and return a graph of reached states."""
        g = WorldModelGraph()
        with torch.no_grad():
            for ep in range(n_episodes):
                state = torch.zeros(1, 256, device=self.device)
                for t in range(steps):
                    action = torch.randint(0, self.action_dim, (1, 1),
                                           device=self.device)
                    state = self.model.gru(
                        torch.cat([torch.zeros_like(state),
                                   action.float()], -1),
                        state)
                    sid = f"e{ep}_t{t}"
                    g.add_state(sid, progress=float(t / steps),
                                is_terminal=(t == steps - 1))
                    if t > 0:
                        g.add_transition(f"e{ep}_t{t-1}", sid,
                                         action=f"a{int(action)}",
                                         reward=0.0)
        return g

    def pathologies(self, g: WorldModelGraph) -> dict:
        return {
            "infinite_loops": len(g.infinite_loops()),
            "dead_ends": len(g.dead_ends()),
            "max_progress": g.max_progress(),
        }
