# Workflow and responsibility

> Project version: 1.0.0 · Updated: 2026-11-28

1. Boss Agent inspects and plans a bounded task graph.
2. Planner validates agent IDs and dependency references.
3. Ready tasks run concurrently up to the configured limit; dependency tasks wait.
4. Specialist agents use workspace tools: list/read/search/write and allowlisted single commands. Python-runtime command execution is disabled by default and requires explicit local consent. Native IDE commands use the host's permission system.
5. Results are collected with explicit task IDs and failure states.
6. Code-change plans must include a dedicated testing task and an independent `code_reviewer` task when the configured gates require them.
7. Agent task execution is not acceptance verification. The runtime returns `awaiting_verification` until a human or separate verifier confirms the evidence; it never equates agent claims with a verified release.
8. A task exception, interrupted task on resume, tool-round exhaustion, or explicit non-pass report is handed to `recovery_specialist` once with its latest checkpoint and tool evidence. Recovery inspects current files before continuing; it cannot bypass permissions or mark release readiness.
9. For implementation requests, analysis and planning are not terminal outcomes. The Boss owns integration through implementation, tests, end-of-work review, in-scope repairs, and a truthful final report. Review is scheduled after the code work it reviews, not as an unsolicited mid-task interruption.

## Safety defaults

- Python-runtime file paths are confined to the configured workspace, and task writes must match assigned requirement IDs and declared paths.
- Common sensitive filename/path patterns are blocked from direct read/write; the filter is not comprehensive secret detection.
- Python-runtime command execution is off unless both `MURASAKI_COMMANDS_ENABLED=true` and `MURASAKI_COMMANDS_CONSENT=I_ALLOW_WORKSPACE_COMMANDS` are set. Enabled commands use an executable allowlist and `shell=False`; this is not an OS sandbox.
- The Python adapter blocks `git commit`, `push`, `merge`, `reset`, `clean`, `checkout`, `switch`, and `tag` via its command tool. Native IDE tools are subject to host permissions and may have different controls.
- Deployments, publishing, real-money execution, and external destructive actions require human authorization.
- Use a disposable branch/worktree and backups for important projects.

## Reliability and task continuity

The checked-in Python defaults in `config/team.toml` are 6 concurrent agents, 12 tool rounds per agent, and 20 plan tasks. The runtime caps concurrency at 8 and plan size at 20. Independent review and tests for code changes are required by default; `workflow.stop_on_blocker = false` lets independent ready work continue while dependents wait. A failed/interrupted task receives one bounded recovery handoff; interrupted recovery does not loop. These limits reduce risk but do not guarantee perfect reasoning. Use deterministic tests, static analysis, independent review, and human release approval.

IDE-native routing is separate from these Python workflow settings. The generated project instructions/defaults request the Boss for new work where the host supports it; they do not run a background listener or override the IDE's own agent selection and permissions.
