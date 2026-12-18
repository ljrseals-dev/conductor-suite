"""Turn any instrumented game into an editable FSM graph."""
from __future__ import annotations
import numpy as np
import torch
from pathlib import Path

from ..graph.logic import LogicGraph


def recover_fsm(states: np.ndarray, actions: np.ndarray,
                n_states: int = 8,
                model_path: str | None = None) -> LogicGraph:
    """Cluster transformer hidden states into an FSM.

    If a trained LogicTransformer checkpoint is provided, use its
    hidden states. Otherwise, cluster the raw (state, action) tuples.
    """
    if model_path:
        from models.logic_model import LogicTransformer
        ckpt = torch.load(model_path, map_location="cpu")
        model = LogicTransformer(ckpt["state_dim"], ckpt["action_dim"]).eval()
        model.load_state_dict(ckpt["model"])
        hiddens = []
        with torch.no_grad():
            for s, a in zip(states, actions):
                h = model.encode(
                    torch.tensor(s[None, None], dtype=torch.float32),
                    torch.tensor(a[None, None], dtype=torch.float32))[:, -1]
                hiddens.append(h.squeeze(0).numpy())
        features = np.stack(hiddens)
    else:
        features = np.concatenate([states, actions], axis=-1)

    from sklearn.cluster import KMeans
    labels = KMeans(n_clusters=n_states, n_init=10).fit_predict(features)

    fsm = LogicGraph()
    for i in range(n_states):
        fsm.add_state(f"s{i}", initial=(i == labels[0]))

    transitions: dict[tuple[int, int], int] = {}
    for t in range(len(labels) - 1):
        key = (int(labels[t]), int(labels[t + 1]))
        transitions[key] = transitions.get(key, 0) + 1

    for (u, v), count in transitions.items():
        fsm.add_transition(f"s{u}", f"s{v}",
                           event=f"trans_{count}",
                           count=count)
    return fsm
