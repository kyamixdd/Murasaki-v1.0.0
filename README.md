# Murasaki — CLI AI Engineering Team

**Murasaki is a command-line AI software engineering team powered by a Boss agent and 58 specialist agents.** It plans, delegates, implements, tests, reviews, and tracks long-running software work in your project workspace.

Murasaki is CLI-only: no native IDE agent profiles, IDE plugins, or generated editor configurations. Its terminal interface (TUI) is the primary command-center experience, while the specialist prompts remain the core of the engineering team.

## What it does

- **Boss-led orchestration:** Murasaki Boss owns task scope, requirement tracking, specialist selection, task dependencies, recovery, and final status.
- **58 focused specialists:** backend, frontend, mobile, desktop, AI/ML, security, QA, release, data, research, and domain specialists.
- **Reference-inspired TUI:** warm ivory typography, pixel-industrial glyphs, a compact two-column system index, and a minimal operations console.
- **Implementation workflow:** inspect a project, plan bounded tasks, dispatch specialists, apply scoped workspace changes, run checks, review, and report evidence.
- **Provider-neutral:** configure a compatible model endpoint or a custom provider adapter. Credentials remain in environment variables.
- **Persistent sessions:** resume a workflow using its session ID and saved checkpoint.
- **Optional MCP server:** expose the same runtime to MCP-compatible clients.

## Install

Python 3.11 or newer is required.

From a source checkout:

```bash
python -m pip install -e ".[dev]"
```

For a built wheel, install the wheel file directly:

```bash
python -m pip install dist/murasaki_coding_team-1.0.0-py3-none-any.whl
```

The Textual dependency provides the interactive terminal interface. A package-index release is not implied until one is published.

## Quick start

Launch the terminal command center:

```bash
murasaki
# or
murasaki tui
# or
murasaki-tui
```

Inside the TUI, use arrow keys to navigate, Enter to open a system, R to focus task input, A to open the specialist index, and Q or Esc to exit. Enter a task in the prompt at the bottom to start a Boss-led workflow.

Run a task directly without opening the interface:

```bash
murasaki run "Inspect this project, fix the failing tests, and verify the result"
```

List all registered specialists:

```bash
murasaki agents list
```

Inspect a specialist's complete instructions:

```bash
murasaki agents show backend_engineer
```

Choose a workspace and concurrency limit:

```bash
murasaki run "Implement the feature and test it" --workspace ./my-project --parallel 4
```

Resume a saved workflow:

```bash
murasaki run "Continue from the previous checkpoint" --session-id <session-id>
```

## Provider configuration

The CLI runtime does not inherit a model from an IDE. Set a provider adapter explicitly. The built-in adapter supports OpenAI Chat Completions-compatible endpoints with tool calling:

```powershell
$env:MURASAKI_PROVIDER_FACTORY = "murasaki.providers.openai_compatible:create_provider"
$env:MURASAKI_CHAT_BASE_URL = "https://your-provider.example/v1"
$env:MURASAKI_CHAT_MODEL = "your-tool-capable-model"
$env:MURASAKI_CHAT_API_KEY = "your-secret-key"
murasaki run "Review this repository and make the requested changes"
```

For a local compatible server, use its local base URL and model name. Do not commit credentials. The API key is read from the environment and is not printed or saved by Murasaki.

## Workspace write safety

Workspace writes are disabled by default. Enable writes only after reviewing [SECURITY.md](SECURITY.md) and [write safety](docs/WRITE_SAFETY.md), then configure both the project setting and the explicit local consent required by the runtime. Command execution and optional desktop automation have separate consent gates.

Murasaki is not a sandbox. Review changes and run it only in a workspace you are authorized to modify.

## Project layout

```text
Murasaki/
├── agents/                 # Canonical Boss, specialist prompts, and operational skills
├── config/                 # CLI runtime configuration
├── src/murasaki/
│   ├── cli.py              # Command-line entry point
│   ├── tui.py              # Interactive terminal command center
│   ├── engine.py           # Multi-agent workflow engine
│   ├── registry.py         # Specialist discovery
│   ├── provider.py         # Provider interface
│   ├── providers/           # Provider adapters
│   ├── workspace.py        # Scoped project operations
│   ├── memory.py           # Sessions and checkpoints
│   └── server.py           # Optional MCP adapter
├── evals/                  # Agent quality and planning evaluations
├── tests/                  # Runtime regression tests
└── docs/                   # CLI, workflow, safety, and architecture docs
```

The `agents/` directory is the single source of truth for the specialist team. The CLI loads those prompts directly; there are no IDE-specific copies to synchronize.

## Optional MCP

Start the MCP server from the same environment:

```bash
murasaki mcp
```

It exposes the workflow, agent directory, and workspace inspection tools. Model-backed tasks still require the provider configuration above.

## Documentation

- [CLI user manual](docs/USER_MANUAL.md)
- [Team architecture](docs/TEAM_ARCHITECTURE.md)
- [Workflow](docs/WORKFLOW.md)
- [Long-run operations](docs/LONG_RUN_OPERATIONS.md)
- [Write safety](docs/WRITE_SAFETY.md)
- [Security boundaries](SECURITY.md)
- [Agent directory](docs/AGENT_DIRECTORY.md)

Murasaki is an open-source engineering assistant. It does not silently run in the background or guarantee that a task is complete merely because an agent reports success. Verification results and limitations are reported explicitly.
