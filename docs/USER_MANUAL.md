# Murasaki User Manual

> Project version: 1.0.0 · Updated: 2026-11-28

This manual explains how to generate and use Murasaki's native agent profiles in Claude Code, Qoder, VS Code, Codex, OpenCode, and Antigravity. It also distinguishes IDE-native execution from the optional Python CLI/MCP runtime.

## Automatic task routing: what it does and does not do

The full profile generator creates a shared `AGENTS.md` project instruction file (supported by Claude Code, VS Code, and Codex) and configures OpenCode's `default_agent` as `murasaki-boss`. In hosts that automatically load those instructions, a new engineering request is directed to the Boss; OpenCode uses the Boss for new sessions unless a session already has another agent selected. The instructions tell the active host agent to continue implementation through verification rather than stopping at a plan or interim review. Qoder and Antigravity profiles are generated too, but the Boss must be selected or invoked through those hosts.

This is not a background listener and cannot force every IDE to switch its selected agent. Each host controls instruction discovery, session defaults, permissions, and delegation. Qoder and Antigravity still require the Boss to be selected or invoked through the host's supported interface. If the host does not expose a custom-agent call, continue directly using the Boss workflow instead of claiming the profile was invoked.

## 1. Choose how to run Murasaki

### Native IDE agents (recommended)

Native profiles use the model, credentials, tools, workspace, and permissions already selected in the IDE. They do not configure a model endpoint or ask Murasaki's Python runtime to make model calls. This is the recommended setup when you want to use whichever provider is available in your IDE.

The generated Boss and specialist files include the source role instructions and shared Engineering Constitution, so they can be copied into another project without also copying the Murasaki source tree.

### Optional Python CLI/MCP runtime

The Python runtime is a separate process. MCP does not pass the IDE's chat model or credentials into it. The read-only/listing tools can work without a provider, but `run_coding_team` needs an explicitly installed `ChatProvider` adapter configured with `MURASAKI_PROVIDER_FACTORY`. No adapter, model, endpoint, or credential is selected by default.

See [Claude Code/MCP setup](../integrations/claude-code.md) and the [Qoder plugin guide](../integrations/qoder/murasaki-plugin/README.md) for examples. Do not configure an adapter unless you specifically intend to use the Python runtime.

#### Interactive terminal workspace

After installing the project and its dependencies, run `murasaki` or `murasaki tui` to open the dark terminal dashboard. To choose another project directory, pass `--workspace`:

```powershell
murasaki tui --workspace C:\path\to\your-project
```

Use the Overview, Agents, and Sessions buttons to browse the workspace. Keyboard shortcuts are `Ctrl+1` for Overview, `Ctrl+2` for Agents, `Ctrl+3` for Sessions, and `Ctrl+Q` to quit. The task composer runs the same Python workflow engine as `murasaki run`. Without a configured provider, the dashboard remains available for browsing but task execution is disabled; the Python process does not inherit the model selected in your IDE.

#### Configure the Python ChatProvider

Murasaki includes an opt-in adapter for HTTP endpoints implementing the OpenAI Chat Completions format and function/tool calling. It uses Python's standard library; it does not select a vendor, endpoint, model, or credential by default. Configure a custom `ChatProvider` instead if your endpoint uses a different protocol.

In the shell that will run Murasaki, set the adapter factory, API base URL, and a model ID that supports tool calling:

```powershell
$env:MURASAKI_PROVIDER_FACTORY = "murasaki.providers.openai_compatible:create_provider"
$env:MURASAKI_CHAT_BASE_URL = "https://your-provider.example/v1"
$env:MURASAKI_CHAT_MODEL = "your-tool-capable-model"
$env:MURASAKI_CHAT_TIMEOUT_SECONDS = "120"
murasaki run "Inspect this project and report its current state."
```

Set `MURASAKI_CHAT_API_KEY` using the host's local secret/environment mechanism when the endpoint requires a bearer key. Local loopback endpoints can omit it. Do not paste credentials into prompts, commit them, or place them in the tracked `.env.example`. The adapter requires HTTPS for non-loopback hosts, rejects keys embedded in URLs, and does not include credentials or provider response bodies in its HTTP error messages. It does not load `.env` files automatically.

For MCP, configure the same environment variables on the MCP server process in the IDE's MCP-server settings. An IDE's chat model is not automatically exposed to this separate process. Start Murasaki with `murasaki mcp` or the host's MCP configuration, then call `run_coding_team`; `list_specialist_agents` and `inspect_workspace` do not require the provider. Keep the provider API key in the host's secure secret storage, not in a checked-in MCP JSON file.

The provider's CLI and MCP execution paths are covered by automated integration tests against a local HTTP test endpoint. Those tests validate protocol handling and runtime wiring, not a real provider account, model quality, or external authentication. A true live-provider test requires a valid endpoint, tool-capable model, and credentials configured locally.

## 2. Requirements

- Python 3.11 or newer to run the profile generator.
- One or more supported IDEs installed and signed in/configured with a model provider.
- For native-only use, no Murasaki Python package installation is required.
- For the optional Python MCP/CLI runtime, install Murasaki and its declared dependencies:

  ```powershell
  Set-Location C:\path\to\Murasaki
  python -m pip install -e .
  ```

  On macOS/Linux, use the equivalent path and shell commands.

## Install the GitHub workspace bundle

The GitHub release workflow creates `murasaki-ide-workspace-<version>.zip` when a version-matching `v<version>` tag is pushed. The ZIP is a bundle of native workspace profiles for all six supported IDEs; it is not a universal IDE extension. The installer requires Python 3.11+, but native IDE use does not require installing Murasaki as a Python package or configuring a separate model provider.

1. Download the bundle from the repository's GitHub Releases page and extract it.
2. Open a terminal at the project workspace where you want to use Murasaki.
3. Run `install.py` from the extracted `Murasaki-IDE-Workspace` folder:

   ```powershell
   Set-Location C:\path\to\your-project
   python C:\path\to\Murasaki-IDE-Workspace\install.py
   ```

   Add `--target-root C:\path\to\your-project` to install into a different workspace.
4. Open or refresh the workspace in your IDE. Select `murasaki-boss` when the host requires explicit selection.

The installer adds the generated profiles and workflow files. It overwrites only files marked as Murasaki-generated. It leaves user-owned files untouched and returns a nonzero status if it skips conflicts; merge those files manually before relying on routing or default-agent behavior. Existing OpenCode configurations are not overwritten—merge the `default_agent` setting into the configuration already used by your project.

The separately packaged Qoder CLI plugin is documented in the [Qoder plugin guide](../integrations/qoder/murasaki-plugin/README.md) and is not required for the native `.qoder` workspace profiles in this bundle.

## 3. Generate profiles

From the Murasaki repository, generate all six IDE formats and their workflow skills:

```powershell
Set-Location C:\path\to\Murasaki
python scripts\sync_ide_profiles.py
```

By default, profiles are generated into the Murasaki checkout. To install them into a different project workspace, set `--target-root`:

```powershell
python C:\path\to\Murasaki\scripts\sync_ide_profiles.py `
  --target-root C:\path\to\your-project
```

The generator writes project-scoped profiles under `.claude`, `.qoder`, `.github`, `.codex`, `.opencode`, and `.agents`, along with `AGENTS.md` and `.opencode/opencode.jsonc` routing defaults. It refuses to overwrite an existing profile or routing file unless it has Murasaki's generated-file marker. If it stops on an existing user-owned file, merge the routing text or `default_agent` setting manually; do not replace unrelated instructions or settings. Review all generated files before adding them to a project's Git history. Generated profiles contain the role prompts and Engineering Constitution.

After changing any source playbook under `agents/`, regenerate profiles. You can also run only the focused generators:

```powershell
python scripts\sync_vscode_agents.py
python scripts\sync_native_agents.py
```

## 4. Set up each IDE

### Claude Code

**Generated files**

- `.claude\agents\murasaki-boss.md` and specialist subagents
- `.claude\skills\murasaki-workflow\SKILL.md`
- `AGENTS.md` project routing instructions

**Use**

1. Generate profiles in the project you intend to work on, or copy the generated `.claude` directory and root `AGENTS.md` into that project.
2. Start Claude Code with that project as the working directory.
3. Use `/agents` to inspect available custom subagents. `AGENTS.md` directs the main Claude session to use `murasaki-boss` for engineering work; if it does not delegate automatically, invoke the Boss from the agent selector or ask the main session to delegate.
4. The Boss delegates to specialist profiles through Claude Code's native subagent mechanism.

Claude Code project subagents are delegated workers, not a project-level replacement for the main Claude persona. The main conversation remains responsible for the session. Profiles use `model: inherit`; provider routing, model availability, and credentials remain controlled by Claude Code and the signed-in account.

### Qoder

**Generated files**

- `.qoder\agents\murasaki-boss.md` and specialist agents
- `.qoder\skills\murasaki-workflow\SKILL.md`

**Use Qoder IDE**

1. Generate the profiles in the project workspace.
2. Open that project in Qoder.
3. Select **Murasaki Boss** from the custom-agent/executor picker for a new task, or invoke it with Qoder's supported custom-agent command. Qoder's picker selection is the reliable way to ensure the Boss starts the task; profile generation alone does not force the active agent.
4. Let the Boss use Qoder's native Subagent mechanism for specialist work.

**Use Qoder CLI**

The project profiles can be selected as the session agent:

```powershell
Set-Location C:\path\to\your-project
qoder --agent murasaki-boss
```

The existing installable [Qoder CLI plugin](../integrations/qoder/murasaki-plugin/README.md) is a separate packaging option. It includes a plugin manifest, MCP configuration, generated agents, and a workflow Skill. Validate it with Qoder's plugin validator before installing it; plugin/MCP approval prompts are controlled by Qoder.

Qoder uses `model: inherit` in these profiles. Local/cloud execution, BYOK setup, available models, and account policy are Qoder settings, not Murasaki settings.

### VS Code

**Generated files**

- `.github\agents\murasaki-boss.agent.md` and specialist custom agents
- `.github\skills\murasaki-workflow\SKILL.md`
- `AGENTS.md` project routing instructions

**Use**

1. Open the project as a VS Code workspace.
2. Open Chat in Agent mode.
3. The generated `AGENTS.md` routes software-engineering requests to the Boss when loaded by the Copilot harness. If it does not invoke the Boss automatically, select **murasaki-boss** from the agent picker. Choose the desired model/provider using VS Code's model selector.
4. Let the Boss delegate to the specialist profiles using VS Code's native task delegation.

The generated profiles do not set a `model` field, so they do not override the active session selection. Specialist profiles are marked as not user-invocable and are intended for delegation. Project instructions guide the active agent but cannot change a host selection or grant tools. The active harness and account determine available tools and handoff behavior; changing the harness can change those capabilities.

### OpenAI Codex

**Generated files**

- `.codex\agents\murasaki-boss.toml` and specialist TOML profiles
- `.agents\skills\murasaki-workflow\SKILL.md`
- `AGENTS.md` project routing instructions

**Use**

1. Generate the files in the project workspace, or copy `.codex\agents`, `.agents\skills`, and root `AGENTS.md` there.
2. Start Codex with the project as its workspace.
3. Codex loads the project `AGENTS.md`, which directs the main session to delegate engineering work to `murasaki-boss`. If it does not delegate, ask the normal Codex session to invoke that profile. The profile can then delegate bounded specialist tasks through Codex's subagent mechanism.
4. If custom agents are disabled in the installed Codex client, enable them through that client's documented agent configuration. Preserve existing settings when editing `.codex\config.toml`.

Codex custom-agent TOML profiles are subagents, not replacements for the primary Codex session. Murasaki does not set the model or reasoning fields, and Codex subagents inherit the parent session's sandbox, approvals, provider, and service-tier settings.

### OpenCode

**Generated files**

- `.opencode\agents\murasaki-boss.md` and specialist profiles
- `.opencode\skills\murasaki-workflow\SKILL.md`
- `.opencode\opencode.jsonc` with `default_agent: "murasaki-boss"`

**Use**

1. Generate the files in the project workspace.
2. Start OpenCode from that project.
3. New sessions use `murasaki-boss` by default. Existing sessions keep their saved agent selection; change the agent in the selector or start a new session to use the generated default.
4. The Boss delegates to subagents with OpenCode's native task/subagent mechanism.

The Boss profile is `mode: primary`; specialists are `mode: subagent`. No provider/model is pinned, so the active OpenCode session selection and configured provider determine model access. If the generator encounters an existing OpenCode configuration, merge `default_agent` into it manually to preserve its settings.

### Google Antigravity

**Generated files**

- `.agents\agents\murasaki-boss\agent.md` and specialist profiles under `.agents\agents`
- `.agents\skills\murasaki-workflow\SKILL.md`

**Use**

1. Generate the files in the project workspace.
2. Open the project in Antigravity and refresh or reopen the workspace if customizations are not discovered.
3. Select **murasaki-boss** as the main agent for new engineering work.
4. The Boss can invoke Murasaki specialists as subagents when the current Antigravity plan and account expose that capability.

The Boss is marked `mainAgent: true`; specialists are marked `subagent: true`. Profiles do not enumerate tool names, avoiding tool overrides and preserving host defaults. The profile model is inherited from Antigravity. Profile discovery does not itself select the primary agent; availability of models, delegation features, and team features depends on the IDE version and account plan.

## 5. Long-running project workflow

Give Murasaki a task with a clear outcome, constraints, and any relevant acceptance criteria. For example:

> Inspect the current project and its uncommitted changes. Add password-reset email support without changing the existing login flow. Define acceptance criteria, delegate independent work where safe, implement the feature, run focused tests and relevant checks, review the final diff, and report exact test output, blockers, and anything not verified. Do not commit or deploy.

For multi-step work, the Boss should:

1. Understand the actual project by inspecting instructions, Git status, manifests, relevant code paths, callers, and baseline checks.
2. Convert the request into measurable acceptance criteria and bounded work. For a build/fix/improve request, do not stop at an analysis or plan.
3. Delegate only independent tasks and serialize edits that overlap. Continue integrating specialist results; their return is not the final answer.
4. Preserve progress using the host's durable task/session facilities, or an appropriate project handoff when no such facility exists.
5. Inspect current files and diffs after an interruption before continuing.
6. Route an interrupted or failed task to the bounded `recovery_specialist` workflow only after inspecting its partial changes and evidence. Continue independent ready tasks while dependent work remains blocked.
7. Run verification, schedule required review after implementation and initial tests, fix in-scope findings, and re-run affected checks. Report exact outputs; do not treat a model's summary or an agent's claim as test evidence.

The agents are fallible and do not guarantee unattended completion. Keep human approval for destructive changes, publishing, deployment, or release decisions. See [Long-Run Operations](LONG_RUN_OPERATIONS.md) and [Workflow](WORKFLOW.md) for the operating contract.

## 6. Provider, credentials, MCP, and security

- Native profiles inherit the host session's selected model/provider and credentials. They do not contain API keys, endpoints, or model identifiers.
- Do not put credentials in generated agent files, project instructions, workflow notes, or MCP configuration committed to Git.
- The Python MCP server is a separate process. It cannot infer or borrow the IDE's model. Configure `MURASAKI_PROVIDER_FACTORY` only for an explicitly installed adapter, and configure adapter secrets using that adapter's approved local secret mechanism.
- Native IDE agents work with the tools and permission boundaries exposed by the IDE. Murasaki profiles cannot grant themselves capabilities the host has not enabled.
- `.murasaki/` can contain project notes and checkpoints. Review it before sharing; do not store credentials or sensitive personal data. Ignore it in Git unless sanitized project state is intentionally versioned.
- Inspect generated profiles and generated skill files before committing or sharing them.

## 7. Troubleshooting

| Symptom | Checks |
|---|---|
| An agent is missing from the picker | Confirm you generated into the project actually opened by the IDE, check the exact platform path above, then refresh customizations or restart the IDE. |
| A new task does not start with the Boss | Check that the host loaded `AGENTS.md` or the OpenCode config. For Qoder/Antigravity, select or invoke the Boss in the host. OpenCode existing sessions keep their saved agent selection. |
| A profile appears but cannot delegate | Check that the selected IDE harness, account, and plan support native subagents; the profile cannot enable a disabled host feature. |
| The IDE uses a different model than expected | Check the active session's model/provider selector and account availability. Murasaki intentionally does not force a provider. |
| Generator refuses to replace a file | The path contains an unmanaged profile. Back it up and compare it manually; do not remove its contents blindly. |
| `run_coding_team` reports no provider | This is the optional Python MCP runtime, not the native IDE agent. Install a compatible adapter and configure `MURASAKI_PROVIDER_FACTORY`, or use the IDE-native Boss workflow. |
| Qoder plugin server cannot start | Confirm `python -m pip install -e .` used the same Python environment available to Qoder, then validate the plugin and inspect Qoder's MCP startup logs. |
| A long task stops or context is reset | Inspect the current diff and handoff/checkpoint, verify completed work, then resume only the outstanding tasks. Do not repeat work blindly. |

## 8. Regeneration and validation

Regenerate all formats after editing source prompts:

```powershell
python scripts\sync_ide_profiles.py
```

Run focused repository checks:

```powershell
python -m pytest tests\test_vscode_agents.py tests\test_native_agent_profiles.py tests\test_qoder_plugin.py -q
```

These automated checks validate generated file coverage, markers, provider-neutral profile fields, TOML parsing, and the Qoder MCP server's tool listing. OpenCode can also list profiles discovered in the current project:

```powershell
opencode debug agents
```

Look for `murasaki-boss` and the specialist IDs. For the Qoder CLI plugin, validate the package before installing:

```powershell
qoder plugins validate .\integrations\qoder\murasaki-plugin
```

These checks do not replace opening each IDE and testing its runtime behavior. Record IDE version, harness, model selection, and actual test output when performing a manual host test.

## 9. Official platform references

- [Claude Code subagents](https://code.claude.com/docs/en/sub-agents), [skills](https://code.claude.com/docs/en/skills), [project instructions](https://code.claude.com/docs/en/memory)
- [Qoder IDE custom agents](https://docs.qoder.com/extensions/subagent), [Qoder CLI subagents](https://docs.qoder.com/cli/subagent), [Qoder plugins](https://docs.qoder.com/cli/plugins)
- [VS Code custom agents](https://code.visualstudio.com/docs/agent-customization/custom-agents), [project instructions](https://code.visualstudio.com/docs/agent-customization/custom-instructions), [agent skills](https://code.visualstudio.com/docs/agent-customization/agent-skills)
- [Codex subagents/custom agents](https://learn.chatgpt.com/docs/agent-configuration/subagents), [Codex skills](https://learn.chatgpt.com/docs/build-skills), [Codex configuration](https://developers.openai.com/codex/config-file)
- [OpenCode agents](https://opencode.ai/docs/agents), [skills](https://opencode.ai/docs/skills), [configuration](https://opencode.ai/docs/config)
- [Antigravity subagents](https://antigravity.google/docs/subagents), [skills](https://antigravity.google/docs/skills), [customization discovery](https://antigravity.google/docs/customization-discovery)
