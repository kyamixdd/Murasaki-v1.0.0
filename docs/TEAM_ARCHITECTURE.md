# Team Architecture and Operating Model

Murasaki is a CLI-first engineering runtime. The Boss coordinates the canonical specialist role prompts in `agents/`; the Python registry discovers the roles and the engine assigns only the specialists needed for each task.

## Runtime components

- **CLI:** `murasaki` provides task execution, specialist listing/inspection, session resume, and the optional MCP server command.
- **Boss and specialists:** role prompts, Engineering Constitution, and operational skills remain under `agents/`. They are the core product data, not generated editor integrations.
- **Engine:** plans requirement-tagged work, validates dependencies, runs eligible tasks, records checkpoints, and routes bounded recovery.
- **Provider:** the CLI uses an explicitly configured provider adapter. It does not inherit a model or credentials from another application.
- **Workspace:** file operations are scoped to the selected project and guarded by configured write consent and task ownership.
- **MCP:** optional protocol adapter that exposes the same CLI runtime to MCP clients.

## Delivery stages

1. Intake and baseline
2. Requirement ledger and acceptance criteria
3. Architecture and task graph
4. Specialist execution with requirement-tagged file writes
5. Automated tests/build/static checks
6. Independent review after implementation and initial checks, followed by in-scope defect resolution and re-verification
7. Evidence-based final verification
8. Human release decision

## Task and verification rules

Specialist roles are capabilities, not always-running processes. The Boss selects relevant roles, creates dependency-aware work packages, and runs independent work concurrently only when declared file ownership does not overlap. Each specialist receives its role playbook, shared engineering constitution, assigned requirements, and dependency results.

Tasks with overlapping declared file paths are serialized. Dependencies must reference known task IDs, and cycles are rejected. The configured concurrency is six; runtime concurrency is capped at eight. Code-change plans require tests and independent review when the quality gates are enabled.

Agent-reported completion is not release readiness. The runtime retains `NOT_VERIFIED` until acceptance criteria have independent evidence. A human or separate verifier must confirm actual behavior.

## Desktop and visual testing

The optional desktop adapter is a CLI runtime capability, not a graphical Murasaki application. It is locally consent-gated and supports launching a specific executable, bounded pointer/keyboard actions, and screenshot capture. Screenshots are sent to the configured provider only when image content is supported. Murasaki does not include a built-in browser agent; use project Playwright tests or an explicitly configured external tool.
