from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Agent:
    id: str
    name: str
    prompt: str

class AgentRegistry:
    def __init__(self, agents_dir: Path):
        self.agents_dir = agents_dir
        self._agents = {}
        constitution_path = agents_dir / "ENGINEERING_CONSTITUTION.md"
        constitution = constitution_path.read_text(encoding="utf-8") if constitution_path.exists() else ""
        for path in sorted(agents_dir.glob("*.md")):
            if path.name in {"BOSS.md", "ENGINEERING_CONSTITUTION.md"}:
                continue
            agent_id = path.stem
            agent_prompt = path.read_text(encoding="utf-8")
            heading = next((line[2:].strip() for line in agent_prompt.splitlines() if line.startswith("# ")), "")
            display_name = heading.split(" — ", 1)[0] if heading else agent_id.replace("_", " ").title()
            self._agents[agent_id] = Agent(agent_id, display_name, constitution + "\n\n" + agent_prompt)

    def all(self):
        return tuple(self._agents.values())

    def get(self, agent_id: str) -> Agent:
        if agent_id not in self._agents:
            raise KeyError(f"Unknown agent: {agent_id}")
        return self._agents[agent_id]

    def ids(self):
        return tuple(self._agents)
