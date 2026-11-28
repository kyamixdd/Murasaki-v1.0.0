from pathlib import Path
from murasaki.registry import AgentRegistry

def test_has_thirty_specialists():
    root=Path(__file__).resolve().parents[1]
    registry=AgentRegistry(root/"agents")
    assert len(registry.all()) == 30
    assert len(set(registry.ids())) == 30
