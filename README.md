# Murasaki: Provider-Neutral Multi-Agent AI Coding Assistant

**Murasaki is an open-source, provider-neutral AI coding workflow for long-running software development.** It brings an engineering lead and 58 specialist agents to Claude Code, Qoder, VS Code, Codex, OpenCode, and Antigravity, while keeping each IDE's model and credentials under your control.

Use Murasaki to understand an existing codebase, plan and implement changes, run checks, recover from interrupted work, and continue toward a verified result—not just receive a review or a plan.

![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Version 1.0.0](https://img.shields.io/badge/version-1.0.0-6f42c1)
![MIT License](https://img.shields.io/badge/license-MIT-2ea44f)

> **Murasaki 1.0.0** packages a multi-agent engineering team, long-run workflow guidance, native IDE agent profiles, and an optional Python CLI/MCP runtime. Native IDE profiles use the provider already configured in your IDE; the separate Python runtime can use a provider adapter you choose.

## Why Murasaki?

Most coding agents are optimized for a single request. Murasaki is designed to help an IDE agent manage a larger engineering task from discovery through implementation and verification:

- **A lead agent with specialist support:** Murasaki Boss coordinates 58 focused roles across architecture, backend, frontend, AI/ML, data, testing, security, operations, documentation, and more.
- **Long-running task discipline:** break work into bounded tasks, track dependencies and blockers, preserve useful progress, and continue after interruptions where the host or runtime supports it.
- **Implementation-first guidance:** inspect the repository, make scoped changes, run relevant checks, and report verified outcomes and remaining limitations.
- **Provider-neutral IDE profiles:** use your IDE's selected model, provider, and credentials instead of embedding a model endpoint or API key in Murasaki's agent profiles.
- **Optional MCP and Python workflow runtime:** expose Murasaki tools through MCP or run the team workflow independently with an explicitly configured provider adapter.
- **Security-conscious defaults:** command execution and desktop GUI automation are opt-in. See [SECURITY.md](SECURITY.md) for the actual boundaries and configuration.

Murasaki is an agent framework and set of workflow instructions—not a background service that silently watches every IDE. Automatic routing and subagent behavior depend on each host. Check the [IDE compatibility guide](docs/IDE_COMPATIBILITY.md) before relying on host-specific behavior.

## Supported IDEs and status

Murasaki includes native agent profiles and setup guidance for these environments:

| IDE or coding environment | Integration | Runtime status |
| --- | --- | --- |
| Claude Code | Native agent profiles and project workflow instructions | Not runtime-tested in the current verification snapshot |
| Qoder | Native agent profiles and an optional Qoder plugin wrapper | Not runtime-tested in the current verification snapshot |
| VS Code | Native custom-agent profiles and workspace instructions | Installed VS Code was available, but its agent picker and routing were not runtime-tested |
| OpenAI Codex | Native agent profiles and project instructions | Not runtime-tested in the current verification snapshot |
| OpenCode | Native agent profiles and a generated default-agent configuration | OpenCode CLI 2.4.2 loaded the default configuration and discovered all 34 profiles |
| Google Antigravity | Native agent profiles and setup guidance | Not runtime-tested in the current verification snapshot |

Profile availability does not guarantee that every host routes tasks or launches subagents in the same way. Some hosts require you to select `murasaki-boss` explicitly. OpenCode's default applies to new sessions; existing sessions keep their selected agent. See [IDE compatibility](docs/IDE_COMPATIBILITY.md) and the [user manual](docs/USER_MANUAL.md) for host-specific instructions and caveats.

## Quick start: native IDE agents

Native profiles are the recommended way to use the model and provider already configured in your IDE.

1. Use Python 3.11 or newer.
2. From the repository root, generate or refresh the IDE profiles:

   ```powershell
   python scripts\sync_ide_profiles.py
   ```

3. Open the project in a supported IDE and select **murasaki-boss** when the host requires explicit agent selection. Otherwise, follow the host-specific routing behavior documented in the [user manual](docs/USER_MANUAL.md).
4. Give the agent a concrete engineering task, including the desired outcome and any constraints. Murasaki's workflow guidance directs the agent to inspect the repository, implement the change, and verify it.

The generator creates profiles from the maintained sources in `agents/` and shared workflow guidance. It avoids overwriting unmanaged routing or configuration files when it detects a conflict. Review generated files and your IDE's own instructions before using them in an existing project.

## Downloadable IDE workspace bundle

A release workflow is included to build a single **Murasaki IDE workspace bundle** for Claude Code, Qoder, VS Code, Codex, OpenCode, and Antigravity. When this repository is hosted on GitHub and a matching version tag (for example, `v1.0.0`) is pushed, GitHub Actions verifies the project and attaches `murasaki-ide-workspace-<version>.zip` to that GitHub Release. Until the repository and release are published, there is no public download asset.

The ZIP contains the generated native agent profiles, workflow skills, shared instructions, an installer, and installation notes. Download the asset from the repository's **Releases** page, extract it, then run the included installer from your IDE project's root:

```powershell
Set-Location C:\path\to\your-project
python C:\path\to\Murasaki-IDE-Workspace\install.py
```

Use `--target-root C:\path\to\your-project` if you run the installer from another directory. The installer preserves user-owned files and reports conflicts instead of replacing existing instructions or profiles. Python 3.11+ is required only to run the installer; the native agents use the model already configured in your IDE. Select `murasaki-boss` when your IDE requires explicit agent selection. See [bundle installation notes](docs/USER_MANUAL.md#install-the-github-workspace-bundle).

This is a workspace-profile bundle, not a single universal IDE extension. The optional [Qoder CLI plugin](integrations/qoder/murasaki-plugin/README.md) remains a separate integration and has its own Python/MCP setup requirements.

## Optional Python CLI and MCP runtime

The Python runtime is separate from the native IDE profiles. It does **not** inherit the model selected in your IDE and does not select a provider by default. It includes an opt-in Chat Completions-compatible `ChatProvider`; you can also supply your own adapter through `MURASAKI_PROVIDER_FACTORY`.

Install the project from a local checkout:

```powershell
python -m pip install -e .
murasaki
```

`murasaki` opens the dark interactive terminal workspace; `murasaki tui` is the explicit equivalent. Use `murasaki tui --workspace C:\path\to\project` to open a specific project. The dashboard can browse agent profiles and saved sessions without a provider. Running a task requires a separately configured Python `ChatProvider` and does not inherit your IDE's selected model.

The CLI can also start the MCP server:

```powershell
murasaki mcp
```

The MCP server exposes tools to list agents, inspect a workspace, and run the coding team. Listing and inspection do not require a model provider; `run_coding_team` does. Configure the provider adapter with `MURASAKI_PROVIDER_FACTORY`, and use `MURASAKI_HOME` and `MURASAKI_WORKSPACE` to select the project and workspace as needed. Do not put credentials in source control. The [user manual](docs/USER_MANUAL.md) and [example MCP configuration](integrations/mcp.json) cover configuration and host setup in detail.

### Configure the built-in ChatProvider

The built-in adapter uses the OpenAI Chat Completions request/response format over HTTPS. It works with endpoints implementing that protocol and function calling; non-compatible endpoints can use a custom adapter. The provider is **opt-in** and needs a model ID and endpoint. A bearer API key is optional for local loopback services and is read from the process environment, never printed or stored by Murasaki.

Set these variables in the same shell that launches the CLI, or in the MCP server's host-managed environment:

```powershell
$env:MURASAKI_PROVIDER_FACTORY = "murasaki.providers.openai_compatible:create_provider"
$env:MURASAKI_CHAT_BASE_URL = "https://your-provider.example/v1"
$env:MURASAKI_CHAT_MODEL = "your-tool-capable-model"
# Set MURASAKI_CHAT_API_KEY through your local secret manager/environment.
murasaki run "Inspect this project and report its current state."
```

`MURASAKI_CHAT_TIMEOUT_SECONDS` is optional and defaults to `120`. The adapter requires HTTPS for non-local endpoints and rejects credentials embedded in URLs. A `.env` file is only a template in this project; it is not loaded automatically. For detailed CLI/MCP setup and a safe live smoke test, see [Python runtime provider setup](docs/USER_MANUAL.md#configure-the-python-chatprovider).

Useful commands:

| Command | Purpose |
| --- | --- |
| `murasaki` or `murasaki tui` | Open the interactive terminal workspace |
| `murasaki tui --workspace <path>` | Open the TUI for a specific project |
| `murasaki agents` | List the available agents |
| `murasaki run "<task>"` | Run a team workflow; requires a configured provider adapter |
| `murasaki mcp` | Start the MCP server |

The TUI supports Overview, Agents, and Sessions navigation, plus `Ctrl+1`, `Ctrl+2`, and `Ctrl+3`; use `Ctrl+Q` to exit. Its task composer reports workflow progress and the final verification state. The exact command options are available with `murasaki --help` and `murasaki run --help`. Python workflow settings, including task limits and parallelism, are documented in [long-run operations](docs/LONG_RUN_OPERATIONS.md).

## How the team works

**Murasaki Boss** is the engineering lead. It scopes a task, identifies constraints and acceptance criteria, coordinates relevant specialists, and keeps ownership of the end-to-end outcome. The 58 specialist roles provide focused support; they are not 58 always-running processes.

The optional Python workflow runtime can schedule dependent tasks, run independent work in parallel, preserve workflow state, and make a bounded recovery handoff when an agent fails or stops. Native IDE sessions rely on the host's available tools, subagent support, and durable-session features; those capabilities vary by IDE and are not universally guaranteed.

For code changes, the intended delivery loop is:

1. Inspect project instructions, current changes, and relevant code.
2. Establish scope and measurable acceptance criteria.
3. Implement the requested change while preserving unrelated work.
4. Run relevant tests, builds, or checks and fix issues caused by the change.
5. Review the final diff and distinguish verified results from assumptions or blocked checks.

See [workflow](docs/WORKFLOW.md), [team architecture](docs/TEAM_ARCHITECTURE.md), and [long-run operations](docs/LONG_RUN_OPERATIONS.md) for details.

## Security and control boundaries

Murasaki is designed to work on local project files, but it is not a security sandbox. Review agent changes and follow your IDE's permission controls.

- Native agent profiles use the model and credentials configured by the host; Murasaki does not embed provider credentials in them.
- The standalone Python runtime requires an explicitly configured provider adapter for model-backed workflows.
- Shell command execution and desktop GUI automation require explicit opt-in settings in the Python runtime.
- Workspace write permissions, command execution, GUI automation, and network behavior have distinct boundaries. Read [SECURITY.md](SECURITY.md) before enabling capabilities.
- Never commit API keys, tokens, local credential files, or private provider configuration.

## Verification and known limits

The latest local verification reported **72 tests passing** and Ruff passing, including headless TUI navigation and a workflow run with a deterministic test provider. The Python CLI and MCP `run_coding_team` paths were also exercised against a local HTTP test endpoint, including a tool-call round trip. These tests verify runtime wiring, **not** authentication or inference against a real external model; run a separate live test with your configured provider before relying on it. The downloadable workspace ZIP was also built and its installer/conflict handling tested locally. GitHub publication has not been verified; the current checkout has no Git remote configured. The benchmark harness self-test does not call a model and is **not** an accuracy benchmark. Murasaki does not currently claim a measured coding-accuracy percentage.

The recorded integration check confirmed OpenCode CLI 2.4.2 loaded the generated default-agent configuration and discovered all 34 Murasaki profiles. Other IDE integrations were not runtime-tested in that verification snapshot. Treat native profile generation and IDE runtime compatibility as separate checks.

Browser automation is not registered as a Murasaki agent tool. Installing the optional Playwright extra does not by itself give agents browser access. See the [accuracy benchmark notes](evals/ACCURACY_BENCHMARK.md) for the benchmark's current scope and limitations.

## Developer notes

### Set up a development environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

Run the focused project checks:

```powershell
python -m pytest -q
ruff check .
python evals\run_planning_benchmark.py --self-test
```

The benchmark self-test checks the harness without making model calls. It should not be reported as a model-quality result.

### Make and verify changes

- Treat `agents/` and the engineering constitution as the source for agent roles and shared workflow expectations. Generated IDE profiles should be refreshed with the relevant scripts rather than edited as the only copy.
- Check generated files, routing instructions, and IDE-specific configurations for conflicts before replacing anything in a user's workspace.
- Update the relevant manuals and [documentation index](docs/INDEX.md) when behavior, configuration, or supported-host status changes.
- Keep provider credentials out of tracked files and examples. Use environment-based local configuration and explain required opt-ins.
- Add or update tests for behavior changes, then report commands and their actual results. Do not present the planning harness self-test as an accuracy score.
- Keep compatibility claims evidence-based: successful profile generation does not prove that an IDE loaded or executed those profiles.

### Repository map

| Path | Contents |
| --- | --- |
| `agents/` | Maintained agent roles, Boss guidance, and engineering constitution |
| `agents/skills/` | Shared workflow and specialist skill sources |
| `scripts/` | IDE profile generation and project maintenance scripts |
| `integrations/` | MCP and IDE integration examples and configuration |
| `config/` | Python workflow settings |
| `docs/` | User, architecture, workflow, security, and compatibility documentation |
| `evals/` | Planning benchmark harness, scenarios, and evaluation notes |
| `tests/` | Automated test suite |

## Documentation

- [Documentation index](docs/INDEX.md)
- [Full user manual and IDE setup](docs/USER_MANUAL.md)
- [IDE compatibility and routing notes](docs/IDE_COMPATIBILITY.md)
- [Agent directory](docs/AGENT_DIRECTORY.md)
- [Workflow guide](docs/WORKFLOW.md)
- [Team architecture](docs/TEAM_ARCHITECTURE.md)
- [Long-run operations](docs/LONG_RUN_OPERATIONS.md)
- [Security policy and runtime boundaries](SECURITY.md)
- [Accuracy benchmark scope](evals/ACCURACY_BENCHMARK.md)

## License

Murasaki is distributed under the [MIT License](LICENSE).


## Workspace write safety

Python-runtime workspace writes are disabled by default. Enable them only with
`write_enabled = true` in `config/team.toml` and the explicit
`MURASAKI_WRITES_ENABLED=true` plus
`MURASAKI_WRITES_CONSENT=I_ALLOW_WORKSPACE_WRITES` process flags. The runtime
provides a read-only diff preview, atomic replacement, hash-verified backups,
and conservative rollback. See [Workspace write safety](docs/WRITE_SAFETY.md).

Run `python scripts/sync_ide_profiles.py` to regenerate native IDE profiles and
refresh the Qoder plugin from the source agent registry. The IDE workspace
bundle build invokes this sync step so generated integrations are refreshed
during packaging. CI runs the sync and validates the generated Qoder/native
role coverage before tests.


## Agent evaluation

The repeatable quality suite includes seeded implementation, test-quality,
review, false-pass, recovery, and adversarial cases. Run actual workflows with
a configured provider using `python evals/run_agent_quality_suite.py`; writes
and commands require explicit flags. Review the captured evidence, then score
annotated records with `python evals/agent_quality_suite.py`. The scorecard
does not substitute for independent evidence review.
