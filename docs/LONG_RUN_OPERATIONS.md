# Long-Run Operations and Recovery

Murasaki is a bounded CLI workflow runtime. The TUI is an interactive front end; it does not turn the process into a background service or guarantee unattended completion.

## Durable storage

- `.murasaki/memory.jsonl`: append-only explicit notes and decisions.
- `.murasaki/sessions/<session-id>.json`: atomic workflow checkpoint containing plan/progress, pending work, failures, task state, tool evidence, recovery attempts, and status.
- `.murasaki/` is local project state. Review it before sharing and keep it out of source control unless sanitized project memory is intentionally versioned.

## Recommended session protocol

1. Start with `git status`, current branch, project instructions, and baseline checks.
2. Resume a known session ID when continuing; reconcile its checkpoint with current repository state.
3. Retrieve memory using task-specific terms and inspect the returned notes before relying on them.
4. Save concise notes after validated discovery, architecture decisions, reproduced bugs, and important failures.
5. Checkpoint after each bounded batch, not only at the end.
6. Stop safely when context or execution budget is low; preserve a handoff with the next action and evidence.
7. On restart, inspect current files and diffs before trusting stored state.
8. A running task with saved progress is reassigned to `recovery_specialist`; it must inspect partial edits and continue from the handoff rather than blindly repeat the task.
9. Keep implementation, integration, tests, review, in-scope repairs, and re-verification within the delivery flow.
10. A blocker should hold dependent tasks by default. Continue unrelated ready work unless fail-fast behavior is explicitly configured.
11. Stop before destructive operations, external publishing, billing, deployment, or production changes unless explicitly approved.

## Memory quality rules

- Store concise, atomic notes, one fact or decision per note.
- Include source and confidence when a note is not directly verified.
- Mark stale assumptions and supersede them rather than silently rewriting history.
- Do not store credentials or private data.
- Memory retrieval is lexical ranking, not perfect semantic recall.

## Long-running reliability

Task batches, provider calls, tool rounds, plan size, concurrency, and recovery attempts are bounded. Never retry an identical failure indefinitely. Preserve logs and artifacts for failures. Recovery is limited to one handoff per task; if it fails or is exhausted, preserve the blocker for human review or a new approved plan.

The TUI can display workflow output during an active process, but closing the process ends that interactive run unless a checkpoint was saved. Use the reported session ID to resume. Final release requires independent evidence for every mandatory acceptance criterion and a human release decision.
