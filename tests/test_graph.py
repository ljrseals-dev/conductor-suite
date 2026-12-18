from conductor.graph.base import Graph
from conductor.graph.logic import LogicGraph
from conductor.graph.level import LevelGraph


def test_base_graph_reachability():
    g = Graph()
    g.add_edge("a", "b"); g.add_edge("b", "c")
    assert g.reachable("a", "c")
    assert not g.reachable("c", "a")


def test_cycles():
    g = Graph()
    g.add_edge("a", "b"); g.add_edge("b", "c"); g.add_edge("c", "a")
    cycles = g.cycles()
    assert len(cycles) >= 1
    assert not g.is_dag()


def test_logic_valid():
    fsm = LogicGraph()
    fsm.add_state("idle", initial=True)
    fsm.add_state("run")
    fsm.add_transition("idle", "run", event="press_right")
    fsm.add_transition("run", "idle", event="release")
    assert fsm.is_valid_fsm() == []


def test_logic_invalid():
    fsm = LogicGraph()
    fsm.add_state("idle", initial=True)
    fsm.add_state("orphan")
    issues = fsm.is_valid_fsm()
    assert any("unreachable" in i for i in issues)


def test_level_playable():
    level = LevelGraph()
    level.add_room("start"); level.add_room("goal")
    level.add_passage("start", "goal")
    assert level.playable("start", "goal") == []


def test_level_unplayable():
    level = LevelGraph()
    level.add_room("start"); level.add_room("goal")
    issues = level.playable("start", "goal")
    assert any("not reachable" in i for i in issues)
