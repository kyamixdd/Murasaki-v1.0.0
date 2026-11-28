# CLI Workflow and Responsibility

1. The Boss inspects the project and plans a bounded task graph.
2. The planner validates agent IDs and dependency references against the registered specialist team.
3. Ready tasks run concurrently up to the configured limit; dependent tasks wait.
4. Specialists use the CLI runtime's workspace tools: list/read/search/preview/write/rollback, memory, and consent-gated command or desktop actions.
5. Results are collected with explicit task IDs, requirement IDs, evidence, and failure states.
6. Code-change plans include a testing task and independent `code_reviewer` task when configured gates require them.
7. Agent task execution is not acceptance verification. The runtime preserves `NOT_VERIFIED` until a human or separate verifier confirms evidence.
8. Exceptions, interrupted tasks, tool-round exhaustion, or non-pass reports receive one bounded recovery handoff with checkpoint and tool evidence.
9. For implementation requests, the Boss owns integration through implementation, tests, review, in-scope repairs, and a truthful final report.

## Safety defaults

- Workspace writes are disabled by default in `config/team.toml`; enabling them also requires explicit local consent.
- File paths are confined to the configured workspace and task writes must match assigned requirements and declared paths.
- Sensitive filename/path filtering is useful but not comprehensive secret detection.
- Command execution requires both `MURASAKI_COMMANDS_ENABLED=true` and `MURASAKI_COMMANDS_CONSENT=I_ALLOW_WORKSPACE_COMMANDS`. Commands use an executable allowlist and `shell=False`; this is not an OS sandbox.
- Deployments, publishing, real-money execution, and external destructive actions require human authorization.
- Use a disposable branch/worktree and backups for important projects.

## Reliability and task continuity

The checked-in defaults are six concurrent agents, 12 tool rounds per agent, and 20 plan tasks. Runtime concurrency is capped at eight and plan size at 20. Independent review and tests for code changes are required by default. A failed/interrupted task receives one bounded recovery handoff; recovery does not loop. These limits reduce risk but do not guarantee perfect reasoning. Use deterministic tests, static analysis, independent review, and human release approval.
