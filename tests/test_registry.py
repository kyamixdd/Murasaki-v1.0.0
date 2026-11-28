from pathlib import Path

from murasaki.registry import AgentRegistry


def test_registry_discovers_all_specialist_roles():
    root = Path(__file__).resolve().parents[1]
    registry = AgentRegistry(root / "agents")
    ids = registry.ids()
    assert len(ids) >= 33
    assert len(set(ids)) == len(ids)
    assert {"ai_engineering_specialist", "project_structure_maintainer", "recovery_specialist"} <= set(ids)


def test_specialist_prompt_uses_shared_contract_and_compact_role_profile():
    root = Path(__file__).resolve().parents[1]
    registry = AgentRegistry(root / "agents")
    prompt = registry.get("backend_engineer").prompt
    assert "Non-negotiable delivery contract" in prompt
    assert "## Expertise" in prompt
    assert "## Execution protocol" not in prompt
    assert "### Operating sequence" not in prompt


def test_new_specialists_have_distinct_missions():
    root = Path(__file__).resolve().parents[1]
    registry = AgentRegistry(root / "agents")
    expected = {
        "ai_engineering_specialist": "AI/ML",
        "project_structure_maintainer": "repository",
        "recovery_specialist": "interrupted",
    }
    for agent_id, mission_term in expected.items():
        prompt = registry.get(agent_id).prompt
        assert "## Mission" in prompt
        assert mission_term.casefold() in prompt.casefold()
