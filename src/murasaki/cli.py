"""Murasaki's command-line interface."""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from pathlib import Path

from .provider import ProviderError
from .server import build_engine

VERSION = "1.0.0"


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="murasaki",
        description="Run the Murasaki specialist engineering team from your terminal.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {VERSION}")
    commands = parser.add_subparsers(dest="command")

    run = commands.add_parser("run", help="Run or resume a coding workflow")
    run.add_argument("task", nargs="+", help="Task to execute")
    run.add_argument("--parallel", type=int, help="Maximum concurrent specialist tasks")
    run.add_argument("--session-id", help="Resume a saved workflow checkpoint")
    run.add_argument("--workspace", type=Path, help="Project directory to work in")

    agents = commands.add_parser("agents", help="List or inspect specialist agents")
    agent_commands = agents.add_subparsers(dest="agent_command")
    agent_commands.add_parser("list", help="List all registered specialists")
    show = agent_commands.add_parser("show", help="Show a specialist's full role prompt")
    show.add_argument("agent_id", help="Specialist ID")

    commands.add_parser("tui", help="Open the reference-inspired terminal interface")
    commands.add_parser("mcp", help="Start the optional MCP server")
    return parser


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")

    parser = _build_parser()
    args = parser.parse_args()

    if args.command is None or args.command == "tui":
        from .tui import main as launch_tui
        launch_tui()
        return 0

    if args.command == "mcp":
        from .server import main as serve
        serve()
        return 0

    if args.command == "agents":
        try:
            _, registry = build_engine()
            if args.agent_command == "show":
                print(registry.get(args.agent_id).prompt)
            else:
                print("\n".join(f"{agent.id}: {agent.name}" for agent in registry.all()))
            return 0
        except (ProviderError, KeyError, OSError) as exc:
            print(f"Cannot inspect Murasaki agents: {exc}", file=sys.stderr)
            return 2

    if args.command == "run":
        if args.workspace is not None:
            os.environ["MURASAKI_WORKSPACE"] = str(args.workspace.expanduser().resolve())
        try:
            engine, _ = build_engine()
            result = asyncio.run(engine.run(" ".join(args.task), args.parallel, args.session_id))
        except ProviderError as exc:
            print(f"Cannot run Murasaki workflow: {exc}", file=sys.stderr)
            return 2
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0

    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
