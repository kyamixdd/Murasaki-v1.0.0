import argparse
import asyncio
import json
import os
import sys
from pathlib import Path

from .provider import ProviderError
from .server import build_engine


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")

    parser = argparse.ArgumentParser(prog="murasaki")
    subcommands = parser.add_subparsers(dest="command")
    run = subcommands.add_parser("run", help="Run or resume a coding workflow")
    run.add_argument("task")
    run.add_argument("--parallel", type=int)
    run.add_argument(
        "--session-id",
        help="Reuse this ID to resume a saved workflow checkpoint",
    )
    tui = subcommands.add_parser("tui", help="Open the interactive terminal workspace")
    tui.add_argument("--workspace", type=Path, help="Project workspace to open")
    subcommands.add_parser("agents", help="List specialist agents")
    subcommands.add_parser("mcp", help="Start the MCP server")
    args = parser.parse_args()

    if args.command == "mcp":
        from .server import main as serve

        serve()
        return

    try:
        if args.command == "tui" and args.workspace is not None:
            os.environ["MURASAKI_WORKSPACE"] = str(args.workspace.expanduser().resolve())

        engine, registry = build_engine()
        if args.command in {None, "tui"}:
            from .tui import MurasakiApp

            MurasakiApp(engine, registry).run()
            return
        if args.command == "agents":
            print("\n".join(f"{agent.id}: {agent.name}" for agent in registry.all()))
            return

        result = asyncio.run(engine.run(args.task, args.parallel, args.session_id))
    except ProviderError as exc:
        print(f"Cannot run Murasaki workflow: {exc}", file=sys.stderr)
        raise SystemExit(2) from exc

    print(json.dumps(result, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
