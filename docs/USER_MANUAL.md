# Murasaki User Manual

Murasaki is operated from the terminal. Its primary interface is a Textual TUI; direct subcommands are available for scripting and focused workflows. The specialist prompts under `agents/` are the canonical team definition.

## Install

Python 3.11 or newer is required.

```bash
python -m pip install -e ".[dev]"
```

This installs the CLI, Textual TUI, MCP runtime, and development/test dependencies. For optional desktop automation, install `.[desktop]` as described in [Desktop Testing](DESKTOP_TESTING.md).

## Launch the terminal interface

```bash
murasaki
murasaki tui
murasaki-tui
```

Running `murasaki` with no subcommand opens the TUI.

### TUI controls

- Arrow keys: move between menu controls.
- Enter: activate the focused menu item.
- `R`: focus the task input.
- `A`: open the specialist directory.
- `Q` or Escape: exit the TUI.
- Enter in the task input: submit a task to Murasaki Boss.

The TUI provides a ten-entry system index: Run Workflow, Agent Index, Search, Discover, ML Specialists, Filter, E-commerce, Merge/Review, Personalisation, and Analytics. Search and Filter prompt for a keyword. Discover opens the specialist directory. Category views filter the registered role names/IDs. Personalisation and Analytics currently display local configuration and runtime diagnostics; they are informational views, not full settings editors or live telemetry dashboards.

See [TUI Guide](TUI_GUIDE.md) for the interface description and known limits.

## Direct CLI commands

### Run a workflow

```bash
murasaki run "Inspect this project, fix the failing tests, and verify the result"
```

Options:

- `--workspace <path>`: select the project directory.
- `--parallel <number>`: set the maximum concurrent specialist tasks.
- `--session-id <id>`: resume a saved workflow checkpoint.

A run requires a configured provider adapter. The provider is not inherited from an IDE or another application.

### Inspect specialists

```bash
murasaki agents list
murasaki agents show backend_engineer
murasaki config
murasaki session list
murasaki session show <session-id>
murasaki verify --session-id <session-id>
```

These commands use the runtime engine initialization path; configure the provider environment as described below before using the CLI agent commands.

### Start the optional MCP server

```bash
murasaki mcp
```

This exposes Murasaki runtime tools to an MCP-compatible host. It is an adapter to the same Python runtime, not an IDE plugin.

## Provider setup

The built-in provider supports OpenAI Chat Completions-compatible endpoints with tool calling. Configure the provider factory, endpoint, model, and optional API key in the environment used to launch Murasaki.

PowerShell:

```powershell
$env:MURASAKI_PROVIDER_FACTORY = "murasaki.providers.openai_compatible:create_provider"
$env:MURASAKI_CHAT_BASE_URL = "https://your-provider.example/v1"
$env:MURASAKI_CHAT_MODEL = "your-tool-capable-model"
$env:MURASAKI_CHAT_API_KEY = "your-secret-key"
murasaki
```

Use the local endpoint and model identifier for a local compatible server. Keep credentials out of source control. Murasaki does not automatically load `.env` files.

## Workspace and configuration

- Team defaults: `config/team.toml`.
- Workspace: current directory by default; use `--workspace` or `MURASAKI_WORKSPACE` to select another path.
- Murasaki home: `MURASAKI_HOME` can point to a directory containing `agents/BOSS.md` and `config/team.toml`.

Workspace writes, command execution, and desktop automation have separate safety controls. All are disabled unless their respective configuration and consent requirements are met. Review [SECURITY.md](../SECURITY.md) and [Write Safety](WRITE_SAFETY.md) before enabling them.

## Sessions and recovery

Workflow checkpoints and explicit project notes are stored under the workspace's `.murasaki/` state directory. Reuse the session ID reported by a workflow with `--session-id`. On resume, inspect the current repository and working tree rather than trusting stored state blindly.

## Specialist source of truth

The Boss prompt, 58 specialist role prompts, Engineering Constitution, and operational skills live under `agents/`. The Python registry reads role markdown from this directory. Keep these files intact when restructuring the project: they define the engineering team's expertise and execution rules.
