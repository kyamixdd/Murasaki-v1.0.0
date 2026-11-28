"""Murasaki CLI entry point."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="murasaki",
        description="Run the Murasaki specialist engineering team.",
    )
    parser.add_argument("--version", action="version", version="%(prog)s 1.0.0")
    commands = parser.add_subparsers(dest="command")

    run = commands.add_parser("run", help="Run a specialist engineering workflow")
    run.add_argument("task", nargs="+")
    run.add_argument("--parallel", type=int)
    run.add_argument("--session-id")
    run.add_argument("--workspace", type=Path)

    agents = commands.add_parser("agents", help="Inspect specialist agents")
    agent_commands = agents.add_subparsers(dest="agent_command")
    agent_commands.add_parser("list")
    show = agent_commands.add_parser("show")
    show.add_argument("agent_id")

    commands.add_parser("config", help="Show effective non-secret configuration")
    session = commands.add_parser("session", help="Inspect saved sessions")
    session.add_argument("action", choices=["list", "show"])
    session.add_argument("session_id", nargs="?")
    verify = commands.add_parser("verify", help="Review verification evidence")
    verify.add_argument("--session-id", required=True)
    commands.add_parser("tui", help="Open the terminal command center")
    commands.add_parser("mcp", help="Start the optional MCP server")
    return parser


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")

    parser = _build_parser()
    args = parser.parse_args()

    if args.command is None or args.command == "tui":
        from ..tui import main as launch_tui

        launch_tui()
        return 0

    if args.command == "mcp":
        from ..server import main as start_server

        start_server()
        return 0

    try:
        if args.command == "run":
            from .commands.run import execute
        elif args.command == "agents":
            from .commands.agents import execute
        elif args.command == "config":
            from .commands.config import execute
        elif args.command == "session":
            from .commands.session import execute
        elif args.command == "verify":
            from .commands.verify import execute
        else:
            parser.print_help()
            return 0
        return execute(args)
    except (OSError, ValueError, KeyError, RuntimeError) as exc:
        print(f"Murasaki: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
