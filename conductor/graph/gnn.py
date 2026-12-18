"""Graph neural networks over Conductor graphs.

One encoder, adapted per graph type. The encoder produces a graph-level
embedding for similarity / classification; the decoders produce new
graphs (level generation, logic synthesis).
"""
from __future__ import annotations
import torch
import torch.nn as nn
import torch.nn.functional as F

from .base import Graph


def graph_to_tensors(g: Graph,
                     node_feat_dim: int = 8) -> tuple[torch.Tensor, torch.Tensor]:
    """Convert a Graph to (node_features, edge_index)."""
    nodes = list(g.nodes)
    idx = {n: i for i, n in enumerate(nodes)}
    node_feats = torch.zeros(len(nodes), node_feat_dim)
    for i, n in enumerate(nodes):
        a = g.nodes[n]
        node_feats[i, 0] = 1.0  # node exists
        node_feats[i, 1] = float(a.get("priority", 0))
        node_feats[i, 2] = float(a.get("progress", 0))
        node_feats[i, 3] = float(a.get("is_terminal", 0))
        node_feats[i, 4] = float(a.get("initial", 0))
        node_feats[i, 5] = len(a.get("actions", []))
        node_feats[i, 6] = len(g.neighbors(n))
        node_feats[i, 7] = len(g.predecessors(n))
    edges = []
    for (u, v) in g.edges:
        if u in idx and v in idx:
            edges.append([idx[u], idx[v]])
    edge_index = torch.tensor(edges, dtype=torch.long).t().contiguous() \
        if edges else torch.zeros(2, 0, dtype=torch.long)
    return node_feats, edge_index


class GraphEncoder(nn.Module):
    """GraphSAGE-style encoder: node features + neighbor aggregation."""

    def __init__(self, in_dim: int = 8, hidden_dim: int = 64,
                 out_dim: int = 64, n_layers: int = 2) -> None:
        super().__init__()
        self.layers = nn.ModuleList([
            nn.Linear(in_dim if i == 0 else hidden_dim, hidden_dim)
            for i in range(n_layers)
        ])
        self.out = nn.Linear(hidden_dim, out_dim)

    def forward(self, x: torch.Tensor,
                edge_index: torch.Tensor) -> torch.Tensor:
        h = x
        for i, layer in enumerate(self.layers):
            h = layer(h)
            h = F.relu(h)
            if edge_index.numel() > 0:
                src, dst = edge_index
                agg = torch.zeros_like(h)
                agg.index_add_(0, dst, h[src])
                deg = torch.zeros(h.size(0))
                deg.index_add_(0, dst, torch.ones(src.size(0)))
                agg = agg / deg.clamp(min=1).unsqueeze(-1)
                h = h + agg
        h = self.out(h)
        return h.mean(dim=0)  # graph-level embedding

    def embed(self, g: Graph) -> torch.Tensor:
        x, ei = graph_to_tensors(g)
        return self.forward(x, ei)


class LevelGenerator(nn.Module):
    """Graph-to-graph level generator. Condition on a style vector."""

    def __init__(self, style_dim: int, hidden: int = 128,
                 max_rooms: int = 16) -> None:
        super().__init__()
        self.max_rooms = max_rooms
        self.style_proj = nn.Linear(style_dim, hidden)
        self.room_head = nn.Linear(hidden, hidden)
        self.edge_head = nn.Bilinear(hidden, hidden, 1)

    def forward(self, style: torch.Tensor):
        h = F.relu(self.style_proj(style))
        room_embeds = F.relu(self.room_head(h).unsqueeze(0)
                             .expand(self.max_rooms, -1))
        # edges as bilinear scores
        scores = torch.zeros(self.max_rooms, self.max_rooms)
        for i in range(self.max_rooms):
            for j in range(self.max_rooms):
                if i != j:
                    scores[i, j] = self.edge_head(
                        room_embeds[i].unsqueeze(0),
                        room_embeds[j].unsqueeze(0)).squeeze()
        return room_embeds, scores
