# Long-Run Operations and Recovery

> Project version: 1.0.0 · Updated: 2026-11-28

## Durable storage
- `.murasaki/memory.jsonl`: append-only explicit notes and decisions.
- `.murasaki/sessions/<session-id>.json`: atomic checkpoint for plan, completed/pending work, failures, task progress, redacted tool evidence, recovery attempts, and status.
- `.murasaki/` is local project state; review before sharing it. Add it to `.gitignore` by default unless the team intentionally versions sanitized project memory.

## Recommended session protocol
1. Start with `git status`, current branch, and baseline checks.
2. Resume a known session ID when continuing; reconcile checkpoint with current repository state.
3. Retrieve memory using the task's key terms.
4. Save a note after validated discovery, architecture decisions, reproduced bugs, and important failures.
5. Checkpoint after each batch, not only at the end.
6. Stop safely when context budget is low: write handoff with next action and evidence.
7. On restart, inspect current files/diff before trusting stored state.
8. A running task with saved progress is reassigned to `recovery_specialist`; it must inspect partial edits and continue from the handoff, not blindly repeat the task.
9. For implementation work, keep analysis, planning, and progress updates inside the delivery flow. Complete the code change and checks before the final review; integrate in-scope review findings and re-verify instead of ending at an interim opinion.
10. A blocker should hold only dependent tasks by default. Continue unrelated ready work, while preserving the blocked task's checkpoint and exact next action. Set `workflow.stop_on_blocker = true` only when a project requires fail-fast behavior.

## Memory quality rules
- Store concise, atomic notes, one fact or decision per note.
- Include source and confidence in content when the note is not directly verified.
- Mark stale assumptions; supersede rather than silently rewrite.
- Do not store credentials or private data.
- Memory retrieval is lexical ranking, not perfect semantic recall. Rephrase queries and inspect the retrieved note before relying on it.

## Long-running reliability
- Use bounded task batches and bounded tool rounds.
- Set explicit task timeouts and retry budgets.
- Never retry an identical failure indefinitely.
- Recovery is limited to one handoff per task. An interrupted recovery resumes that same attempt; if it reports failure or the attempt is exhausted, preserve the blocker and resume only after human review or a new approved plan.
- Preserve logs and artifacts for failures.
- Stop before destructive operations, external publishing, billing, or production deployment unless explicitly approved.
- Final release requires independent evidence for every mandatory acceptance criterion.
- CLI runs are bounded by configured provider, tool-round, task, concurrency, and recovery limits. The CLI is not an always-running background service and does not guarantee unattended completion.
