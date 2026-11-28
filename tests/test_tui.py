import asyncio
import json
import sys
from pathlib import Path

from textual.widgets import Button, Static

from murasaki import cli, tui
from murasaki.server import build_engine
from murasaki.tui import MurasakiApp

ROOT = Path(__file__).resolve().parents[1]


class SmokeProvider:
    def chat(self, messages, tools=None, temperature=0.1):
        if "Create a rigorous full-stack delivery plan" in messages[-1]["content"]:
            return {
                "content": json.dumps(
                    {
                        "summary": "TUI workflow smoke test",
                        "requirements": [
                            {
                                "id": "REQ-TUI",
                                "statement": "Run a task from the terminal UI.",
                                "acceptance_criteria": ["The workflow reaches its verification state."],
                                "verification": "The TUI reports the workflow status.",
                            }
                        ],
                        "tasks": [
                            {
                                "id": "implementation",
                                "agent": "documentation_engineer",
                                "title": "Exercise TUI task input",
                                "description": "Complete a harmless UI smoke test.",
                                "requirement_ids": ["REQ-TUI"],
                                "acceptance_criteria": ["Report a PASS status."],
                                "depends_on": [],
                                "files": [],
                                "verification": "The test provider returns a PASS status.",
                            },
                            {
                                "id": "review",
                                "agent": "code_reviewer",
                                "title": "Review TUI smoke test",
                                "description": "Confirm the smoke test completed.",
                                "requirement_ids": ["REQ-TUI"],
                                "acceptance_criteria": ["Report a PASS status."],
                                "depends_on": ["implementation"],
                                "files": [],
                                "verification": "The test provider returns a PASS status.",
                            },
                        ],
                    }
                )
            }
        return {"content": "TUI smoke test passed.\nOVERALL_STATUS: PASS"}


def build_test_app(workspace: Path, monkeypatch, provider=None):
    monkeypatch.setenv("MURASAKI_HOME", str(ROOT))
    monkeypatch.setenv("MURASAKI_WORKSPACE", str(workspace))
    monkeypatch.delenv("MURASAKI_PROVIDER_FACTORY", raising=False)
    engine, registry = build_engine(provider=provider)
    return MurasakiApp(engine, registry)


def test_tui_navigation_and_provider_empty_state(tmp_path, monkeypatch):
    app = build_test_app(tmp_path / "workspace", monkeypatch)

    async def exercise_ui():
        async with app.run_test(size=(110, 32)) as pilot:
            assert app.query_one("#run-task", Button).disabled
            assert "PROVIDER NOT CONFIGURED" in str(
                app.query_one("#provider-status", Static).render()
            )
            await pilot.click("#nav-agents")
            assert app.current_page == "agents"
            assert "ai_engineering_specialist" in str(
                app.query_one("#side-copy", Static).render()
            )
            await pilot.click("#nav-sessions")
            assert app.current_page == "sessions"
            assert "No saved sessions yet" in str(
                app.query_one("#side-copy", Static).render()
            )

    asyncio.run(exercise_ui())


def test_tui_runs_workflow_from_task_composer(tmp_path, monkeypatch):
    app = build_test_app(tmp_path / "workspace", monkeypatch, SmokeProvider())

    async def exercise_ui():
        async with app.run_test(size=(120, 36)) as pilot:
            app.query_one("#task-input").value = "Run a TUI smoke test"
            await pilot.click("#run-task")
            await pilot.pause(0.2)
            assert app.last_result is not None
            assert app.last_result["status"] == "awaiting_verification"
            assert not app.workflow_active

    asyncio.run(exercise_ui())


def test_tui_layout_starts_at_narrow_terminal_sizes(tmp_path, monkeypatch):
    assert "@media (max-width: 84)" in MurasakiApp.CSS
    assert "@media (max-width: 54)" in MurasakiApp.CSS
    async def exercise_ui():
        for size in ((68, 20), (48, 20)):
            app = build_test_app(tmp_path / "workspace", monkeypatch)
            async with app.run_test(size=size):
                assert app.current_page == "overview"

    asyncio.run(exercise_ui())


def test_cli_without_subcommand_opens_the_terminal_workspace(tmp_path, monkeypatch):
    workspace = tmp_path / "project"
    monkeypatch.setenv("MURASAKI_HOME", str(ROOT))
    monkeypatch.setenv("MURASAKI_WORKSPACE", str(workspace))
    monkeypatch.delenv("MURASAKI_PROVIDER_FACTORY", raising=False)
    monkeypatch.setattr(sys, "argv", ["murasaki"])
    launched = {}

    class CapturingApp:
        def __init__(self, engine, registry):
            launched["workspace"] = engine.workspace.root

        def run(self):
            launched["started"] = True

    monkeypatch.setattr(tui, "MurasakiApp", CapturingApp)
    cli.main()

    assert launched == {"workspace": workspace.resolve(), "started": True}
