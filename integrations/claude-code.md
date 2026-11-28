# Claude Code / MCP setup

> Project version: 1.0.0 · Updated: 2026-11-28

## Native Claude Code agents

Generate the project-scoped `.claude/agents/` profiles and workflow Skill in the Murasaki checkout, or directly into another project:

```powershell
python scripts\sync_ide_profiles.py --target-root C:\path\to\your-project
```

The full generator also writes a root `AGENTS.md` project instruction file. Claude Code supports `AGENTS.md` as project guidance; it asks the main session to invoke `murasaki-boss` for engineering work. If the active session does not delegate automatically, use `/agents` or ask the main session to invoke the Boss. The Boss can delegate to the Murasaki specialist subagents. Claude Code controls the active model and credentials; the generated profiles inherit them. Claude custom agents are delegated subagents rather than a replacement for the main session.

The generated project instruction is not a Claude Code setting that forces agent selection. Keep the host's permission controls in place, and verify the active agent for a new session before relying on automatic routing. If your project already has a `CLAUDE.md`, reconcile its instructions with `AGENTS.md`.

See the [full multi-IDE user manual](../docs/USER_MANUAL.md) for all platform setup steps.

## Optional Python MCP runtime

The Murasaki MCP server is a separate Python process. MCP does not automatically expose Claude Code's selected model to that process. Therefore:

- Claude Code's native agent can use its active session model and native subagents directly.
- Murasaki's `list_specialist_agents` and `inspect_workspace` MCP tools do not require a model adapter.
- The Python-backed `run_coding_team` MCP tool requires an explicitly installed `ChatProvider` adapter configured with `MURASAKI_PROVIDER_FACTORY`.

Install the package in a virtual environment, then add the optional MCP server:

```json
{
  "mcpServers": {
    "murasaki": {
      "command": "python",
      "args": ["-m", "murasaki.server"],
      "env": {
        "MURASAKI_WORKSPACE": "/absolute/path/to/your/project",
        "MURASAKI_HOME": "/absolute/path/to/murasaki"
      }
    }
  }
}
```

The IDE's own workspace must be selected as the workspace path. Restart the IDE after configuration. Do not expect this MCP setup alone to run the Python workflow through the IDE's chat model; use Claude Code's native agent/subagent mechanism or explicitly install and configure an adapter. No endpoint, model, or credential is built into Murasaki.

For the VS Code-native profiles, see [vscode.md](./vscode.md).
