# Murasaki v1.0.0

I built Murasaki to give my software projects a coordinated engineering workflow instead of relying on one coding agent to plan, edit, test, and approve its own work.

Murasaki is a local-first developer tool with one Boss Agent, 30 Japanese-named specialists, persistent project notes, resumable workflow checkpoints, MCP tools, and optional desktop/browser test adapters. I use it as an engineering team that works against a project workspace and reports evidence for the changes it makes.

## What I want this release to do

- Turn my request into requirements, acceptance criteria, and a dependency-aware task plan.
- Assign each task to a specialist with a role-specific playbook.
- Keep important project decisions, constraints, discoveries, and session checkpoints on disk.
- Make small, reviewable changes and avoid unrelated rewrites.
- Run tests and independent review before reporting a task as complete.
- Keep release readiness `NOT_VERIFIED` until the required evidence exists.
- Let me resume a named workflow after interruption.
- Support local models through an OpenAI-compatible endpoint, including Ollama.
- Provide optional GUI and browser automation for controlled testing.

I do not treat a model's confidence or a task summary as proof. I check the diff, commands, test results, and acceptance evidence.

## Team

The Boss Agent is **紫 (Murasaki)**. The 30 specialist agents each have a Japanese name and a defined engineering discipline. Their role files are in `agents/`; the shared rules are in `agents/ENGINEERING_CONSTITUTION.md`.

The team includes product analysis, architecture, technical leadership, frontend, backend, APIs, databases, data engineering, ML, desktop, mobile, UX, accessibility, unit/integration/E2E testing, QA, debugging, code review, security, privacy, reliability, performance, DevOps, release verification, release management, documentation, refactoring, and research.

## IDE and editor compatibility

I provide Murasaki through **MCP and a command-line interface**, not as one universal native extension. That is the most portable integration surface I can maintain across different editor ecosystems.

Murasaki can be connected to IDEs or coding environments that support a compatible MCP client or can launch a local process. I include configuration examples for MCP-based clients and selected environments in `integrations/`.

I cannot honestly promise a native plugin for literally every IDE. Some editors do not expose an extension API, do not support MCP, or require a separately packaged extension. If an IDE needs a native extension, it will need its own adapter. The core server and CLI are intended to remain reusable by those adapters.

## Install

I use Python 3.11 or newer.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

The main command is:

```powershell
murasaki agents
murasaki run "Inspect the project, implement the requested change, test it, and report evidence"
murasaki mcp
```

The old `agentforge-team` command remains as a compatibility alias for existing local setups.

## Local model

I can point Murasaki at Ollama or another OpenAI-compatible endpoint in `config/team.toml`.

```toml
[provider]
base_url = "http://localhost:11434/v1"
model = "your-model-name"
api_key_env = "OPENAI_API_KEY"
```

I can override the model for a session:

```powershell
$env:MURASAKI_MODEL = "your-model-name"
```

Use a model with dependable tool calling and enough context for the task. Smaller local models may produce incomplete plans or malformed tool arguments. Murasaki validates plans and should stop rather than silently accept invalid work.

## Persistent project memory

Murasaki stores explicit project notes and workflow checkpoints under `.murasaki/` in the configured project workspace:

- `memory.jsonl` — decisions, constraints, verified findings, bugs, and handoffs.
- `sessions/` — workflow plans and progress for resuming work.

Memory is a working project journal, not unlimited perfect recall. I expect agents to verify old notes against the current repository before relying on them. Review and clean stale notes when architecture or project requirements change.

See `docs/LONG_RUN_OPERATIONS.md` for session recovery and memory practices.

## Testing

I install the browser adapter when I need browser-based checks:

```powershell
python -m pip install -e ".[browser]"
playwright install chromium
```

For desktop GUI automation:

```powershell
python -m pip install -e ".[desktop]"
```

I read `docs/DESKTOP_TESTING.md` before enabling it. GUI automation is off by default and requires explicit local opt-in. It is not unrestricted control of the operating system and should run in a dedicated test account, VM, or disposable environment.

## Quality and release checks

```powershell
python -m compileall -q src tests
python -m pytest -q
```

I use `docs/VERIFICATION_PROTOCOL.md` to decide whether a change is verified. A passing test suite does not prove every behavior is correct; I also check requirements, changed files, compatibility, and independent review.

## Security boundaries

- Workspace-confined file access.
- Secret-file writes are blocked.
- Commands use an allowlist and run without a shell.
- Destructive Git and release actions are restricted.
- Commit, push, merge, deployment, publishing, and production actions require my approval.
- GUI automation requires explicit opt-in.

These safeguards reduce risk but are not a complete OS sandbox. For sensitive work, I use a non-admin account and a disposable VM or Windows Sandbox.

## Repository layout

- `agents/` — Boss instructions, specialist playbooks, and engineering rules.
- `src/murasaki/` — Python runtime and MCP server. The Python package and CLI use the Murasaki name.
- `integrations/` — IDE/client configuration examples.
- `config/` — team and provider configuration.
- `docs/` — setup, safety, desktop testing, verification, and long-run operation.
- `evals/` — evaluation scenarios and accuracy benchmark protocol.
- `tests/` — automated tests.

## Accuracy

I aim for high reliability, but I do not advertise a guaranteed 99% accuracy rate. I will only publish an accuracy figure after running a defined benchmark with a disclosed sample size, pass criteria, failures, and limitations.
