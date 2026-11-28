import os
import tomllib
from pathlib import Path

from mcp.server.fastmcp import FastMCP

from .engine import AgentEngine
from .provider import ChatProvider, load_provider
from .registry import AgentRegistry
from .workspace import Workspace


def build_engine(provider: ChatProvider | None = None):
 root=Path(os.getenv("MURASAKI_HOME", Path(__file__).resolve().parents[2])).resolve()
 cfg_path=root/"config/team.toml"
 cfg=tomllib.loads(cfg_path.read_text()) if cfg_path.exists() else {}
 team=cfg.get("team",{})
 quality=cfg.get("quality_gates",{})
 workflow=cfg.get("workflow",{})
 workspace=Workspace(os.getenv("MURASAKI_WORKSPACE",team.get("workspace",".")),team.get("write_enabled",True))
 if provider is None:
  provider=load_provider(os.getenv("MURASAKI_PROVIDER_FACTORY"))
 registry=AgentRegistry(root/"agents")
 boss=(root/"agents/BOSS.md").read_text()
 max_plan_tasks=min(int(team.get("max_plan_tasks",20)),int(quality.get("max_plan_tasks",20)))
 require_review=quality.get("require_independent_review",workflow.get("require_review",True))
 require_tests=quality.get("require_tests_for_code_changes",workflow.get("require_tests_for_code_changes",True))
 engine=AgentEngine(
  provider,registry,workspace,boss,
  max_rounds=team.get("max_tool_rounds_per_agent",12),
  max_plan_tasks=max_plan_tasks,
  max_parallel_agents=team.get("max_parallel_agents",4),
  require_independent_review=require_review,
  require_tests_for_code_changes=require_tests,
  stop_on_blocker=workflow.get("stop_on_blocker",False),
 )
 return engine,registry

mcp=FastMCP("Murasaki")
@mcp.tool()
async def run_coding_team(task: str, max_parallel: int | None = None, session_id: str | None = None) -> dict:
 """Run or resume a coding workflow with one bounded recovery handoff per failed task. Verification is not automatic."""
 engine,_=build_engine(); return await engine.run(task,max_parallel,session_id)
@mcp.tool()
def list_specialist_agents() -> list[dict]:
 """List the 33 registered specialist coding agents and their role descriptions."""
 _,registry=build_engine(); return [{"id":a.id,"name":a.name,"mission":a.prompt.split("## Mission\n",1)[-1].split("\n",1)[0]} for a in registry.all()]
@mcp.tool()
def inspect_workspace(path: str = ".") -> list[str]:
 """List workspace files for project inspection."""
 engine,_=build_engine(); return engine.workspace.list_files(path)

def main(): mcp.run()

if __name__ == "__main__":
 main()
