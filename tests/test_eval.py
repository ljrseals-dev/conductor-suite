from conductor.format.game import ConductorGame
from conductor.eval import mechanical
from conductor.tools import prompt_to_stub


def test_stub_is_playable():
    game = prompt_to_stub.prompt_to_stub("a platformer", seed=0)
    result = mechanical.run(game)
    assert result["playable"]


def test_stub_roundtrip(tmp_path):
    game = prompt_to_stub.prompt_to_stub("a platformer", seed=0)
    path = tmp_path / "game.conductor"
    game.save(path)
    loaded = ConductorGame.load(path)
    assert loaded.name == game.name
    assert len(loaded.scene) == len(game.scene)
    assert len(loaded.level) == len(game.level)
