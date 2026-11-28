import os, tomllib
from pathlib import Path
from mcp.server.fastmcp import FastMCP
from .provider import OpenAICompatibleProvider
from .registry import AgentRegistry
from .workspace import Workspace
from .engine import AgentEngine

def build_engine():
 root=Path(os.getenv("MURASAKI_HOME", os.getenv("MURASAKI_HOME", Path(__file__).resolve().parents[2]))).resolve()
 cfg_path=root/"config/team.toml"
 cfg=tomllib.loads(cfg_path.read_text()) if cfg_path.exists() else {}
 team=cfg.get("team",{}); prov=cfg.get("provider",{})
 workspace=Workspace(os.getenv("MURASAKI_WORKSPACE", os.getenv("MURASAKI_WORKSPACE", team.get("workspace","."))),team.get("write_enabled",True))
 provider=OpenAICompatibleProvider(os.getenv("MURASAKI_BASE_URL", os.getenv("MURASAKI_BASE_URL", prov.get("base_url","http://localhost:11434/v1"))),os.getenv("MURASAKI_MODEL", os.getenv("MURASAKI_MODEL", prov.get("model","qwen3.5:9b"))),prov.get("api_key_env","OPENAI_API_KEY"))
 registry=AgentRegistry(root/"agents")
 boss=(root/"agents/BOSS.md").read_text()
 return AgentEngine(provider,registry,workspace,boss,team.get("max_tool_rounds_per_agent",12)),registry

mcp=FastMCP("Murasaki")
@mcp.tool()
async def run_coding_team(task: str, max_parallel: int = 4) -> dict:
 """Delegate a coding task to the Boss Agent and its specialist team. File writes are workspace-bounded; release actions are blocked."""
 engine,_=build_engine(); return await engine.run(task,max_parallel)
@mcp.tool()
def list_specialist_agents() -> list[dict]:
 """List the 30 registered specialist coding agents and their role descriptions."""
 _,registry=build_engine(); return [{"id":a.id,"name":a.name,"mission":a.prompt.split("## Mission\n",1)[-1].split("\n",1)[0]} for a in registry.all()]
@mcp.tool()
def inspect_workspace(path: str = ".") -> list[str]:
 """List workspace files for project inspection."""
 engine,_=build_engine(); return engine.workspace.list_files(path)

def main(): mcp.run()
