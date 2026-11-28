"""List and inspect specialist agents without loading a model provider."""
from ...registry import AgentRegistry
from ...server import _resolve_home
from ..output import print_table


def execute(args) -> int:
    registry = AgentRegistry(_resolve_home() / "agents")
    if args.agent_command == "show":
        print(registry.get(args.agent_id).prompt)
    else:
        print_table([(agent.id, agent.name) for agent in registry.all()])
    return 0
