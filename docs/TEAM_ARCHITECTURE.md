# Team Architecture and Operating Model

Murasaki is a CLI-first engineering runtime. Its primary user interface is a Textual terminal application; direct CLI commands and an optional MCP adapter expose the same runtime. The Boss coordinates the canonical specialist prompts under `agents/`.

## Runtime components

- **TUI:** `src/murasaki/tui.py` provides the monochrome terminal command center, task input, specialist directory/search views, and local diagnostics.
- **CLI:** `src/murasaki/cli/` contains the entry point, command handlers, and output helpers. `murasaki` launches the TUI by default; direct `run`, `agents`, `config`, `session`, `verify`, and `mcp` commands are available.
- **Boss and specialists:** `agents/BOSS.md`, 58 specialist role prompts, the Engineering Constitution, and operational skills. These files are the source of truth, not generated IDE integrations.
- **Registry:** discovers role markdown files and constructs the specialist directory.
- **Core:** `src/murasaki/core/` contains the engine, orchestration facade, task records, and verification ledger. It plans requirement-tagged work, validates dependencies, runs eligible tasks, records checkpoints, and routes bounded recovery.
- **Providers:** `src/murasaki/providers/` contains provider contracts and adapters. Provider selection is explicit; credentials and model selection are not inherited from another application.
- **Workspace:** `src/murasaki/workspace/` contains project-scoped file operations guarded by configuration and explicit process consent.
- **Memory:** `src/murasaki/memory/` contains the local project journal and resumable checkpoints.
- **Verification:** `src/murasaki/core/verification.py` models independent evidence states; agent-reported completion is not a release pass.
- **MCP:** optional protocol adapter exposing workflow and workspace tools to MCP-compatible hosts.
- **Desktop adapter:** optional, separately consent-gated local GUI interaction for visual testing.

## Delivery stages

1. Intake and baseline inspection.
2. Requirement ledger and observable acceptance criteria.
3. Architecture and dependency-aware task graph.
4. Specialist execution with requirement-tagged file writes.
5. Automated tests, builds, and static checks.
6. Independent review after implementation and initial checks.
7. Resolve in-scope review findings and re-run affected verification.
8. Evidence-based final verification.
9. Human release decision.

## Task and verification rules

Specialist roles are capabilities selected for a task, not always-running processes. The Boss selects relevant roles and creates dependency-aware work packages. Independent work may run concurrently only when declared file ownership does not overlap.

Tasks with overlapping declared file paths are serialized. Dependencies must reference known task IDs; cycles are rejected. Concurrency, plan size, tool rounds, and recovery attempts are bounded by configuration and runtime caps. Code-change plans require tests and independent review when quality gates are enabled.

Agent-reported completion is not acceptance verification. The runtime must retain `NOT_VERIFIED` until a human or separate verifier confirms objective evidence.

## TUI scope

The TUI is a terminal interface, not a graphical desktop application. Its current menu includes workflow entry, specialist browsing/search/filtering, role-category views, local configuration display, and basic diagnostics. It does not currently provide a complete settings editor, live performance dashboard, visual workflow graph, or arbitrary interactive project file browser.

## Desktop and visual testing

The optional desktop adapter is a CLI runtime capability, not a graphical Murasaki application. It is disabled by default and requires explicit local consent. It supports launching a specific executable, bounded pointer/keyboard actions, and screenshot capture. Screenshots can be passed to the configured provider when image content is supported. Browser testing is not a built-in autonomous browser product; use Playwright in the target project or a separately configured tool.

## IDE integration status

Native IDE profiles, editor plugins, IDE-specific agent copies, and editor configuration generation have been removed from the current architecture. Murasaki's specialist team runs through its own CLI runtime.
