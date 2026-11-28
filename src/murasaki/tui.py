"""Murasaki's interactive terminal workspace."""
from __future__ import annotations

from pathlib import Path
from typing import ClassVar

from textual import work
from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.widgets import Button, Footer, Header, Input, RichLog, Static

from .engine import AgentEngine
from .provider import ProviderError
from .registry import AgentRegistry


class MurasakiApp(App[None]):
    """Dark, keyboard-friendly console for browsing and running workflows."""

    TITLE = "Murasaki | Engineering Workspace"
    BINDINGS: ClassVar[list[tuple[str, str, str]]] = [
        ("ctrl+q", "quit", "Quit"),
        ("ctrl+1", "show_overview", "Overview"),
        ("ctrl+2", "show_agents", "Agents"),
        ("ctrl+3", "show_sessions", "Sessions"),
    ]

    CSS = """
    Screen {
        background: #111111;
        color: #e8e6e2;
    }

    Header {
        background: #111111;
        color: #b5b5b5;
    }

    Footer {
        background: #111111;
        color: #858585;
    }

    #frame {
        height: 1fr;
        padding: 0 2;
    }

    #topline {
        height: 3;
        border-bottom: solid #303030;
        align: left middle;
    }

    #brand {
        width: 1fr;
        color: #f0f0f0;
        text-style: bold;
    }

    #workspace-label {
        width: 1fr;
        color: #888888;
        content-align: right middle;
    }

    #provider-status {
        width: auto;
        color: #bdbdbd;
        content-align: right middle;
    }

    #navigation {
        height: 3;
        border-bottom: solid #303030;
        align: left middle;
    }

    #navigation Button {
        min-width: 13;
        height: 3;
        margin-right: 1;
        background: #111111;
        color: #a0a0a0;
        border: none;
    }

    #navigation Button.selected {
        color: #f0f0f0;
        text-style: bold;
        border-bottom: tall #bdbdbd;
    }

    #content-grid {
        height: 1fr;
        margin-top: 1;
    }

    #main-panel, #side-panel {
        min-width: 0;
        height: 1fr;
        border: none;
        background: #111111;
    }

    #main-panel {
        width: 3fr;
        padding: 2 3;
    }

    #side-panel {
        width: 2fr;
        padding: 1 2;
        margin-left: 2;
    }

    .kicker, .section-kicker {
        color: #a6a6a6;
        text-style: bold;
    }

    #hero-title {
        height: 4;
        margin-top: 1;
        color: #f1efeb;
        text-style: bold;
    }

    #hero-copy {
        height: 3;
        color: #a0a0a0;
    }

    #task-label {
        height: 1;
        margin-top: 1;
        color: #c8c8c8;
    }

    #composer {
        height: 3;
        margin-top: 1;
    }

    #task-input {
        width: 1fr;
        height: 3;
        border: tall #3a3a3a;
        background: #141519;
        color: #f0f0f0;
    }

    #task-input:focus {
        border: tall #a6a6a6;
    }

    #run-task {
        width: 18;
        height: 3;
        margin-left: 1;
        background: #dedede;
        color: #111111;
        text-style: bold;
    }

    #run-task:disabled {
        background: #29272e;
        color: #777777;
    }

    #run-status {
        height: 2;
        margin-top: 1;
        color: #a6a6a6;
    }

    #run-output {
        height: 1fr;
        border-top: solid #303030;
        margin-top: 1;
        padding-top: 1;
        color: #d2d2d2;
        background: #141414;
    }

    #side-title {
        height: 2;
        color: #e6e6e6;
        text-style: bold;
    }

    #side-copy {
        height: 1fr;
        color: #a5a5a5;
    }

    #side-foot {
        height: 3;
        border-top: solid #303030;
        padding-top: 1;
        color: #808080;
    }

    .compact #frame {
        padding: 0 1;
    }

    .compact #content-grid {
        layout: vertical;
    }

    .compact #main-panel, .compact #side-panel {
        width: 1fr;
        min-height: 12;
    }

    .compact #side-panel {
        margin-left: 0;
        margin-top: 1;
    }

    .compact #provider-status {
        display: none;
    }

    .compact #hero-title, .compact #hero-copy {
        height: auto;
    }

    .compact #run-task {
        width: 14;
    }

    .narrow #navigation Button {
        min-width: 8;
        width: 1fr;
        margin-right: 0;
    }

    .narrow #main-panel {
        padding: 1 1;
    }

    .narrow #composer {
        height: auto;
        layout: vertical;
    }

    .narrow #task-input, .narrow #run-task {
        width: 1fr;
    }

    .narrow #run-task {
        margin-left: 0;
        margin-top: 1;
    }

    """

    def __init__(self, engine: AgentEngine, registry: AgentRegistry) -> None:
        self._terminal_width = 80
        super().__init__()
        self.engine = engine
        self.registry = registry
        self.workspace: Path = engine.workspace.root
        self.current_page = "overview"
        self.last_result: dict | None = None
        self.workflow_active = False

    def on_resize(self, event) -> None:
        """Apply responsive layout classes using Textual's supported CSS selectors."""
        width = event.size.width
        self.screen.remove_class("compact", "narrow")
        if width <= 84:
            self.screen.add_class("compact")
        if width <= 54:
            self.screen.add_class("narrow")

    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        with Vertical(id="frame"):
            with Horizontal(id="topline"):
                yield Static("M U R A S A K I  /  ENGINEERING DESK", id="brand")
                yield Static(self.workspace.name or str(self.workspace), id="workspace-label")
                provider_status = (
                    "PROVIDER CONFIGURED · NOT PROBED"
                    if self.engine.provider is not None
                    else "PROVIDER NOT CONFIGURED"
                )
                yield Static(provider_status, id="provider-status")
            with Horizontal(id="navigation"):
                yield Button("Overview", id="nav-overview", classes="selected")
                yield Button("Agents", id="nav-agents")
                yield Button("Sessions", id="nav-sessions")
            with Horizontal(id="content-grid"):
                with Vertical(id="main-panel"):
                    yield Static("LONG-RUN SOFTWARE DEVELOPMENT", classes="kicker")
                    yield Static("Build with a team.\nFinish with evidence.", id="hero-title")
                    yield Static(
                        f"One engineering lead. {len(self.registry.all())} specialists. "
                        "A workflow designed to continue through implementation and verification.",
                        id="hero-copy",
                    )
                    yield Static("WHAT WOULD YOU LIKE TO WORK ON?", id="task-label")
                    with Horizontal(id="composer"):
                        yield Input(
                            placeholder="Describe an outcome, feature, or bug...",
                            id="task-input",
                            disabled=self.engine.provider is None,
                        )
                        yield Button(
                            "Start task",
                            id="run-task",
                            disabled=self.engine.provider is None,
                        )
                    initial_status = (
                        "Set MURASAKI_PROVIDER_FACTORY to enable Python CLI workflows."
                        if self.engine.provider is None
                        else "Ready · provider configured; connection is checked when a task runs."
                    )
                    yield Static(initial_status, id="run-status")
                    yield RichLog(id="run-output", markup=False, wrap=True)
                with Vertical(id="side-panel"):
                    yield Static("", id="side-title")
                    with VerticalScroll():
                        yield Static("", id="side-copy", markup=False)
                    yield Static(
                        f"WORKSPACE\n{self.workspace}",
                        id="side-foot",
                        markup=False,
                    )
        yield Footer()

    def on_mount(self) -> None:
        self._refresh_page()
        if self.engine.provider is None:
            self.query_one("#run-output", RichLog).write(
                "The dashboard is available without a provider. Configure a "
                "ChatProvider to run tasks from the Python CLI."
            )

    def _session_ids(self, limit: int = 8) -> list[str]:
        directory = self.engine.memory.checkpoint_dir
        sessions = sorted(
            directory.glob("*.json"),
            key=lambda path: path.stat().st_mtime,
            reverse=True,
        )
        return [path.stem for path in sessions[:limit]]

    def _page_content(self, page: str) -> tuple[str, str]:
        session_ids = self._session_ids()
        if page == "agents":
            return (
                "TEAM DIRECTORY",
                "\n\n".join(f"{agent.id}\n{agent.name}" for agent in self.registry.all()),
            )
        if page == "sessions":
            body = "\n\n".join(session_ids) if session_ids else "No saved sessions yet."
            return "SESSION ARCHIVE", body

        body = (
            "RECENT SESSIONS\n\n"
            + ("\n\n".join(session_ids[:4]) if session_ids else "No saved sessions yet.")
            + f"\n\n\nTEAM\n\nMurasaki Boss + {len(self.registry.all())} specialists"
        )
        return "PROJECT OVERVIEW", body

    def _refresh_page(self) -> None:
        title, content = self._page_content(self.current_page)
        self.query_one("#side-title", Static).update(title)
        self.query_one("#side-copy", Static).update(content)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "run-task":
            self._submit_task()
            return
        if event.button.id and event.button.id.startswith("nav-"):
            page = event.button.id.removeprefix("nav-")
            self.show_page(page)

    def on_input_submitted(self, event: Input.Submitted) -> None:
        if event.input.id == "task-input":
            self._submit_task()

    def _submit_task(self) -> None:
        if self.engine.provider is None:
            self.query_one("#run-status", Static).update(
                "No Python ChatProvider configured. See the provider setup guide."
            )
            return
        task = self.query_one("#task-input", Input).value.strip()
        if not task:
            self.query_one("#run-status", Static).update("Enter a task description first.")
            return
        self._run_task(task)

    def show_page(self, page: str) -> None:
        if page not in {"overview", "agents", "sessions"}:
            return
        self.current_page = page
        for button in self.query("#navigation Button"):
            if button.id == f"nav-{page}":
                button.add_class("selected")
            else:
                button.remove_class("selected")
        self._refresh_page()

    def action_show_overview(self) -> None:
        self.show_page("overview")

    def action_show_agents(self) -> None:
        self.show_page("agents")

    def action_show_sessions(self) -> None:
        self.show_page("sessions")

    @work(exclusive=True, group="workflow")
    async def _run_task(self, task: str) -> None:
        self.workflow_active = True
        self.query_one("#run-task", Button).disabled = True
        self.query_one("#task-input", Input).disabled = True
        self.query_one("#run-status", Static).update("RUNNING · coordinating the Murasaki team...")
        output = self.query_one("#run-output", RichLog)
        output.clear()
        output.write(f"Task\n{task}\n")

        try:
            result = await self.engine.run(task)
        except (ProviderError, OSError, RuntimeError, ValueError) as error:
            self.query_one("#run-status", Static).update("WORKFLOW STOPPED · see details below")
            output.write(f"Error\n{error}")
        else:
            self.last_result = result
            completed = len(result.get("completed", {}))
            failed = len(result.get("failed", {}))
            status = result.get("status", "unknown").upper()
            self.query_one("#run-status", Static).update(
                f"{status} · {completed} completed · {failed} failed · "
                f"release {result.get('release_status', 'NOT_VERIFIED')}"
            )
            output.write(
                f"Summary\n{result.get('summary', 'Workflow finished.')}\n\n"
                f"Session\n{result.get('session_id', 'unknown')}\n\n"
                f"Status\n{status} · verify the reported evidence before treating this as done."
            )
        finally:
            self.workflow_active = False
            self.query_one("#run-task", Button).disabled = False
            self.query_one("#task-input", Input).disabled = False
            self.query_one("#task-input", Input).value = ""
            self._refresh_page()
