import asyncio
import contextvars
import json
import os
import re
import subprocess
import time
import uuid
from pathlib import Path

from ..gui import DesktopGUI, GUIError
from ..memory import ProjectMemory
from ..provider import ChatProvider, ProviderError
from ..registry import AgentRegistry
from ..workspace import Workspace, WorkspaceError

TASK_RECOVERY_ERRORS=(
 ProviderError,TimeoutError,OSError,RuntimeError,ValueError,TypeError,KeyError,
 IndexError,AttributeError,subprocess.SubprocessError,GUIError,WorkspaceError,
)

TOOLS=[
 {"type":"function","function":{"name":"workspace_list","description":"List project files, excluding common generated directories.","parameters":{"type":"object","properties":{"path":{"type":"string"},"limit":{"type":"integer"}},"required":[]}}},
 {"type":"function","function":{"name":"workspace_read","description":"Read a UTF-8 project file. Do not request secrets.","parameters":{"type":"object","properties":{"path":{"type":"string"}},"required":["path"]}}},
 {"type":"function","function":{"name":"workspace_search","description":"Search project text for a literal query.","parameters":{"type":"object","properties":{"query":{"type":"string"}},"required":["query"]}}},
 {"type":"function","function":{"name":"workspace_preview_write","description":"Preview a diff for a task-declared file without changing it. Requires explicit workspace write consent.","parameters":{"type":"object","properties":{"path":{"type":"string"},"content":{"type":"string"},"requirement_id":{"type":"string"}},"required":["path","content","requirement_id"]}}},
 {"type":"function","function":{"name":"workspace_write","description":"Create or update a task-declared file inside the project workspace. Writes require an assigned requirement ID and are recorded in workflow results.","parameters":{"type":"object","properties":{"path":{"type":"string"},"content":{"type":"string"},"requirement_id":{"type":"string"}},"required":["path","content","requirement_id"]}}},
 {"type":"function","function":{"name":"workspace_rollback","description":"Roll back a prior workspace write using its backup ID; refuses if the target changed since the write.","parameters":{"type":"object","properties":{"backup_id":{"type":"string"}},"required":["backup_id"]}}},
 {"type":"function","function":{"name":"run_command","description":"Run one allowlisted test, lint, build, or inspection command without a shell. Requires explicit local command-execution consent.","parameters":{"type":"object","properties":{"command":{"type":"string"}},"required":["command"]}}},
 {"type":"function","function":{"name":"desktop_launch","description":"Launch a specific local application for opt-in GUI testing. Requires local consent environment flags.","parameters":{"type":"object","properties":{"executable":{"type":"string"},"args":{"type":"array","items":{"type":"string"}},"wait_seconds":{"type":"number"}},"required":["executable"]}}},
 {"type":"function","function":{"name":"desktop_action","description":"Perform a consent-gated local GUI action or capture a screenshot. Do not interact with passwords or sensitive data.","parameters":{"type":"object","properties":{"action":{"type":"string","enum":["screenshot","click","type","hotkey","scroll","move","drag","press"]},"x":{"type":"integer"},"y":{"type":"integer"},"clicks":{"type":"integer"},"text":{"type":"string"},"keys":{"type":"array","items":{"type":"string"}},"amount":{"type":"integer"},"path":{"type":"string"},"button":{"type":"string"},"duration":{"type":"number"},"end_x":{"type":"integer"},"end_y":{"type":"integer"},"key":{"type":"string"}},"required":["action"]}}},
 {"type":"function","function":{"name":"memory_remember","description":"Save an explicit durable project note, decision, constraint, bug, or verified finding. Never store secrets or speculative claims as facts.","parameters":{"type":"object","properties":{"content":{"type":"string"},"category":{"type":"string"},"importance":{"type":"integer","minimum":1,"maximum":5},"tags":{"type":"array","items":{"type":"string"}},"source":{"type":"string"}},"required":["content"]}}},
 {"type":"function","function":{"name":"memory_retrieve","description":"Retrieve relevant saved project decisions, constraints, prior findings, and checkpoints by query.","parameters":{"type":"object","properties":{"query":{"type":"string"},"limit":{"type":"integer"}},"required":["query"]}}}
]

class AgentEngine:
 def __init__(self, provider: ChatProvider | None, registry: AgentRegistry, workspace: Workspace, boss_prompt: str, max_rounds=12, max_plan_tasks=20, max_parallel_agents=4, require_independent_review=True, require_tests_for_code_changes=True, stop_on_blocker=False):
  self.provider=provider; self.registry=registry; self.workspace=workspace; self.boss_prompt=boss_prompt; self.max_rounds=max_rounds
  self.max_plan_tasks=max(1,min(int(max_plan_tasks),20)); self.max_parallel_agents=max(1,min(int(max_parallel_agents),8))
  self.require_independent_review=require_independent_review; self.require_tests_for_code_changes=require_tests_for_code_changes
  self.stop_on_blocker=stop_on_blocker
  self._active_requirements=contextvars.ContextVar("agentforge_active_requirements",default=())
  self._active_files=contextvars.ContextVar("agentforge_active_files",default=None)
  self._active_evidence=contextvars.ContextVar("agentforge_active_evidence",default=None)
  self._active_task_progress=contextvars.ContextVar("agentforge_active_task_progress",default=None)
  self._run_checkpoint=None
  self.memory=ProjectMemory(workspace.root)
 def _save_checkpoint(self):
  if self._run_checkpoint is not None:
   self.memory.checkpoint(self._run_checkpoint["session_id"],self._run_checkpoint)
 def _save_task_progress(self, progress):
  if self._run_checkpoint is None:
   return
  progress["updated_at"]=time.time()
  self._run_checkpoint.setdefault("task_progress",{})[progress["task_id"]]=dict(progress)
  self._save_checkpoint()
 @staticmethod
 def _reported_status(result):
  matches=re.findall(r"(?im)^\s*OVERALL_STATUS:\s*(PASS|FAIL|BLOCKED|INCOMPLETE)\s*$",result)
  return matches[-1] if matches else "UNCLASSIFIED"
 @staticmethod
 def _safe_error(error):
  text=str(error)
  text=re.sub(r"(?i)(https?://)[^/\s@]+@",r"\1[REDACTED]@",text)
  text=re.sub(r"(?i)([?&](?:api[_-]?key|token|secret|password)=)[^&\s]+",r"\1[REDACTED]",text)
  text=re.sub(r"(?i)(api[_-]?key|token|secret|password)(\s*[:=]\s*)[^\s,;]+",r"\1\2[REDACTED]",text)
  return re.sub(r"(sk-[A-Za-z0-9_-]{12,}|gh[pousr]_[A-Za-z0-9]{12,}|github_pat_[A-Za-z0-9_]{12,})","[REDACTED_TOKEN]",text)[:2000]
 def _tool(self,name,args):
  if name=="memory_remember": return self.memory.remember(args["content"],args.get("category","note"),args.get("importance",3),args.get("tags"),args.get("source","agent"))
  if name=="memory_retrieve": return self.memory.retrieve(args["query"],args.get("limit",8))
  if name=="workspace_list": return self.workspace.list_files(args.get("path","."),args.get("limit",200))
  if name=="workspace_read": return self.workspace.read_file(args["path"])
  if name=="workspace_search": return self.workspace.search(args["query"])
  if name in {"workspace_write","workspace_preview_write"}:
   if args["requirement_id"] not in self._active_requirements.get(): raise ValueError("Write requirement_id must belong to this task’s assigned requirement_ids")
   allowed_files=self._active_files.get()
   if allowed_files is not None:
    target=os.path.normcase(self.workspace._path(args["path"]).relative_to(self.workspace.root).as_posix())
    declared={
     os.path.normcase(self.workspace._path(path).relative_to(self.workspace.root).as_posix())
     for path in allowed_files
    }
    if target not in declared:
     raise ValueError("Write path must be declared in this task's files")
   method=self.workspace.preview_write if name=="workspace_preview_write" else self.workspace.write_file
   return method(args["path"],args["content"],args["requirement_id"])
  if name=="workspace_rollback": return self.workspace.rollback_write(args["backup_id"])
  if name=="run_command": return self.workspace.run_command(args["command"])
  if name=="desktop_launch": return DesktopGUI(self.workspace).launch(args["executable"],args.get("args"),args.get("wait_seconds",2))
  if name=="desktop_action":
   action=args.pop("action"); return DesktopGUI(self.workspace).action(action,**args)
  raise ValueError("Tool not registered")
 async def _chat(self, messages, use_tools=True, toolset=None):
  if self.provider is None:
   raise ProviderError(
    "No Python chat provider is configured. In VS Code, use the Murasaki Boss custom agent "
    "with the model selected in the IDE, or inject a ChatProvider through MURASAKI_PROVIDER_FACTORY."
   )
  active_tools=toolset if toolset is not None else TOOLS
  for _ in range(self.max_rounds):
   msg=await asyncio.to_thread(self.provider.chat,messages,active_tools if use_tools else None)
   calls=msg.get("tool_calls") or []
   if not calls: return msg.get("content") or "No response content."
   messages.append(msg)
   for call in calls:
    fn=call.get("function",{}); name=fn.get("name"); call_id=call.get("id")
    try:
     args=json.loads(fn.get("arguments") or "{}")
     result=self._tool(name,args)
    except (json.JSONDecodeError, KeyError, TypeError, ValueError, OSError, subprocess.SubprocessError, GUIError, ProviderError, WorkspaceError) as exc: result={"error":str(exc)}
    evidence=self._active_evidence.get()
    if evidence is not None:
     safe_result=result if isinstance(result,dict) else {"result":str(result)}
     safe_result={k:v for k,v in safe_result.items() if k!="_image_data_url"}
     serialized=json.dumps(safe_result,ensure_ascii=False)
     serialized=re.sub(r"(?i)(api[_-]?key|token|secret|password)(\s*[:=]\s*)[^\s,;]+",r"\1\2[REDACTED]",serialized)
     serialized=re.sub(r"(sk-[A-Za-z0-9_-]{12,}|gh[pousr]_[A-Za-z0-9]{12,}|github_pat_[A-Za-z0-9_]{12,})","[REDACTED_TOKEN]",serialized)
     evidence.append({"tool":name,"result":serialized[:6000]})
     progress=self._active_task_progress.get()
     if progress is not None:
      progress["last_tool"]=name
      progress["tool_calls"]=progress.get("tool_calls",0)+1
      progress["evidence"]=evidence[-24:]
      self._save_task_progress(progress)
    image_data=result.pop("_image_data_url",None) if isinstance(result,dict) else None
    if image_data:
     tool_content=[{"type":"text","text":json.dumps(result,ensure_ascii=False)[:30000]},{"type":"image_url","image_url":{"url":image_data}}]
    else: tool_content=json.dumps(result,ensure_ascii=False)[:30000]
    messages.append({"role":"tool","tool_call_id":call_id,"content":tool_content})
  return "Stopped: tool-round limit reached. Report partial status; do not claim completion."
 async def plan(self, task):
  agentlist=[{"id":a.id,"name":a.name} for a in self.registry.all()]
  prompt=f"Create a rigorous full-stack delivery plan for: {task}\nRegistered specialists: {json.dumps(agentlist)}\nClassify the requested outcome. If the user explicitly asks for analysis, review, or planning only, keep that scope. If they ask to build, change, fix, improve, or continue a project, analysis and planning are preparation: include implementation, verification, and repair work as needed; do not make an opinion or plan the terminal deliverable. Every test task must depend on the implementation tasks it tests. Independent review must depend on all implementation and test tasks it reviews. Include exactly one build_release_verifier task as a separate final gate, depending on every preceding task and producing an evidence checklist; it must not be merged into implementation or review. Continue independent branches when another task is blocked. Return ONLY JSON with summary, requirements and tasks. Each requirement needs id, statement, acceptance_criteria (measurable), verification. Each task needs id, registered agent, title, description, requirement_ids, acceptance_criteria (non-empty), depends_on, files, verification. Maximum {self.max_plan_tasks} tasks. Include baseline, implementation, tests, independent review and final verifier as relevant. Keep overlapping file edits sequential. Declare every file a task may change using exact workspace-relative paths; tasks with no declared files must not write files. Use ai_engineering_specialist for AI/ML application work and project_structure_maintainer for repository structure work when relevant. Do not assign recovery_specialist in the plan; runtime reserves it for failed or interrupted task recovery. Distinguish UI/browser/desktop validation. Do not claim completion in plan."
  messages=[{"role":"system","content":self.boss_prompt+"\nInspect baseline with tools before planning. Do not modify files during planning."},{"role":"user","content":prompt}]
  raw=await self._chat(messages,toolset=TOOLS[:3])
  try: data=json.loads(raw[raw.find('{'):raw.rfind('}')+1])
  except Exception as exc: raise RuntimeError(f"Boss planning response was not valid JSON: {raw[:1000]}") from exc
  tasks=data.get("tasks",[])
  if not isinstance(tasks,list) or len(tasks)>self.max_plan_tasks:
   raise RuntimeError(f"Plan must contain no more than {self.max_plan_tasks} tasks")
  ids=set()
  requirements=data.get("requirements",[])
  if not requirements: raise RuntimeError("Plan must include a requirements ledger with measurable acceptance criteria")
  reqids=set()
  for req in requirements:
   rid=req.get("id")
   if not isinstance(rid,str) or not re.fullmatch(r"REQ-[A-Z0-9-]{2,32}",rid) or rid in reqids or not req.get("acceptance_criteria") or not req.get("verification"):
    raise RuntimeError("Every requirement needs a unique ID, acceptance criteria, and verification method")
   reqids.add(rid)
  if not tasks: raise RuntimeError("Plan must contain at least one actionable task")
  # Ensure the graph always ends in an explicit verifier even when an older
  # provider prompt omits it. The verifier is still a separate scheduled task.
  if not any(t.get("agent")=="build_release_verifier" for t in tasks):
   if len(tasks)>=self.max_plan_tasks:
    raise RuntimeError("Plan must reserve one task slot for final verification")
   final_id="T-FINAL-VERIFY"
   used_ids={t.get("id") for t in tasks}
   suffix=1
   while final_id in used_ids:
    suffix+=1
    final_id=f"T-FINAL-VERIFY-{suffix}"
   tasks.append({
    "id":final_id,"agent":"build_release_verifier",
    "title":"Independent final verification gate",
    "description":"Review completed task outputs, required test results, review findings, acceptance criteria, and recorded evidence. Report PASS only when each required gate is supported by concrete evidence; otherwise report FAIL or BLOCKED.",
    "requirement_ids":sorted(reqids),
    "acceptance_criteria":["Every requirement and mandatory quality gate is checked against recorded evidence","Release readiness remains NOT_VERIFIED when evidence is missing or any required gate fails"],
    "depends_on":[t["id"] for t in tasks],
    "files":[],"verification":"Inspect workflow evidence and verify each required gate independently",
   })
   data["tasks"]=tasks
  mapped=set()
  for t in tasks:
   if t.get("agent") not in self.registry.ids(): raise RuntimeError("Plan used an unregistered agent")
   if t.get("agent")=="recovery_specialist": raise RuntimeError("recovery_specialist is reserved for runtime task recovery")
   if not t.get("id") or t["id"] in ids: raise RuntimeError("Invalid/duplicate task id")
   if not t.get("acceptance_criteria") or not t.get("requirement_ids") or not t.get("verification"):
    raise RuntimeError(f"Task {t.get('id')} lacks criteria, requirement mapping, or verification")
   files=t.get("files",[])
   if not isinstance(files,list) or any(not isinstance(path,str) or not path.strip() for path in files):
    raise RuntimeError(f"Task {t['id']} files must be a list of workspace-relative paths")
   if any(Path(path).is_absolute() or ".." in Path(path).parts for path in files):
    raise RuntimeError(f"Task {t['id']} contains an unsafe file path")
   if any(r not in reqids for r in t.get("requirement_ids",[])): raise RuntimeError("Task references unknown requirement")
   mapped.update(t.get("requirement_ids",[]))
   ids.add(t["id"])
  reviewer_tasks=[t for t in tasks if t["agent"]=="code_reviewer"]
  if self.require_independent_review and not reviewer_tasks:
   raise RuntimeError("Plan must include an independent code_reviewer task")
  code_suffixes={".py",".pyi",".js",".jsx",".ts",".tsx",".java",".go",".rs",".c",".h",".cpp",".cs",".php",".rb",".swift",".kt",".sql",".html",".css"}
  has_code_changes=any(Path(f).suffix.lower() in code_suffixes for t in tasks for f in t.get("files",[]))
  test_agents={"unit_test_engineer","integration_test_engineer","e2e_test_engineer","qa_analyst","test_architect"}
  test_tasks=[t for t in tasks if t["agent"] in test_agents]
  if self.require_tests_for_code_changes and has_code_changes and not test_tasks:
   raise RuntimeError("Code-change plan must include a dedicated testing task")
  code_tasks=[t for t in tasks if any(Path(f).suffix.lower() in code_suffixes for f in t.get("files",[])) and t["agent"] not in test_agents]
  for test_task in test_tasks:
   missing=[t["id"] for t in code_tasks if t["id"]!=test_task["id"] and t["id"] not in test_task.get("depends_on",[])]
   if code_tasks and missing:
    raise RuntimeError(f"Testing task must depend on all implementation tasks: {', '.join(missing)}")
  reviewed_tasks=code_tasks+test_tasks
  for reviewer in reviewer_tasks:
   missing=[t["id"] for t in reviewed_tasks if t["id"]!=reviewer["id"] and t["id"] not in reviewer.get("depends_on",[])]
   if missing: raise RuntimeError(f"Reviewer task must depend on all code tasks: {', '.join(missing)}")
  final_tasks=[t for t in tasks if t["agent"]=="build_release_verifier"]
  if len(final_tasks)>1: raise RuntimeError("Plan must contain exactly one separate final verification task")
  if self.require_independent_review and not final_tasks:
   raise RuntimeError("Plan must include a separate build_release_verifier final verification task")
  for final_task in final_tasks:
   missing=[t["id"] for t in tasks if t["id"]!=final_task["id"] and t["id"] not in final_task.get("depends_on",[])]
   if missing: raise RuntimeError(f"Final verification task must depend on all preceding tasks: {', '.join(missing)}")
  if mapped != reqids: raise RuntimeError("Every requirement must be mapped to at least one task")
  for t in tasks:
   if any(dep not in ids or dep==t["id"] for dep in t.get("depends_on",[])): raise RuntimeError("Plan has invalid dependency")
  # Reject cycles before any execution.
  graph={t["id"]:set(t.get("depends_on",[])) for t in tasks}; visited=set(); active=set()
  def visit(node):
   if node in active: raise RuntimeError("Plan contains a dependency cycle")
   if node in visited: return
   active.add(node)
   for dep in graph[node]: visit(dep)
   active.remove(node); visited.add(node)
  for node in graph: visit(node)
  self.workspace.requirement_ids=reqids
  return data
 async def execute_task(self, task, prior, *, agent_id=None, recovery_context=None, progress=None):
  agent_id=agent_id or task["agent"]
  agent=self.registry.get(agent_id)
  progress=progress or {
   "task_id":task["id"],"original_agent":task["agent"],"assigned_agent":agent_id,
   "recovery_attempts":0,"tool_calls":0,"evidence":[],
  }
  progress["assigned_agent"]=agent_id
  progress["state"]="running"
  self._save_task_progress(progress)
  relevant=self.memory.retrieve(task.get("title","")+" "+task.get("description",""),limit=8)
  context=json.dumps({
   "task":task,
   "previous_results":prior,
   "relevant_project_memory":relevant,
   "recovery_handoff":recovery_context,
   "required_write_mapping":"Every workspace_preview_write and workspace_write must include a requirement_id from this task's requirement_ids. Preview diffs before writing; do not write unless workspace write consent is enabled.",
  },ensure_ascii=False)[:40000]
  messages=[{"role":"system","content":agent.prompt+"\nRead agents/ENGINEERING_CONSTITUTION.md. Understand the assigned project area before changing it. For implementation work, do not stop at analysis or recommendations: perform the assigned change and verification, repairing in-scope failures where possible. Do not wait for unsolicited opinions or approval between safe steps. Only edit files relevant to the task and map edits to requirement IDs. Before each workspace_write, call workspace_preview_write and inspect its diff; workspace writes require explicit local consent. Execute the specified verification. Do not claim a test passed unless tool output proves it. End with exactly one line: OVERALL_STATUS: PASS, FAIL, BLOCKED, or INCOMPLETE. Use PASS only when all assigned criteria have supporting evidence; otherwise report the truthful non-pass status."},{"role":"user","content":context}]
  token=self._active_requirements.set(tuple(task.get("requirement_ids",[])))
  files_token=self._active_files.set(tuple(task.get("files",[])))
  evidence=progress.get("evidence",[])
  evidence_token=self._active_evidence.set(evidence)
  progress_token=self._active_task_progress.set(progress)
  try:
   result=await self._chat(messages)
  except asyncio.CancelledError:
   progress["state"]="interrupted"
   progress["last_error"]="Task execution was cancelled."
   self._save_task_progress(progress)
   raise
  except TASK_RECOVERY_ERRORS as exc:
   progress["state"]="failed"
   progress["last_error"]=self._safe_error(exc)
   self._save_task_progress(progress)
   raise
  finally:
   self._active_requirements.reset(token)
   self._active_files.reset(files_token)
   self._active_evidence.reset(evidence_token)
   self._active_task_progress.reset(progress_token)
  overall_status=self._reported_status(result)
  progress["state"]="reported"
  progress["overall_status"]=overall_status
  progress["last_report"]=result[:12000]
  progress["evidence"]=evidence[-24:]
  self._save_task_progress(progress)
  return {
   "task_id":task["id"],"agent":agent_id,"status":"agent_reported",
   "overall_status":overall_status,"result":result,"tool_evidence":evidence[-24:],
   "verification":"NOT_INDEPENDENTLY_VERIFIED",
  }
 async def _recover_task(self, task, prior, progress, reason):
  recovery_agent="recovery_specialist"
  attempts=int(progress.get("recovery_attempts",0))
  continuing_recovery=progress.get("assigned_agent")==recovery_agent and progress.get("state")=="running"
  if continuing_recovery:
   reason=progress.get("recovery_reason",reason)
  elif attempts>=1:
   progress["state"]="blocked"
   progress["last_error"]=self._safe_error(reason)
   self._save_task_progress(progress)
   return {
    "task_id":task["id"],"status":"recovery_failed",
    "error":"Recovery attempt limit reached; task remains blocked.",
    "recovery_attempts":attempts,
   }
  else:
   attempts+=1
   progress=dict(progress)
   progress.update({
    "original_agent":progress.get("original_agent",task["agent"]),
    "assigned_agent":recovery_agent,
    "recovery_attempts":attempts,
    "state":"running",
    "recovery_reason":self._safe_error(reason),
   })
   self._save_task_progress(progress)
  handoff={
   "original_agent":progress.get("original_agent",task["agent"]),
   "failure_or_interruption":self._safe_error(reason),
   "recovery_attempt":attempts,
   "recovery_attempt_limit":1,
   "last_known_progress":{
    "state":progress.get("state"),
    "last_tool":progress.get("last_tool"),
    "tool_calls":progress.get("tool_calls",0),
    "tool_evidence":progress.get("evidence",[])[-24:],
    "last_report":progress.get("last_report"),
   },
   "instructions":"Inspect the current workspace and diff before continuing. Preserve partial work, continue only this original task, rerun its verification, and stop as BLOCKED if safe progress requires missing permission or external input.",
  }
  try:
   result=await self.execute_task(
    task,prior,agent_id=recovery_agent,recovery_context=handoff,progress=progress,
   )
  except asyncio.CancelledError:
   raise
  except TASK_RECOVERY_ERRORS as exc:
   progress["state"]="blocked"
   progress["recovery_error"]=self._safe_error(exc)
   self._save_task_progress(progress)
   return {
    "task_id":task["id"],"status":"recovery_failed",
    "error":progress["recovery_error"],"recovery_attempts":attempts,
   }
  if result["overall_status"]!="PASS":
   progress["state"]="blocked"
   progress["recovery_error"]=f"Recovery reported {result['overall_status']}."
   self._save_task_progress(progress)
   return {
    "task_id":task["id"],"status":"recovery_failed",
    "error":progress["recovery_error"],"recovery_attempts":attempts,
    "recovery_report":result["result"],
   }
  progress["state"]="completed"
  self._save_task_progress(progress)
  result["recovered"]=True
  result["original_agent"]=progress.get("original_agent",task["agent"])
  result["recovery_attempts"]=attempts
  return result

 async def run(self, task, max_parallel=None, session_id=None):
  session_id=session_id or f"run-{uuid.uuid4().hex}"
  saved=self.memory.resume(session_id)
  if saved and saved.get("status") in {"running","partial","awaiting_verification"}:
   task=saved.get("task",task); plan=saved["plan"]; tasks=plan.get("tasks",[])
   completed=saved.get("completed",{}); failed=dict(saved.get("failed",{}))
   task_progress=saved.get("task_progress",{})
   pending={t["id"]:t for t in tasks if t["id"] not in completed}
  else:
   plan=await self.plan(task); tasks=plan.get("tasks",[]); pending={t["id"]:t for t in tasks}; completed={}; failed={}; task_progress={}
  self._run_checkpoint={
   "session_id":session_id,"task":task,"plan":plan,"pending":list(pending),
   "completed":completed,"failed":failed,"task_progress":task_progress,"status":"running",
  }
  self.memory.remember(f"Workflow started: {task}. Session: {session_id}. Plan summary: {plan.get('summary','')}",category="workflow",importance=4,tags=["session",session_id],source="boss")
  self._save_checkpoint()
  parallelism=max(1,min(max_parallel or self.max_parallel_agents,8))
  semaphore=asyncio.Semaphore(parallelism)
  while pending:
   ready=[t for t in pending.values() if all(d in completed for d in t.get("depends_on",[]))]
   if not ready:
    failed["dependency_graph"]="No runnable tasks; dependency cycle or failed dependency."; break
   batch=[]; claimed=set()
   for t in ready:
    files={
     os.path.normcase(self.workspace._path(path).relative_to(self.workspace.root).as_posix())
     for path in t.get("files",[])
    }
    if not files or files & claimed:
     if not batch: batch=[t]
     break
    batch.append(t); claimed |= files
    if len(batch)>=parallelism: break
   async def worker(t):
    async with semaphore:
     dependencies={d:completed[d] for d in t.get("depends_on",[])}
     existing=task_progress.get(t["id"])
     if existing:
      if existing.get("state") in {"reported","completed"} and existing.get("overall_status")=="PASS":
       result={
        "task_id":t["id"],"agent":existing.get("assigned_agent",t["agent"]),
        "status":"agent_reported","overall_status":"PASS",
        "result":existing.get("last_report","Recovered saved PASS report."),
        "tool_evidence":existing.get("evidence",[]),
        "verification":"NOT_INDEPENDENTLY_VERIFIED",
       }
       if result["agent"]=="recovery_specialist":
        result.update({"recovered":True,"original_agent":existing.get("original_agent",t["agent"])})
       existing["state"]="completed"
       self._save_task_progress(existing)
       return result
      return await self._recover_task(
       t,dependencies,existing,"Resuming an incomplete task from its latest saved checkpoint.",
      )
     progress={
      "task_id":t["id"],"original_agent":t["agent"],"assigned_agent":t["agent"],
      "recovery_attempts":0,"tool_calls":0,"evidence":[],"state":"running",
     }
     self._save_task_progress(progress)
     try:
      result=await self.execute_task(t,dependencies,progress=progress)
     except asyncio.CancelledError:
      raise
     except TASK_RECOVERY_ERRORS as exc:
      return await self._recover_task(
       t,dependencies,progress,f"{type(exc).__name__}: {self._safe_error(exc)}",
      )
     if result["overall_status"]!="PASS":
      return await self._recover_task(
       t,dependencies,progress,
       f"Assigned agent reported {result['overall_status']} or omitted its required overall status.",
      )
     progress["state"]="completed"
     self._save_task_progress(progress)
     return result
   results=await asyncio.gather(*(worker(t) for t in batch),return_exceptions=True)
   for t,r in zip(batch,results):
    pending.pop(t["id"],None)
    if isinstance(r,BaseException):
     failed[t["id"]]=self._safe_error(r)
     progress=task_progress.get(t["id"])
     if progress:
      progress["state"]="blocked"
      progress["last_error"]=self._safe_error(r)
      self._save_task_progress(progress)
    elif r.get("status")=="recovery_failed":
     failed[t["id"]]=r["error"]
    else:
     completed[t["id"]]=r
     failed.pop(t["id"],None)
   self._run_checkpoint.update({
    "pending":list(pending),"completed":completed,"failed":failed,
    "status":"running" if pending else "awaiting_verification",
   })
   self._save_checkpoint()
   if failed and self.stop_on_blocker: break
  result={
   "summary":plan.get("summary",""),"requirements":plan.get("requirements",[]),
   "plan":tasks,"completed":completed,"failed":failed,
   "status":"awaiting_verification" if not pending and not failed else "partial",
   "release_status":"NOT_VERIFIED","session_id":session_id,
   "change_log":self.workspace.change_log,
   "note":"Agent task execution and recovery remain agent-reported, not independent verification. Confirm test, review, and acceptance evidence before treating this workflow as complete; GUI/browser checks may be blocked by local consent or unavailable tooling.",
  }
  self._run_checkpoint.update({
   "pending":list(pending),"completed":completed,"failed":failed,"status":result["status"],
  })
  self._save_checkpoint()
  self.memory.remember(f"Workflow {session_id} ended with status {result['status']}; release status NOT_VERIFIED. Outstanding failures: {json.dumps(failed,ensure_ascii=False)[:2000]}",category="workflow",importance=4,tags=["session",session_id],source="boss")
  return result
