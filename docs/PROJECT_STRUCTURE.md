# Project structure

The runtime is organized by responsibility under `src/murasaki/`. Specialist role prompts and operational skills remain in the repository-level `agents/` directory; team defaults remain in `config/`.

```text
Murasaki/
├── src/murasaki/
│   ├── cli/
│   │   ├── main.py
│   │   ├── commands/
│   │   │   ├── run.py
│   │   │   ├── agents.py
│   │   │   ├── config.py
│   │   │   ├── session.py
│   │   │   └── verify.py
│   │   └── output.py
│   ├── core/
│   │   ├── engine.py
│   │   ├── orchestrator.py
│   │   ├── tasks.py
│   │   └── verification.py
│   ├── providers/
│   ├── workspace/
│   ├── memory/
│   └── mcp/
├── agents/
├── config/
├── tests/
├── evals/
├── docs/
├── pyproject.toml
└── README.md
```

## Package responsibilities

- `cli/`: argument parsing, default TUI launch, command handlers, and terminal output.
- `core/`: Boss-led execution engine, orchestration facade, typed task state, and evidence-based verification.
- `providers/`: provider-neutral protocol and model/API adapters.
- `workspace/`: scoped project filesystem access, guarded writes, command allowlists, and rollback.
- `memory/`: explicit project memory and session checkpoints.
- `mcp/`: optional MCP entry point over the same runtime.
- `tui.py`: the reference-inspired Textual terminal command center.
- `gui.py`: optional desktop automation adapter; remains disabled unless local consent is configured.
- `registry.py`: loads the canonical specialist prompts from `agents/`.
- `server.py`: shared runtime construction and MCP tool definitions.

## Entry points

- `murasaki` and `murasaki tui`: launch the TUI.
- `murasaki run ...`: execute a workflow.
- `murasaki agents list|show ...`: inspect specialists without requiring provider credentials.
- `murasaki config`: display non-secret effective configuration.
- `murasaki session list|show ...`: inspect saved checkpoints.
- `murasaki verify --session-id ...`: report evidence state; it does not infer a release pass from agent claims.
- `murasaki mcp`: start the optional MCP server.

Legacy top-level import shims are retained where needed during the transition. New code should import the engine from `murasaki.core`, provider contracts from `murasaki.providers.base`, and workspace/memory APIs from their respective packages.
