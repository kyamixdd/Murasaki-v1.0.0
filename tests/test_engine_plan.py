import asyncio
import json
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
    return {"summary":"test plan","requirements":[{"id":"REQ-001","statement":"feature","acceptance_criteria":["observable behavior"],"verification":"pytest"}],"tasks":[
        {"id":"T1","agent":"backend_engineer","title":"implement","description":"implement behavior","requirement_ids":["REQ-001"],"acceptance_criteria":["behavior implemented"],"depends_on":[],"files":["src/feature.py"],"verification":"pytest"},
        {"id":"T2","agent":"unit_test_engineer","title":"test","description":"test implementation","requirement_ids":["REQ-001"],"acceptance_criteria":["test passes"],"depends_on":["T1"],"files":["tests/test_x.py"],"verification":"pytest"},
        {"id":"T3","agent":"code_reviewer","title":"review","description":"review changes","requirement_ids":["REQ-001"],"acceptance_criteria":["review findings reported"],"depends_on":["T1","T2"],"files":[],"verification":"inspect diff"},
        {"id":"T4","agent":"build_release_verifier","title":"final verification","description":"verify evidence","requirement_ids":["REQ-001"],"acceptance_criteria":["all required evidence checked"],"depends_on":["T1","T2","T3"],"files":[],"verification":"independent gate"}
    ]}

def test_plan_accepts_complete_requirement_trace(tmp_path):
    e=engine(tmp_path,sample_plan())
    result=asyncio.run(e.plan("implement"))
    assert result["requirements"][0]["id"] == "REQ-001"
    assert e.workspace.requirement_ids == {"REQ-001"}

def test_plan_rejects_dependency_cycle_before_execution(tmp_path):
    plan=sample_plan(); plan["tasks"][0]["depends_on"]=["T2"]
    with pytest.raises(RuntimeError,match="cycle"):
        asyncio.run(engine(tmp_path,plan).plan("implement"))

def test_plan_rejects_invalid_requirement_id_before_execution(tmp_path):
    plan=sample_plan()
    plan["requirements"][0]["id"]="feature"
    with pytest.raises(RuntimeError,match="unique ID"):
        asyncio.run(engine(tmp_path,plan).plan("implement"))

def test_plan_rejects_tasks_over_configured_limit(tmp_path):
    e=engine(tmp_path,sample_plan())
    e.max_plan_tasks=1
    with pytest.raises(RuntimeError,match="no more than 1"):
        asyncio.run(e.plan("implement"))

def test_plan_rejects_parent_traversal_in_declared_files(tmp_path):
    plan=sample_plan()
    plan["tasks"][0]["files"]=["../outside.py"]
    with pytest.raises(RuntimeError,match="unsafe file path"):
        asyncio.run(engine(tmp_path,plan).plan("implement"))

def test_plan_requires_independent_reviewer(tmp_path):
    plan=sample_plan()
    plan["tasks"]=plan["tasks"][:1]
    with pytest.raises(RuntimeError,match="independent code_reviewer"):
        asyncio.run(engine(tmp_path,plan).plan("implement"))

def test_plan_cannot_schedule_reserved_recovery_specialist(tmp_path):
    plan=sample_plan()
    plan["tasks"][0]["agent"]="recovery_specialist"
    with pytest.raises(RuntimeError,match="reserved for runtime task recovery"):
        asyncio.run(engine(tmp_path,plan).plan("implement"))

def test_reviewer_must_wait_for_code_tasks(tmp_path):
    plan=sample_plan()
    plan["tasks"][2]["depends_on"]=[]
    with pytest.raises(RuntimeError,match="(?i)reviewer task must depend on all code tasks"):
        asyncio.run(engine(tmp_path,plan).plan("implement"))

def test_code_plan_requires_dedicated_test_task(tmp_path):
    plan=sample_plan()
    plan["tasks"].pop(1)
    with pytest.raises(RuntimeError,match="dedicated testing task"):
        asyncio.run(engine(tmp_path,plan).plan("implement"))

def test_task_write_must_use_assigned_requirement(tmp_path):
    e=engine(tmp_path,sample_plan())
    e._active_requirements.set(("REQ-001",))
    with pytest.raises(ValueError,match="assigned requirement"):
        e._tool("workspace_write",{"path":"a.txt","content":"x","requirement_id":"REQ-002"})

def test_task_write_must_use_declared_file(monkeypatch, tmp_path):
    monkeypatch.setenv("MURASAKI_WRITES_ENABLED", "true")
    monkeypatch.setenv("MURASAKI_WRITES_CONSENT", "I_ALLOW_WORKSPACE_WRITES")
    e=engine(tmp_path,sample_plan())
    e._active_requirements.set(("REQ-001",))
    e._active_files.set(("src/assigned.py",))
    with pytest.raises(ValueError,match="declared in this task"):
        e._tool("workspace_write",{"path":"src/unassigned.py","content":"x","requirement_id":"REQ-001"})
    result=e._tool("workspace_write",{"path":"src/assigned.py","content":"x","requirement_id":"REQ-001"})
    assert result["path"].replace("\\","/") == "src/assigned.py"

def test_nonpass_agent_report_is_reassigned_to_recovery_specialist(tmp_path):
    class RecoveryEngine(AgentEngine):
        async def plan(self, task):
            self.workspace.requirement_ids={"REQ-001"}
            return {"summary":"test","requirements":[{"id":"REQ-001"}],"tasks":[{
                "id":"T1","agent":"backend_engineer","title":"implement","description":"feature",
                "requirement_ids":["REQ-001"],"acceptance_criteria":["works"],
                "depends_on":[],"files":["src/feature.py"],"verification":"run tests",
            }]}

        async def execute_task(self, task, prior, *, agent_id=None, recovery_context=None, progress=None):
            assigned_agent=agent_id or task["agent"]
            progress["state"]="reported"
            progress["overall_status"]="BLOCKED" if assigned_agent=="backend_engineer" else "PASS"
            progress["last_report"]=f"OVERALL_STATUS: {progress['overall_status']}"
            self._save_task_progress(progress)
            return {
                "task_id":task["id"],"agent":assigned_agent,
                "status":"agent_reported","overall_status":progress["overall_status"],
                "result":progress["last_report"],"tool_evidence":[],
                "verification":"NOT_INDEPENDENTLY_VERIFIED",
            }

    registry=AgentRegistry(Path(__file__).resolve().parents[1]/"agents")
    e=RecoveryEngine(Provider({}),registry,Workspace(tmp_path),"Boss prompt")
    result=asyncio.run(e.run("implement",session_id="failed-report"))
    assert result["status"] == "awaiting_verification"
    assert result["release_status"] == "NOT_VERIFIED"
    assert result["completed"]["T1"]["recovered"] is True
    assert result["completed"]["T1"]["agent"] == "recovery_specialist"
    assert e.memory.resume("failed-report")["task_progress"]["T1"]["recovery_attempts"] == 1

def test_blocker_stops_dependent_tasks(tmp_path):
    class ErrorEngine(AgentEngine):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.assigned_agents=[]

        async def plan(self, task):
            self.workspace.requirement_ids={"REQ-001"}
            return sample_plan()

        async def execute_task(self, task, prior, *, agent_id=None, recovery_context=None, progress=None):
            self.assigned_agents.append(agent_id or task["agent"])
            raise RuntimeError("blocked")

    registry=AgentRegistry(Path(__file__).resolve().parents[1]/"agents")
    e=ErrorEngine(Provider({}),registry,Workspace(tmp_path),"Boss prompt")
    result=asyncio.run(e.run("implement",session_id="blocked-task"))
    assert result["status"] == "partial"
    assert "T1" in result["failed"]
    assert "T2" in e.memory.resume("blocked-task")["pending"]
    assert e.memory.resume("blocked-task")["task_progress"]["T1"]["recovery_attempts"] == 1
    assert e.assigned_agents == ["backend_engineer", "recovery_specialist"]
    asyncio.run(e.run("implement",session_id="blocked-task"))
    assert e.assigned_agents == ["unit_test_engineer", "recovery_specialist"]

def test_blocker_does_not_stop_independent_ready_work(tmp_path):
    class BranchingEngine(AgentEngine):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.assigned_tasks=[]

        async def plan(self, task):
            self.workspace.requirement_ids={"REQ-001"}
            return {
                "summary":"continue independent branch",
                "requirements":[{"id":"REQ-001"}],
                "tasks":[
                    {"id":"T_FAIL","agent":"backend_engineer","title":"blocked implementation",
                     "description":"fails and is recovered once","requirement_ids":["REQ-001"],
                     "acceptance_criteria":["safe result"],"depends_on":[],"files":["src/fails.py"],
                     "verification":"test"},
                    {"id":"T_BASE","agent":"backend_engineer","title":"independent implementation",
                     "description":"unrelated work","requirement_ids":["REQ-001"],
                     "acceptance_criteria":["works"],"depends_on":[],"files":["src/independent.py"],
                     "verification":"test"},
                    {"id":"T_DEPENDENT","agent":"code_reviewer","title":"final review",
                     "description":"waits for code work","requirement_ids":["REQ-001"],
                     "acceptance_criteria":["reviewed"],"depends_on":["T_FAIL","T_BASE"],
                     "files":[],"verification":"review diff"},
                    {"id":"T_CONTINUE","agent":"documentation_engineer","title":"independent follow-up",
                     "description":"continues after baseline branch","requirement_ids":["REQ-001"],
                     "acceptance_criteria":["documented"],"depends_on":["T_BASE"],
                     "files":["docs/guide.md"],"verification":"inspect docs"},
                ],
            }

        async def execute_task(self, task, prior, *, agent_id=None, recovery_context=None, progress=None):
            assigned_agent=agent_id or task["agent"]
            self.assigned_tasks.append((task["id"],assigned_agent))
            if task["id"]=="T_FAIL":
                raise RuntimeError("blocked implementation")
            progress["state"]="reported"
            progress["overall_status"]="PASS"
            progress["last_report"]="OVERALL_STATUS: PASS"
            self._save_task_progress(progress)
            return {
                "task_id":task["id"],"agent":assigned_agent,"status":"agent_reported",
                "overall_status":"PASS","result":"OVERALL_STATUS: PASS","tool_evidence":[],
                "verification":"NOT_INDEPENDENTLY_VERIFIED",
            }

    registry=AgentRegistry(Path(__file__).resolve().parents[1]/"agents")
    e=BranchingEngine(Provider({}),registry,Workspace(tmp_path),"Boss prompt")
    assert e.stop_on_blocker is False
    result=asyncio.run(e.run("implement",session_id="independent-after-blocker"))

    assert result["status"]=="partial"
    assert "T_FAIL" in result["failed"]
    assert "T_BASE" in result["completed"]
    assert "T_CONTINUE" in result["completed"]
    assert "T_DEPENDENT" in e.memory.resume("independent-after-blocker")["pending"]
    assert ("T_DEPENDENT","code_reviewer") not in e.assigned_tasks


def test_testing_task_must_wait_for_implementation(tmp_path):
    plan=sample_plan()
    plan["tasks"][1]["depends_on"]=[]
    with pytest.raises(RuntimeError,match="Testing task must depend on all implementation tasks"):
        asyncio.run(engine(tmp_path,plan).plan("implement"))


def test_final_verifier_must_be_separate_and_wait_for_every_task(tmp_path):
    plan=sample_plan()
    plan["tasks"][3]["depends_on"]=["T1","T2"]
    with pytest.raises(RuntimeError,match="Final verification task must depend on all preceding tasks"):
        asyncio.run(engine(tmp_path,plan).plan("implement"))


def test_plan_adds_separate_final_verifier_when_legacy_plan_omits_it(tmp_path):
    plan=sample_plan()
    plan["tasks"].pop()
    result=asyncio.run(engine(tmp_path,plan).plan("implement"))
    final=[task for task in result["tasks"] if task["agent"]=="build_release_verifier"]
    assert len(final)==1
    assert final[0]["depends_on"]==["T1","T2","T3"]
    assert final[0]["files"]==[]
