import asyncio, json, contextvars, re
from pathlib import Path
from .provider import OpenAICompatibleProvider
from .registry import AgentRegistry
from .workspace import Workspace
from .gui import DesktopGUI
from .memory import ProjectMemory
import time

TOOLS=[
 {"type":"function","function":{"name":"workspace_list","description":"List project files, excluding common generated directories.","parameters":{"type":"object","properties":{"path":{"type":"string"},"limit":{"type":"integer"}},"required":[]}}},
 {"type":"function","function":{"name":"workspace_read","description":"Read a UTF-8 project file. Do not request secrets.","parameters":{"type":"object","properties":{"path":{"type":"string"}},"required":["path"]}}},
 {"type":"function","function":{"name":"workspace_search","description":"Search project text for a literal query.","parameters":{"type":"object","properties":{"query":{"type":"string"}},"required":["query"]}}},
 {"type":"function","function":{"name":"workspace_write","description":"Create or update a file inside the project workspace. Writes are recorded in workflow results.","parameters":{"type":"object","properties":{"path":{"type":"string"},"content":{"type":"string"},"requirement_id":{"type":"string"}},"required":["path","content","requirement_id"]}}},
 {"type":"function","function":{"name":"run_command","description":"Run one allowlisted test, lint, build, or inspection command without a shell. Destructive and release commands are blocked.","parameters":{"type":"object","properties":{"command":{"type":"string"}},"required":["command"]}}},
 {"type":"function","function":{"name":"desktop_launch","description":"Launch a specific local application for opt-in GUI testing. Requires local consent environment flags.","parameters":{"type":"object","properties":{"executable":{"type":"string"},"args":{"type":"array","items":{"type":"string"}},"wait_seconds":{"type":"number"}},"required":["executable"]}}},
 {"type":"function","function":{"name":"desktop_action","description":"Perform a consent-gated local GUI action or capture a screenshot. Do not interact with passwords or sensitive data.","parameters":{"type":"object","properties":{"action":{"type":"string","enum":["screenshot","click","type","hotkey","scroll","move","drag","press"]},"x":{"type":"integer"},"y":{"type":"integer"},"clicks":{"type":"integer"},"text":{"type":"string"},"keys":{"type":"array","items":{"type":"string"}},"amount":{"type":"integer"},"path":{"type":"string"},"button":{"type":"string"},"duration":{"type":"number"},"end_x":{"type":"integer"},"end_y":{"type":"integer"},"key":{"type":"string"}},"required":["action"]}}},
 {"type":"function","function":{"name":"memory_remember","description":"Save an explicit durable project note, decision, constraint, bug, or verified finding. Never store secrets or speculative claims as facts.","parameters":{"type":"object","properties":{"content":{"type":"string"},"category":{"type":"string"},"importance":{"type":"integer","minimum":1,"maximum":5},"tags":{"type":"array","items":{"type":"string"}},"source":{"type":"string"}},"required":["content"]}}},
 {"type":"function","function":{"name":"memory_retrieve","description":"Retrieve relevant saved project decisions, constraints, prior findings, and checkpoints by query.","parameters":{"type":"object","properties":{"query":{"type":"string"},"limit":{"type":"integer"}},"required":["query"]}}}
]

class AgentEngine:
 def __init__(self, provider: OpenAICompatibleProvider, registry: AgentRegistry, workspace: Workspace, boss_prompt: str, max_rounds=12):
  self.provider=provider; self.registry=registry; self.workspace=workspace; self.boss_prompt=boss_prompt; self.max_rounds=max_rounds
  self._active_requirements=contextvars.ContextVar("agentforge_active_requirements",default=())
  self._active_evidence=contextvars.ContextVar("agentforge_active_evidence",default=None)
  self.memory=ProjectMemory(workspace.root)
 def _tool(self,name,args):
  if name=="memory_remember": return self.memory.remember(args["content"],args.get("category","note"),args.get("importance",3),args.get("tags"),args.get("source","agent"))
  if name=="memory_retrieve": return self.memory.retrieve(args["query"],args.get("limit",8))
  if name=="workspace_list": return self.workspace.list_files(args.get("path","."),args.get("limit",200))
  if name=="workspace_read": return self.workspace.read_file(args["path"])
  if name=="workspace_search": return self.workspace.search(args["query"])
  if name=="workspace_write":
   if args["requirement_id"] not in self._active_requirements.get(): raise ValueError("Write requirement_id must belong to this task’s assigned requirement_ids")
   return self.workspace.write_file(args["path"],args["content"],args["requirement_id"])
  if name=="run_command": return self.workspace.run_command(args["command"])
  if name=="desktop_launch": return DesktopGUI(self.workspace).launch(args["executable"],args.get("args"),args.get("wait_seconds",2))
  if name=="desktop_action":
   action=args.pop("action"); return DesktopGUI(self.workspace).action(action,**args)
  raise ValueError("Tool not registered")
 async def _chat(self, messages, use_tools=True, toolset=None):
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
    except Exception as exc: result={"error":str(exc)}
    evidence=self._active_evidence.get()
    if evidence is not None:
     safe_result=result if isinstance(result,dict) else {"result":str(result)}
     safe_result={k:v for k,v in safe_result.items() if k!="_image_data_url"}
     serialized=json.dumps(safe_result,ensure_ascii=False)
     serialized=re.sub(r"(?i)(api[_-]?key|token|secret|password)(\s*[:=]\s*)[^\s,;]+",r"\1\2[REDACTED]",serialized)
     serialized=re.sub(r"(sk-[A-Za-z0-9_-]{12,}|gh[pousr]_[A-Za-z0-9]{12,}|github_pat_[A-Za-z0-9_]{12,})","[REDACTED_TOKEN]",serialized)
     evidence.append({"tool":name,"result":serialized[:6000]})
    image_data=result.pop("_image_data_url",None) if isinstance(result,dict) else None
    if image_data:
     tool_content=[{"type":"text","text":json.dumps(result,ensure_ascii=False)[:30000]},{"type":"image_url","image_url":{"url":image_data}}]
    else: tool_content=json.dumps(result,ensure_ascii=False)[:30000]
    messages.append({"role":"tool","tool_call_id":call_id,"content":tool_content})
  return "Stopped: tool-round limit reached. Report partial status; do not claim completion."
 async def plan(self, task):
  agentlist=[{"id":a.id,"name":a.name} for a in self.registry.all()]
  prompt=f"Create a rigorous full-stack delivery plan for: {task}\nRegistered specialists: {json.dumps(agentlist)}\nReturn ONLY JSON with summary, requirements and tasks. Each requirement needs id, statement, acceptance_criteria (measurable), verification. Each task needs id, registered agent, title, description, requirement_ids, acceptance_criteria (non-empty), depends_on, files, verification. Max 20 tasks. Include baseline, implementation, tests, independent review and final verifier as relevant. Keep overlapping file edits sequential. Distinguish UI/browser/desktop validation. Do not claim completion in plan."
  messages=[{"role":"system","content":self.boss_prompt+"\nInspect baseline with tools before planning. Do not modify files during planning."},{"role":"user","content":prompt}]
  raw=await self._chat(messages,toolset=TOOLS[:3])
  try: data=json.loads(raw[raw.find('{'):raw.rfind('}')+1])
  except Exception as exc: raise RuntimeError(f"Boss planning response was not valid JSON: {raw[:1000]}") from exc
  tasks=data.get("tasks",[])[:20]; ids=set()
  requirements=data.get("requirements",[])
  if not requirements: raise RuntimeError("Plan must include a requirements ledger with measurable acceptance criteria")
  reqids=set()
  for req in requirements:
   rid=req.get("id")
   if not rid or rid in reqids or not req.get("acceptance_criteria") or not req.get("verification"):
    raise RuntimeError("Every requirement needs a unique ID, acceptance criteria, and verification method")
   reqids.add(rid)
  if not tasks: raise RuntimeError("Plan must contain at least one actionable task")
  mapped=set()
  for t in tasks:
   if t.get("agent") not in self.registry.ids(): raise RuntimeError("Plan used an unregistered agent")
   if not t.get("id") or t["id"] in ids: raise RuntimeError("Invalid/duplicate task id")
   if not t.get("acceptance_criteria") or not t.get("requirement_ids") or not t.get("verification"):
    raise RuntimeError(f"Task {t.get('id')} lacks criteria, requirement mapping, or verification")
   if any(r not in reqids for r in t.get("requirement_ids",[])): raise RuntimeError("Task references unknown requirement")
   mapped.update(t.get("requirement_ids",[]))
   ids.add(t["id"])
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
 async def execute_task(self, task, prior):
  agent=self.registry.get(task["agent"])
  relevant=self.memory.retrieve(task.get("title","")+" "+task.get("description",""),limit=8)
  context=json.dumps({"task":task,"previous_results":prior,"relevant_project_memory":relevant,"required_write_mapping":"Every workspace_write must include the requirement_id from this task’s requirement_ids."},ensure_ascii=False)[:40000]
  messages=[{"role":"system","content":agent.prompt+"\nRead agents/ENGINEERING_CONSTITUTION.md. Use tools to inspect and perform assigned work. Only edit files relevant to the task and map edits to requirement IDs. Execute the specified verification. Do not claim a test passed unless tool output proves it. Return required task report with explicit PASS/FAIL/BLOCKED/NOT RUN/INCONCLUSIVE per criterion, commands, evidence, and risks."},{"role":"user","content":context}]
  token=self._active_requirements.set(tuple(task.get("requirement_ids",[])))
  evidence=[]; evidence_token=self._active_evidence.set(evidence)
  try: result=await self._chat(messages)
  finally:
   self._active_requirements.reset(token); self._active_evidence.reset(evidence_token)
  return {"task_id":task["id"],"agent":task["agent"],"status":"agent_reported","result":result,"tool_evidence":evidence,"verification":"NOT_INDEPENDENTLY_VERIFIED"}
 async def run(self, task, max_parallel=4, session_id=None):
  session_id=session_id or f"run-{int(time.time())}"
  saved=self.memory.resume(session_id) if session_id else None
  if saved and saved.get("status") in {"running","partial"}:
   task=saved.get("task",task); plan=saved["plan"]; tasks=plan.get("tasks",[])
   completed=saved.get("completed",{}); failed={}
   pending={t["id"]:t for t in tasks if t["id"] not in completed}
  else:
   plan=await self.plan(task); tasks=plan.get("tasks",[]); pending={t["id"]:t for t in tasks}; completed={}; failed={}
  self.memory.remember(f"Workflow started: {task}. Session: {session_id}. Plan summary: {plan.get('summary','')}",category="workflow",importance=4,tags=["session",session_id],source="boss")
  self.memory.checkpoint(session_id,{"task":task,"plan":plan,"pending":list(pending),"completed":completed,"failed":failed,"status":"running"})
  semaphore=asyncio.Semaphore(max(1,min(max_parallel,8)))
  while pending:
   ready=[t for t in pending.values() if all(d in completed for d in t.get("depends_on",[]))]
   if not ready:
    failed["dependency_graph"]="No runnable tasks; dependency cycle or failed dependency."; break
   batch=[]; claimed=set()
   for t in ready:
    files=set(t.get("files",[]))
    if not files or files & claimed:
     if not batch: batch=[t]
     break
    batch.append(t); claimed |= files
    if len(batch)>=max(1,min(max_parallel,8)): break
   async def worker(t):
    async with semaphore: return await self.execute_task(t,{d:completed[d] for d in t.get("depends_on",[])})
   results=await asyncio.gather(*(worker(t) for t in batch),return_exceptions=True)
   for t,r in zip(batch,results):
    pending.pop(t["id"],None)
    if isinstance(r,Exception): failed[t["id"]]=str(r)
    else: completed[t["id"]]=r
   self.memory.checkpoint(session_id,{"task":task,"plan":plan,"pending":list(pending),"completed":completed,"failed":failed,"status":"running" if pending else "awaiting_verification"})
  result={"summary":plan.get("summary",""),"requirements":plan.get("requirements",[]),"plan":tasks,"completed":completed,"failed":failed,"status":"workflow_completed" if not pending and not failed else "partial","release_status":"NOT_VERIFIED","session_id":session_id,"change_log":self.workspace.change_log,"note":"Workflow completion is not release readiness. Require independent verification evidence for every acceptance criterion; GUI/browser checks may be blocked by local consent or unavailable tooling."}
  self.memory.checkpoint(session_id,{"task":task,"plan":plan,"pending":list(pending),"completed":completed,"failed":failed,"status":result["status"]})
  self.memory.remember(f"Workflow {session_id} ended with status {result['status']}; release status NOT_VERIFIED. Outstanding failures: {json.dumps(failed,ensure_ascii=False)[:2000]}",category="workflow",importance=4,tags=["session",session_id],source="boss")
  return result
