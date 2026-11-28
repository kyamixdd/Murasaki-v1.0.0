---
name: murasaki-workflow
description: Use Murasaki's engineering roles for multi-step software work that needs planning, implementation, testing, review, and reliable handoff.
---

# Murasaki workflow

For substantial software engineering work:

1. Use the `murasaki-boss` profile to establish scope, constraints, measurable acceptance criteria, and a bounded task plan. For build/fix/improve requests, do not stop at an analysis or plan.
2. Inspect the current repository state, instructions, uncommitted changes, relevant implementation, and baseline checks before editing.
3. Delegate only bounded work to the specialist profiles that fit the task. Keep overlapping file ownership sequential and record dependencies.
4. Preserve progress in the host session's durable task facility when available. Otherwise, write concise handoff/checkpoint notes in the project only when appropriate and safe.
5. Verify behavior with actual tests, builds, or commands. Schedule review after implementation and initial checks, fix in-scope findings, and rerun affected checks. Distinguish verified results from claims, assumptions, and blocked checks.
6. On interruption, inspect current files and prior evidence before resuming. Use `recovery_specialist` for a bounded recovery handoff; do not blindly repeat work or loop retries.
7. If a task blocks, continue independent ready work and hold only its dependents. Do not stop a safe implementation task for an unsolicited opinion or approval between ordinary steps.

Use the model, tools, permissions, and workspace selected by the current IDE. Native agent profiles do not configure an API endpoint or credentials. A separately launched Murasaki Python CLI/MCP process cannot inherit the IDE chat model; its `run_coding_team` tool requires an explicitly configured provider adapter. Native IDE agents are the default workflow when you want the IDE's selected model.
