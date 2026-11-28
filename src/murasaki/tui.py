"""Reference-inspired monochrome terminal interface for Murasaki."""
from __future__ import annotations

import asyncio
import os
import platform
import sys
from pathlib import Path

from textual.app import App, ComposeResult
from textual.containers import Container, Grid, Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Input, Label, RichLog, Static

from .registry import AgentRegistry
from .server import _resolve_home, build_engine

IVORY = "#f0eddf"
MUTED = "#a8a69e"
BG = "#111112"
PANEL = "#19191a"


class TextEntry(ModalScreen[str | None]):
    CSS = """
    TextEntry { align: center middle; background: #111112 85%; }
    #entry-card { width: 76%; max-width: 84; height: auto; padding: 2 3;
        background: #19191a; border: solid #f0eddf; }
    #entry-label { color: #f0eddf; margin-bottom: 1; }
    #entry-input { border: tall #f0eddf; background: #111112; color: #f0eddf; }
    #entry-help { color: #a8a69e; margin-top: 1; }
    """

    def __init__(self, title: str, placeholder: str = ""):
        super().__init__()
        self.title_text = title
        self.placeholder_text = placeholder

    def compose(self) -> ComposeResult:
        with Vertical(id="entry-card"):
            yield Label(self.title_text, id="entry-label")
            yield Input(placeholder=self.placeholder_text, id="entry-input")
            yield Label("ENTER  CONFIRM     ESC  CANCEL", id="entry-help")

    def on_mount(self) -> None:
        self.query_one(Input).focus()

    def on_input_submitted(self, event: Input.Submitted) -> None:
        self.dismiss(event.value.strip() or None)

    def on_key(self, event) -> None:
        if event.key == "escape":
            self.dismiss(None)


class AgentList(ModalScreen[None]):
    CSS = """
    AgentList { align: center middle; background: #111112 85%; }
    #agent-card { width: 88%; height: 86%; padding: 1 2; background: #19191a;
        border: solid #f0eddf; }
    #agent-heading { color: #f0eddf; text-style: bold; margin-bottom: 1; }
    #agent-scroll { height: 1fr; border: none; }
    #agent-close { width: 18; margin-top: 1; background: #f0eddf; color: #111112; }
    """
    BINDINGS = [("escape", "dismiss", "Close")]

    def __init__(self, agents: list[tuple[str, str]]):
        super().__init__()
        self.agents = agents

    def compose(self) -> ComposeResult:
        with Vertical(id="agent-card"):
            yield Label(f"SPECIALIST INDEX  /  {len(self.agents):02d} REGISTERED", id="agent-heading")
            with Vertical(id="agent-scroll"):
                yield Static("\n".join(f"  {name.upper():<34}  {agent_id}" for agent_id, name in self.agents))
            yield Button("CLOSE  /  ESC", id="agent-close")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        self.dismiss()


class MurasakiTUI(App[None]):
    """Compact, keyboard-first TUI modeled on the supplied industrial references."""

    TITLE = "MURASAKI / ENGINEERING OFFICE"
    SUB_TITLE = "SPECIALIST OPERATIONS TERMINAL"
    CSS = """
    Screen { background: #111112; color: #f0eddf; }
    #frame { width: 100%; height: 100%; padding: 1 3; }
    #masthead { height: 7; }
    #brand-mark { width: 17; height: 6; color: #f0eddf; content-align: left middle; }
    #brand-copy { width: 1fr; height: 6; content-align: left middle; }
    #brand-name { color: #f0eddf; text-style: bold; }
    #brand-sub { color: #a8a69e; }
    #seal { width: 30; height: 6; content-align: center middle; color: #f0eddf; }
    #rule { height: 1; color: #5e5d57; }
    #meta { height: 3; color: #a8a69e; }
    #menu-title { height: 2; color: #f0eddf; text-style: bold; }
    #menu { height: 1fr; grid-size: 2 5; grid-columns: 1fr 1fr; grid-rows: 1fr 1fr 1fr 1fr 1fr;
        column-gap: 2; row-gap: 1; }
    .nav-item { width: 100%; height: 5; background: #111112; color: #bdbbb3;
        border: none; content-align: left middle; padding: 0 2; }
    .nav-item:hover { background: #222223; color: #f0eddf; }
    .nav-item:focus { background: #f0eddf; color: #111112; text-style: bold; }
    #console { height: 9; border: solid #55544f; background: #19191a; color: #d9d6ca; }
    #task-input { height: 3; border: tall #f0eddf; background: #111112; color: #f0eddf; }
    #statusline { height: 3; color: #a8a69e; }
    #bottom { height: 4; }
    #bottom-title { color: #f0eddf; text-style: bold; }
    #bottom-copy { color: #a8a69e; }
    #help { height: 1; color: #77766f; }
    """

    BINDINGS = [
        ("q", "quit", "Quit"),
        ("escape", "quit", "Quit"),
        ("r", "focus_task", "Run task"),
        ("a", "agents", "Agents"),
    ]

    MENU = [
        ("RUN WORKFLOW", "run"),
        ("AGENT INDEX", "agents"),
        ("SEARCH", "search"),
        ("DISCOVER", "discover"),
        ("ML SPECIALISTS", "ml"),
        ("FILTER", "filter"),
        ("E-COMMERCE", "commerce"),
        ("MERGE / REVIEW", "merge"),
        ("PERSONALISATION", "settings"),
        ("ANALYTICS", "analytics"),
    ]

    def __init__(self):
        super().__init__()
        self._selected_action = "run"
        self._agents = self._load_agents()

    @staticmethod
    def _load_agents() -> list[tuple[str, str]]:
        root = _resolve_home()
        return [(agent.id, agent.name) for agent in AgentRegistry(root / "agents").all()]

    def compose(self) -> ComposeResult:
        with Vertical(id="frame"):
            with Horizontal(id="masthead"):
                yield Static("▰━━━\n▰━━━━\n▰━━━━━\n▰━━━━\n▰━━━", id="brand-mark")
                with Vertical(id="brand-copy"):
                    yield Label("MURASAKI", id="brand-name")
                    yield Label("SPECIALIST ENGINEERING OFFICE", id="brand-sub")
                    yield Label("CLI OPERATIONS  /  AUTONOMOUS SYSTEMS", id="brand-sub")
                yield Static("M U R A S A K I\n   ◎\nENGINEERING / R&D", id="seal")
            yield Static("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━", id="rule")
            yield Static("UNITED  /  LOCAL WORKSPACE                              SPECIALIST AGENT NETWORK  /  ACTIVE", id="meta")
            yield Label("INDEX  /  SELECT A SYSTEM", id="menu-title")
            with Grid(id="menu"):
                for index, (label, action) in enumerate(self.MENU):
                    yield Button(f"▦   {label}", id=f"menu-{action}", classes="nav-item")
            yield Static("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━", id="rule")
            yield RichLog(id="console", wrap=True, markup=False)
            yield Input(placeholder="Describe a task for Murasaki Boss, then press ENTER  ...", id="task-input")
            with Horizontal(id="bottom"):
                with Vertical():
                    yield Label("CONTINUOUS  /  ALIVE  /  EVOLVING", id="bottom-title")
                    yield Label("AUTONOMOUS SOFTWARE ENGINEERING TEAM", id="bottom-copy")
                yield Static("SYSTEM READY  ·  58+ SPECIALISTS\nWORKSPACE CONSENT REQUIRED FOR WRITES", id="statusline")
            yield Static("↑ ↓ ← → SELECT     ENTER OPEN     R TASK     A AGENTS     Q EXIT", id="help")

    def on_mount(self) -> None:
        self.query_one("#console", RichLog).write("MURASAKI CORE  /  TERMINAL READY")
        self.query_one("#console", RichLog).write(f"Specialist registry loaded: {len(self._agents)} roles")
        self.query_one("#console", RichLog).write("Select a system or enter a task below.")
        self.query_one("#menu-run", Button).focus()

    def action_focus_task(self) -> None:
        self.query_one("#task-input", Input).focus()

    def action_agents(self) -> None:
        self.push_screen(AgentList(self._agents))

    def on_button_pressed(self, event: Button.Pressed) -> None:
        action = event.button.id.removeprefix("menu-") if event.button.id else ""
        if action:
            self._dispatch(action)

    def on_input_submitted(self, event: Input.Submitted) -> None:
        task = event.value.strip()
        if task:
            event.input.value = ""
            self._start_task(task)

    def _dispatch(self, action: str) -> None:
        if action == "run":
            self.action_focus_task()
        elif action in {"agents", "discover"}:
            self.action_agents()
        elif action == "search":
            self.push_screen(TextEntry("SEARCH SPECIALIST DIRECTORY", "Search agent names or role prompts"), self._search_agents)
        elif action == "filter":
            self.push_screen(TextEntry("FILTER SPECIALISTS", "Keyword: frontend, security, test..."), self._filter_agents)
        elif action in {"ml", "commerce", "merge"}:
            term = {"ml": "AI ML data model", "commerce": "commerce payment product", "merge": "review integration git"}[action]
            self._show_agents_matching(term, action.upper() + " SPECIALISTS")
        elif action == "settings":
            self._show_settings()
        elif action == "analytics":
            self._show_analytics()

    def _search_agents(self, query: str | None) -> None:
        if query:
            self._show_agents_matching(query, "SEARCH RESULTS")

    def _filter_agents(self, query: str | None) -> None:
        if query:
            self._show_agents_matching(query, "FILTERED DIRECTORY")

    def _show_agents_matching(self, query: str, heading: str) -> None:
        terms = [part.lower() for part in query.split()]
        matches = [(agent_id, name) for agent_id, name in self._agents
                   if any(term in agent_id.lower() or term in name.lower() for term in terms)]
        log = self.query_one("#console", RichLog)
        log.write(f"\n{heading}  /  {len(matches)} MATCHES")
        for agent_id, name in matches[:28]:
            log.write(f"  {name}  ·  {agent_id}")
        if not matches:
            log.write("No specialist matched that query.")

    def _show_settings(self) -> None:
        log = self.query_one("#console", RichLog)
        log.write("\nPERSONALISATION / LOCAL CONFIGURATION")
        log.write(f"Workspace: {Path(os.getenv('MURASAKI_WORKSPACE', '.')).expanduser().resolve()}")
        log.write(f"Provider factory: {os.getenv('MURASAKI_PROVIDER_FACTORY', 'not configured')}")
        log.write("Write access is controlled by project configuration and explicit local consent.")

    def _show_analytics(self) -> None:
        log = self.query_one("#console", RichLog)
        log.write("\nSYSTEM ANALYTICS / DIAGNOSTICS")
        log.write(f"Python: {platform.python_version()}  /  Platform: {platform.system()}")
        log.write(f"Specialists: {len(self._agents)}  /  Workspace: {Path.cwd()}")
        log.write(f"Provider: {'configured' if os.getenv('MURASAKI_PROVIDER_FACTORY') else 'not configured'}")

    def _start_task(self, task: str) -> None:
        log = self.query_one("#console", RichLog)
        log.write(f"\nBOSS / TASK RECEIVED  ::  {task}")
        log.write("Starting workflow. Workspace permissions and quality gates remain active.")
        asyncio.create_task(self._run_task(task))

    async def _run_task(self, task: str) -> None:
        log = self.query_one("#console", RichLog)
        try:
            engine, _ = build_engine()
            result = await engine.run(task)
            log.write("WORKFLOW RESULT")
            log.write(str(result))
        except Exception as exc:
            log.write(f"WORKFLOW BLOCKED  /  {type(exc).__name__}: {exc}")


def main() -> None:
    MurasakiTUI().run()


if __name__ == "__main__":
    main()
