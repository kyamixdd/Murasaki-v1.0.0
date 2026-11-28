# Murasaki CLI User Manual

Murasaki is operated through the `murasaki` command. The CLI is the only first-party interface; there is no TUI dashboard, native IDE agent profile, IDE plugin, or editor-specific generated configuration.

## Commands

### `murasaki agents list`

Prints the complete registered specialist roster. Running `murasaki agents` without a subcommand is an alias for listing the agents.

### `murasaki agents show <agent_id>`

Prints the full prompt for a specialist. Use this to inspect the role's mission, operating rules, and deliverable expectations.

### `murasaki run <task>`

Starts a Boss-led engineering workflow in the current project directory. The task should state the outcome and constraints clearly.

Options:

- `--workspace <path>`: project directory for workspace operations.
- `--parallel <number>`: maximum concurrent specialist tasks.
- `--session-id <id>`: resume a persisted workflow checkpoint.

A run requires a configured provider adapter. It is not connected to a model selected in an editor or other application.

### `murasaki mcp`

Starts the optional MCP server. This exposes Murasaki's runtime tools to an MCP client; it is an adapter to the CLI runtime, not an IDE-specific plugin.

## Provider setup

Set the provider factory, endpoint, model, and optional API key in the environment used to launch Murasaki. The built-in provider expects an OpenAI Chat Completions-compatible API with function/tool calling. A custom adapter can be supplied using `MURASAKI_PROVIDER_FACTORY`.

PowerShell example:

```powershell
$env:MURASAKI_PROVIDER_FACTORY = "murasaki.providers.openai_compatible:create_provider"
$env:MURASAKI_CHAT_BASE_URL = "https://your-provider.example/v1"
$env:MURASAKI_CHAT_MODEL = "your-tool-capable-model"
$env:MURASAKI_CHAT_API_KEY = "your-secret-key"
murasaki run "Inspect the project and report verified findings"
```

Do not put secrets in project files or source control.

## Configuration and workspace

The default team configuration is `config/team.toml`. The workspace defaults to the current directory. Set `MURASAKI_WORKSPACE` or pass `--workspace` to select a project. Set `MURASAKI_HOME` to select a Murasaki configuration/source directory when needed.

Workspace writes, command execution, and desktop automation have separate safety controls. Review [SECURITY.md](../SECURITY.md) and [WRITE_SAFETY.md](WRITE_SAFETY.md) before enabling them.

## Sessions and recovery

The workflow runtime writes checkpoints and project memory under its workspace's Murasaki state directory. Reuse the reported session ID with `--session-id` to continue. On resume, Murasaki should inspect current project state rather than blindly trust the checkpoint.

## Specialist source of truth

The Boss prompt, specialist role prompts, Engineering Constitution, and operational skills live under `agents/`. The CLI registry loads specialist markdown files from that directory. Keep the role source files intact when changing the project structure; they define the team's expertise and execution behavior.
