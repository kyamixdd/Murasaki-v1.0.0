from __future__ import annotations

import importlib
import json
import sys
from types import SimpleNamespace

from murasaki.cli import main


def test_no_arguments_launches_tui(monkeypatch):
    calls = []
    from murasaki import tui
    monkeypatch.setattr(tui.MurasakiTUI, "run", lambda self: calls.append("launched"))
    monkeypatch.setattr(sys, "argv", ["murasaki"])
    assert main() == 0
    assert calls == ["launched"]


def test_version(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["murasaki", "--version"])
    try:
        main()
    except SystemExit as exc:
        assert exc.code == 0
    assert "murasaki 1.0.0" in capsys.readouterr().out.lower()


def test_agents_list_uses_registry_without_provider(monkeypatch, capsys):
    module = importlib.import_module("murasaki.cli.commands.agents")
    registry = SimpleNamespace(all=lambda: [SimpleNamespace(id="backend_engineer", name="Backend Engineer")])
    monkeypatch.setattr(module, "_resolve_home", lambda: __import__("pathlib").Path("."))
    monkeypatch.setattr(module, "AgentRegistry", lambda path: registry)
    monkeypatch.setattr(sys, "argv", ["murasaki", "agents", "list"])
    assert main() == 0
    assert "backend_engineer" in capsys.readouterr().out


def test_agents_show_prints_full_role_prompt(monkeypatch, capsys):
    module = importlib.import_module("murasaki.cli.commands.agents")
    registry = SimpleNamespace(get=lambda agent_id: SimpleNamespace(prompt=f"Prompt for {agent_id}"))
    monkeypatch.setattr(module, "_resolve_home", lambda: __import__("pathlib").Path("."))
    monkeypatch.setattr(module, "AgentRegistry", lambda path: registry)
    monkeypatch.setattr(sys, "argv", ["murasaki", "agents", "show", "security_engineer"])
    assert main() == 0
    assert "Prompt for security_engineer" in capsys.readouterr().out


def test_run_passes_task_and_session(monkeypatch, capsys):
    module = importlib.import_module("murasaki.cli.commands.run")
    calls = []
    class Engine:
        async def run(self, task, parallel, session_id):
            calls.append((task, parallel, session_id))
            return {"status": "NOT_VERIFIED"}
    monkeypatch.setattr(module, "build_engine", lambda: (Engine(), None))
    monkeypatch.setattr(sys, "argv", ["murasaki", "run", "continue", "the", "task", "--parallel", "3", "--session-id", "session-1"])
    assert main() == 0
    assert calls == [("continue the task", 3, "session-1")]
    assert json.loads(capsys.readouterr().out)["status"] == "NOT_VERIFIED"


def test_mcp_command_delegates_to_server(monkeypatch):
    calls = []
    server = importlib.import_module("murasaki.server")
    monkeypatch.setattr(server, "main", lambda: calls.append("started"))
    monkeypatch.setattr(sys, "argv", ["murasaki", "mcp"])
    assert main() == 0
    assert calls == ["started"]


def test_core_package_exports_engine_and_orchestrator():
    from murasaki.core import AgentEngine, Orchestrator
    assert AgentEngine.__name__ == "AgentEngine"
    assert Orchestrator.__name__ == "Orchestrator"
