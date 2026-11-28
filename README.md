# Murasaki — CLI AI Engineering Team

Murasaki is a local-first, CLI-based AI software engineering team. A Boss agent coordinates **58 specialist roles** to inspect, plan, implement, test, review, and verify work in a selected project workspace.

The primary interface is a terminal command center (TUI) built with Textual. Direct CLI commands and an optional MCP server are also available. Native IDE agent profiles, editor plugins, and generated IDE configurations are not part of the current architecture.

## Current capabilities

- Boss-led orchestration and 58 canonical specialist prompts.
- Interactive monochrome terminal interface with task entry, specialist directory, search/filter, category views, and diagnostics.
- Direct task execution and resumable workflow sessions.
- Provider-neutral configuration, including an OpenAI Chat Completions-compatible adapter.
- Workspace inspection and consent-gated file writes with backups and rollback support.
- Separately consent-gated command execution and optional desktop GUI automation.
- Optional MCP server exposing the same runtime.
- Bounded task concurrency, tool rounds, and recovery handoffs.

The specialist prompts and operational skills under `agents/` are the source of truth. They are not IDE-generated copies.

## Requirements and installation

- Python 3.11+
- A configured model provider for model-backed workflows
- Textual is installed as a runtime dependency for the TUI

From a source checkout:

```bash
python -m pip install -e ".[dev]"
```

Optional desktop automation dependencies:

```bash
python -m pip install -e ".[desktop]"
```

## Launch Murasaki

Start the TUI:

```bash
murasaki
# equivalent
murasaki tui
# standalone entry point
murasaki-tui
```

Run a task directly:

```bash
murasaki run "Inspect this project, fix the failing tests, and verify the result"
```

Select a workspace and concurrency:

```bash
murasaki run "Implement the feature and test it" --workspace ./my-project --parallel 4
```

Resume a workflow:

```bash
murasaki run "Continue the previous task" --session-id <session-id>
```

List or inspect specialists:

```bash
murasaki agents list
murasaki agents show backend_engineer
```

Start the optional MCP server:

```bash
murasaki mcp
```

See [the TUI guide](docs/TUI_GUIDE.md) and [the user manual](docs/USER_MANUAL.md) for complete usage details.

## Provider configuration

The built-in adapter supports OpenAI Chat Completions-compatible endpoints with tool calling. Configure it in the environment used to launch Murasaki:

```powershell
$env:MURASAKI_PROVIDER_FACTORY = "murasaki.providers.openai_compatible:create_provider"
$env:MURASAKI_CHAT_BASE_URL = "https://your-provider.example/v1"
$env:MURASAKI_CHAT_MODEL = "your-tool-capable-model"
$env:MURASAKI_CHAT_API_KEY = "your-secret-key"
murasaki
```

For a local compatible server, use its local endpoint and model identifier. Do not commit credentials. Murasaki does not automatically load a project `.env` file.

## Permissions and safety

Workspace writes are disabled by default. Enabling them requires both the project configuration and explicit process-level consent. Command execution and desktop automation use separate opt-in controls. These controls are not an operating-system sandbox.

Review [SECURITY.md](SECURITY.md), [write safety](docs/WRITE_SAFETY.md), and [desktop testing](docs/DESKTOP_TESTING.md) before enabling permissions. Use a disposable worktree, test account, or VM for higher-risk work.

## Project layout

```text
Murasaki/
├── agents/                 # Boss, 58 specialist prompts, skills, constitution
├── config/                 # Team and workflow configuration
├── docs/                   # User, architecture, safety, and verification docs
├── evals/                  # Agent quality and planning evaluations
├── src/murasaki/
│   ├── cli.py              # CLI entry point
│   ├── tui.py              # Textual terminal command center
│   ├── engine.py           # Multi-agent workflow engine
│   ├── registry.py         # Specialist discovery
│   ├── provider.py         # Provider interface
│   ├── providers/          # Provider adapters
│   ├── workspace.py        # Scoped project operations
│   ├── memory.py           # Sessions and checkpoints
│   └── server.py           # Optional MCP adapter
└── tests/                  # Runtime regression and TUI tests
```

## Documentation

- [Documentation index](docs/INDEX.md)
- [TUI guide](docs/TUI_GUIDE.md)
- [CLI user manual](docs/USER_MANUAL.md)
- [Agent directory](docs/AGENT_DIRECTORY.md)
- [Team architecture](docs/TEAM_ARCHITECTURE.md)
- [Workflow](docs/WORKFLOW.md)
- [Long-run operations](docs/LONG_RUN_OPERATIONS.md)
- [Write safety](docs/WRITE_SAFETY.md)
- [Desktop testing](docs/DESKTOP_TESTING.md)
- [Verification protocol](docs/VERIFICATION_PROTOCOL.md)
- [Quality scorecard](docs/QUALITY_SCORECARD.md)
- [Security policy](SECURITY.md)

Murasaki reports evidence and limitations; an agent's completion message alone is not proof that a task is correct or release-ready. A human remains responsible for approving consequential external actions and releases.


## Project structure

The runtime is split into `src/murasaki/cli`, `core`, `providers`, `workspace`, `memory`, and `mcp`. See [Project Structure](docs/PROJECT_STRUCTURE.md) for the full source map and responsibilities.
