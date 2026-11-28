from ...server import _resolve_home
from ...registry import AgentRegistry
from ..output import print_table
def execute(a):
 registry=AgentRegistry(_resolve_home()/"agents")
 if a.agent_command=="show": print(registry.get(a.agent_id).prompt)
 else: print_table([(x.id,x.name) for x in registry.all()])
 return 0
