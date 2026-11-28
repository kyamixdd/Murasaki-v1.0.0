"""Murasaki CLI entry point."""
from __future__ import annotations
import argparse,sys
from pathlib import Path
def _build_parser():
 p=argparse.ArgumentParser(prog="murasaki",description="Run the Murasaki specialist engineering team.")
 p.add_argument("--version",action="version",version="%(prog)s 1.0.0")
 sub=p.add_subparsers(dest="command")
 r=sub.add_parser("run"); r.add_argument("task",nargs="+"); r.add_argument("--parallel",type=int); r.add_argument("--session-id"); r.add_argument("--workspace",type=Path)
 a=sub.add_parser("agents"); ac=a.add_subparsers(dest="agent_command"); ac.add_parser("list"); sh=ac.add_parser("show"); sh.add_argument("agent_id")
 sub.add_parser("config")
 s=sub.add_parser("session"); s.add_argument("action",choices=["list","show"]); s.add_argument("session_id",nargs="?")
 v=sub.add_parser("verify"); v.add_argument("--session-id",required=True)
 sub.add_parser("tui"); sub.add_parser("mcp")
 return p
def main():
 if hasattr(sys.stdout,"reconfigure"): sys.stdout.reconfigure(errors="backslashreplace")
 p=_build_parser(); a=p.parse_args()
 if a.command is None or a.command=="tui":
  from ..tui import main as launch; launch(); return 0
 if a.command=="mcp":
  from ..server import main as serve; serve(); return 0
 try:
  if a.command=="run": from .commands.run import execute
  elif a.command=="agents": from .commands.agents import execute
  elif a.command=="config": from .commands.config import execute
  elif a.command=="session": from .commands.session import execute
  elif a.command=="verify": from .commands.verify import execute
  else: p.print_help(); return 0
  return execute(a)
 except (OSError,ValueError,KeyError,RuntimeError) as e:
  print(f"Murasaki: {e}",file=sys.stderr); return 2
if __name__=="__main__": raise SystemExit(main())
