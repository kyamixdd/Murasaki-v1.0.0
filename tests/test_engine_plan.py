import asyncio, json
from pathlib import Path
import pytest
from murasaki.engine import AgentEngine
from murasaki.registry import AgentRegistry
from murasaki.workspace import Workspace

class Provider:
    def __init__(self, payload): self.payload = payload
    def chat(self, messages, tools=None): return {"content": json.dumps(self.payload)}

def engine(tmp_path, payload):
    registry=AgentRegistry(Path(__file__).resolve().parents[1]/"agents")
    return AgentEngine(Provider(payload),registry,Workspace(tmp_path),"Boss prompt")

def sample_plan():
    return {"summary":"test plan","requirements":[{"id":"REQ-001","statement":"feature","acceptance_criteria":["observable behavior"],"verification":"pytest"}],"tasks":[{"id":"T1","agent":"unit_test_engineer","title":"test","description":"test","requirement_ids":["REQ-001"],"acceptance_criteria":["test passes"],"depends_on":[],"files":["tests/test_x.py"],"verification":"pytest"}]}

def test_plan_accepts_complete_requirement_trace(tmp_path):
    e=engine(tmp_path,sample_plan())
    result=asyncio.run(e.plan("implement"))
    assert result["requirements"][0]["id"] == "REQ-001"
    assert e.workspace.requirement_ids == {"REQ-001"}

def test_plan_rejects_dependency_cycle_before_execution(tmp_path):
    plan=sample_plan(); task=plan["tasks"][0]; task["depends_on"]=["T2"]
    plan["tasks"].append({**task,"id":"T2","depends_on":["T1"]})
    with pytest.raises(RuntimeError,match="cycle"):
        asyncio.run(engine(tmp_path,plan).plan("implement"))

def test_task_write_must_use_assigned_requirement(tmp_path):
    e=engine(tmp_path,sample_plan())
    e._active_requirements.set(("REQ-001",))
    with pytest.raises(ValueError,match="assigned requirement"):
        e._tool("workspace_write",{"path":"a.txt","content":"x","requirement_id":"REQ-002"})
