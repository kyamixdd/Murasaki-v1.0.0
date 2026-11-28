import argparse
import asyncio
import json
import sys

from .provider import ProviderError
from .server import build_engine


def main():
 if hasattr(sys.stdout,"reconfigure"):
  sys.stdout.reconfigure(errors="backslashreplace")
 p=argparse.ArgumentParser(prog="murasaki"); sub=p.add_subparsers(dest="cmd",required=True)
 run=sub.add_parser("run"); run.add_argument("task"); run.add_argument("--parallel",type=int); run.add_argument("--session-id",help="Reuse this ID to resume a saved workflow checkpoint")
 sub.add_parser("agents"); sub.add_parser("mcp")
 a=p.parse_args()
 if a.cmd=="mcp":
  from .server import main as serve
  serve()
  return
 try:
  engine,registry=build_engine()
  if a.cmd=="agents": print("\n".join(f"{x.id}: {x.name}" for x in registry.all())); return
  result=asyncio.run(engine.run(a.task,a.parallel,a.session_id))
 except ProviderError as exc:
  print(f"Cannot run Murasaki workflow: {exc}",file=sys.stderr)
  raise SystemExit(2) from exc
 print(json.dumps(result,indent=2,ensure_ascii=False))

if __name__ == "__main__":
 main()
