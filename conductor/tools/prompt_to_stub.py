"""Fast prototype loop: prompt → editable .conductor stub."""
from __future__ import annotations
import hashlib
from ..format.game import ConductorGame
from ..graph.scene import SceneGraph
from ..graph.logic import LogicGraph
from ..graph.level import LevelGraph
from ..graph.provenance import ProvenanceGraph


def prompt_to_stub(prompt: str, seed: int = 0) -> ConductorGame:
    """Always emits editable JSON, never a black-box latent."""
    h = int(hashlib.sha1(f"{prompt}:{seed}".encode()).hexdigest()[:8], 16)
    genre = "platformer" if "platform" in prompt.lower() else "generic"

    game = ConductorGame(name=f"stub_{h:08x}", seed=seed)
    game.win_condition = "reach_goal"
    game.lose_condition = "player_dead"

    # Player FSM (always editable)
    player_logic = LogicGraph()
    player_logic.add_state("idle", initial=True)
    player_logic.add_state("run")
    player_logic.add_state("jump")
    player_logic.add_state("fall")
    player_logic.add_transition("idle", "run", event="press_right")
    player_logic.add_transition("run", "jump", event="press_jump")
    player_logic.add_transition("jump", "fall", event="release")
    player_logic.add_transition("fall", "idle", event="land")
    player_logic.add_transition("idle", "idle", event="press_left")

    game.scene.add_entity(
        "player", tag="player", sprite_ref="sprites/player.png",
        position=(32, 200), logic=player_logic)

    # Level graph (editable)
    game.level.add_room("start", tiles=[[0] * 20 for _ in range(15)])
    game.level.add_room("mid", tiles=[[0] * 20 for _ in range(15)])
    game.level.add_room("goal", tiles=[[0] * 20 for _ in range(15)])
    game.level.add_passage("start", "mid", direction="east")
    game.level.add_passage("mid", "goal", direction="east")

    # Provenance (empty — user fills in)
    game.provenance.add_checkpoint(
        f"stub_{h:08x}", stage="stub", seed=seed, source_ids=[])

    game.palette = ["#000000", "#1a1c2c", "#5d275d",
                    "#b13e53", "#ef7d57", "#ffcd75"]
    game.input_map = {"left": "A", "right": "D", "jump": "Space"}

    return game
