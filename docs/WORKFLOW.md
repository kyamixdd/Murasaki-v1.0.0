# Workflow and responsibility

1. Boss Agent inspects and plans a bounded task graph.
2. Planner validates agent IDs and dependency references.
3. Ready tasks run concurrently up to the configured limit; dependency tasks wait.
4. Specialist agents use workspace tools: list/read/search/write and allowlisted single commands.
5. Results are collected with explicit task IDs and failure states.
6. Review/test/verifier tasks should be included in the plan for code changes.
7. The final response must distinguish agent claims from verified command output.

## Safety defaults

- File writes are limited to the configured workspace.
- Secret files are protected from direct write.
- Shell operators and arbitrary executable names are blocked.
- Git commit/push/merge/reset/clean/checkout/switch/tag are blocked.
- Deployments, publishing, real-money execution, and external destructive actions are out of scope.
- Use a disposable branch/worktree and backups for important projects.

## Reliability

The framework uses bounded tool rounds, bounded plan size, dependency validation, bounded concurrency, and explicit partial/failure results. These reduce risk but do not guarantee perfect reasoning. Use deterministic tests, static analysis, independent review, and human release approval.
