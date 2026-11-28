from __future__ import annotations

import json
from types import SimpleNamespace

from murasaki import cli


def test_no_arguments_launches_tui(monkeypatch):
    calls = []
    from murasaki import tui
    monkeypatch.setattr(tui.MurasakiTUI, "run", lambda self: calls.append("launched"))
    monkeypatch.setattr("sys.argv", ["murasaki"])
    assert cli.main() == 0
    assert calls == ["launched"]


def test_version(monkeypatch, capsys):
    monkeypatch.setattr("sys.argv", ["murasaki", "--version"])
    try:
        cli.main()
    except SystemExit as exc:
        assert exc.code == 0
    assert "murasaki 1.0.0" in capsys.readouterr().out.lower()


def test_agents_list_prints_registered_specialists(monkeypatch, capsys):
    registry = SimpleNamespace(all=lambda: [SimpleNamespace(id="backend_engineer", name="Backend Engineer")])
    monkeypatch.setattr(cli, "build_engine", lambda: (None, registry))
    monkeypatch.setattr("sys.argv", ["murasaki", "agents", "list"])
    assert cli.main() == 0
    assert "backend_engineer: Backend Engineer" in capsys.readouterr().out


def test_agents_show_prints_full_role_prompt(monkeypatch, capsys):
    registry = SimpleNamespace(get=lambda agent_id: SimpleNamespace(prompt=f"Prompt for {agent_id}"))
    monkeypatch.setattr(cli, "build_engine", lambda: (None, registry))
    monkeypatch.setattr("sys.argv", ["murasaki", "agents", "show", "security_engineer"])
    assert cli.main() == 0
    assert "Prompt for security_engineer" in capsys.readouterr().out


def test_run_passes_task_and_session(monkeypatch, capsys):
    calls = []
    class Engine:
        async def run(self, task, parallel, session_id):
            calls.append((task, parallel, session_id))
            return {"status": "NOT_VERIFIED"}

    monkeypatch.setattr(cli, "build_engine", lambda: (Engine(), None))
    monkeypatch.setattr("sys.argv", ["murasaki", "run", "continue", "the", "task", "--parallel", "3", "--session-id", "session-1"])
    assert cli.main() == 0
    assert calls == [("continue the task", 3, "session-1")]
    assert json.loads(capsys.readouterr().out)["status"] == "NOT_VERIFIED"


def test_mcp_command_delegates_to_server(monkeypatch):
    calls = []
    monkeypatch.setattr("sys.argv", ["murasaki", "mcp"])
    monkeypatch.setattr("murasaki.server.main", lambda: calls.append("started"))
    assert cli.main() == 0
    assert calls == ["started"]
