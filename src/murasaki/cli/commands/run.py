import asyncio,os
from ..output import print_json
from ...server import build_engine
from ...core.orchestrator import Orchestrator
def execute(a):
 if a.workspace is not None: os.environ["MURASAKI_WORKSPACE"]=str(a.workspace.expanduser().resolve())
 engine,_=build_engine(); result=asyncio.run(Orchestrator(engine).run(" ".join(a.task),a.parallel,a.session_id)); print_json(result); return 0
