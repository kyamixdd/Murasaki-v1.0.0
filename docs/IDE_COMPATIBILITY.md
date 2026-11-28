# IDE Compatibility and Routing

> Project version: 1.0.0 · Updated: 2026-11-28

Murasaki provides native project profiles for six coding environments. Profiles use each host's agent format and selected model/provider; they do not bundle credentials or force a model. Generate the complete set with `python scripts/sync_ide_profiles.py`. See the [user manual](USER_MANUAL.md) for setup commands and troubleshooting.

## Platform matrix

| Environment | Agent profile and workflow skill | Boss task entry point | Automatic routing limit |
|---|---|---|---|
| Claude Code | `.claude/agents/*.md`; `.claude/skills/murasaki-workflow/` | Main Claude session delegates to the Boss subagent | Generated root `AGENTS.md` requests Boss routing; Claude remains the primary session and controls delegation. |
| Qoder | `.qoder/agents/*.md`; `.qoder/skills/murasaki-workflow/` | Select the Boss in the task executor, or use `qoder --agent murasaki-boss` in CLI | No project-level forced selection is claimed. Select or invoke the Boss for each new task as needed. |
| VS Code | `.github/agents/*.agent.md`; `.github/skills/murasaki-workflow/` | Copilot session delegates to the Boss or user selects it | Generated root `AGENTS.md` requests Boss routing; project instructions guide but cannot force the active agent or grant tools. |
| Codex | `.codex/agents/*.toml`; `.agents/skills/murasaki-workflow/` | Main Codex session delegates to the Boss subagent | Codex loads generated root `AGENTS.md`; actual delegation still depends on the active Codex session and its available tools. |
| OpenCode | `.opencode/agents/*.md`; `.opencode/skills/murasaki-workflow/` | Boss is `mode: primary`; specialists are `mode: subagent` | Generated `.opencode/opencode.jsonc` sets `default_agent` to `murasaki-boss` for new sessions. Existing sessions retain their selected agent. |
| Antigravity | `.agents/agents/<name>/agent.md`; `.agents/skills/murasaki-workflow/` | Select Boss as main agent; delegate specialists when available | Boss is marked `mainAgent: true`; profile discovery does not force the host's current selection. |

Generated routing instructions are prompts, not control-plane settings. The profile generator refuses to replace an unmanaged `AGENTS.md` or OpenCode configuration. If another project-level instruction file is already active for the selected host, reconcile its rules with Murasaki routing rather than leaving contradictory guidance.

## Runtime boundaries

- **IDE-native agents:** Use the model/provider, credentials, tools, workspace, and safety settings supplied by the active host session. The profiles intentionally inherit or omit model settings.
- **Python CLI/MCP runtime:** Runs separately from the IDE conversation. It cannot inherit the IDE model or credentials. `run_coding_team` requires an explicitly installed `ChatProvider` adapter via `MURASAKI_PROVIDER_FACTORY`; listing and workspace-inspection tools do not require one.
- **Qoder CLI plugin:** `integrations/qoder/murasaki-plugin/` packages a plugin manifest, MCP configuration, generated agents, and the workflow Skill. It is an optional Qoder CLI distribution, not required for Qoder's native profiles.
- **Host capabilities:** Agent discovery, default selection, delegation, models, and Skills vary by host version, harness, account plan, and organization policy. Generated profiles cannot enable host features that are unavailable or disabled.
- **No universal plugin or background daemon:** Project customizations remain host-native. Murasaki does not monitor IDE chat requests or start an agent outside the host session.

## Verification scope

Automated tests cover source-role profile generation, generated-file markers, model/provider-neutral settings, Codex TOML parsing, project-routing outputs, and Qoder MCP server tool listing. OpenCode CLI 2.4.2 currently lists all 34 Murasaki profiles with `opencode debug agents`, and its debug configuration loads `default_agent: murasaki-boss`. This repository does not claim that every vendor runtime or account configuration has been tested.

| Host | Status |
|---|---|
| OpenCode | CLI 2.4.2 listed all 34 generated profiles; debug config loaded `default_agent: murasaki-boss`. |
| VS Code | Version 1.148.0 is installed; agent picker and automatic routing were not runtime-tested. |
| Claude Code | Not runtime-tested in this workspace. |
| Qoder | Qoder CLI and desktop custom-agent selection were not runtime-tested; the desktop picker could not be verified. |
| Codex | CLI custom-agent execution was not runtime-tested. |
| Antigravity | Runtime custom-agent selection and delegation were not tested. |

Static tests, profile discovery, and project instructions do not prove full end-to-end behavior in an IDE. For production workflows, test the exact installed host version, session target, account, model, permissions, and a representative task. Record actual output separately from static validation.

## Official documentation

- [Claude Code subagents](https://code.claude.com/docs/en/sub-agents), [project memory](https://code.claude.com/docs/en/memory)
- [Qoder IDE custom agents](https://docs.qoder.com/extensions/subagent), [Qoder CLI subagents](https://docs.qoder.com/cli/subagent), [Qoder plugins](https://docs.qoder.com/cli/plugins)
- [VS Code custom agents](https://code.visualstudio.com/docs/agent-customization/custom-agents), [custom instructions](https://code.visualstudio.com/docs/copilot/customization/custom-instructions)
- [Codex project instructions](https://learn.chatgpt.com/docs/agent-configuration/agents-md), [Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents)
- [OpenCode agents](https://opencode.ai/docs/agents), [configuration](https://opencode.ai/docs/config)
- [Antigravity custom subagents](https://antigravity.google/docs/subagents), [customization discovery](https://antigravity.google/docs/customization-discovery)
