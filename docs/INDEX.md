# Murasaki Documentation

> Project version: 1.0.0 · Updated: 2026-11-28

This index maps the project documentation to the implementation and states what has and has not been verified. Python workflow limits are configured in `config/team.toml`; IDE-native routing is generated from `agents/skills/murasaki-workflow/ROUTING.md` and remains subject to each host's behavior.

## Start here

| Document | Purpose |
|---|---|
| [README](../README.md) | Project overview, quick start, downloadable workspace bundle, provider separation, and security summary |
| [User Manual](USER_MANUAL.md) | Install the GitHub workspace bundle or generate profiles and configure all six supported IDEs |
| [IDE Compatibility](IDE_COMPATIBILITY.md) | Host-by-host profiles, routing limits, and runtime verification scope |
| [Workflow](WORKFLOW.md) | Task intake, execution, review, recovery, and safety defaults |
| [Agent Directory](AGENT_DIRECTORY.md) | Boss and 58 specialist role identifiers |

## Operations and verification

| Document | Purpose |
|---|---|
| [Team Architecture](TEAM_ARCHITECTURE.md) | Runtime topology, task boundaries, parallelism, and host activation model |
| [Long-Run Operations](LONG_RUN_OPERATIONS.md) | Checkpoints, local memory, interruption, recovery, and continuation |
| [Verification Protocol](VERIFICATION_PROTOCOL.md) | Requirement-to-evidence gates and testing status definitions |
| [Quality Scorecard](QUALITY_SCORECARD.md) | Evidence-based release-readiness categories and finding severity |
| [Desktop Testing](DESKTOP_TESTING.md) | Consent-gated GUI setup, limitations, and safe test practice |
| [Security Policy](../SECURITY.md) | Reporting, threat boundaries, command/GUI opt-ins, and secure use |

## Integration references

- [Claude Code and MCP setup](../integrations/claude-code.md)
- [VS Code native agents](../integrations/vscode.md)
- [Qoder CLI plugin setup](../integrations/qoder/murasaki-plugin/README.md)
- Downloadable all-IDE workspace bundle installation is covered in the [User Manual](USER_MANUAL.md#install-the-github-workspace-bundle).
- [Planning benchmark protocol](../evals/ACCURACY_BENCHMARK.md) and [scenarios](../evals/SCENARIOS.md)

## Verification snapshot

- Project version is `1.0.0`; Python package requires Python 3.11 or newer.
- The repository includes automated tests for workflow behavior, generated profiles, provider adapters, CLI/MCP runtime integration, Qoder packaging, and MCP startup.
- OpenCode CLI 2.4.2 listed all 34 generated profiles, and its debug configuration loaded `default_agent: murasaki-boss`.
- Current workspace verification: `python -m pytest -q` — 68 passed; `ruff check .` — passed; provider CLI/MCP wiring was tested against a local HTTP endpoint, and the Murasaki IDE workspace ZIP was built and its installer tests passed locally.
- A real external provider request is not verified: no provider credentials or running local model are configured in this workspace.
- GitHub release publication is not verified for this checkout; no Git remote is configured. The release workflow attaches the ZIP when a matching version tag is pushed to GitHub.
- The benchmark harness `--self-test` was previously verified without model calls; it is not an accuracy result.
- VS Code 1.148.0 is installed, but the agent picker and automatic routing were not runtime-tested.
- Claude Code, Qoder CLI/desktop picker, Codex CLI, and Antigravity were not runtime-tested in this workspace.
- Generated instructions and profile presence are not proof of end-to-end behavior. See [IDE Compatibility](IDE_COMPATIBILITY.md) for per-host limitations.
