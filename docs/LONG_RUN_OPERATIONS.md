# Long-Run Operations and Recovery

## Durable storage
- `.murasaki/memory.jsonl`: append-only explicit notes and decisions.
- `.murasaki/sessions/<session-id>.json`: atomic checkpoint for plan, completed/pending work, failures, and status.
- `.murasaki/` is local project state; review before sharing it. Add it to `.gitignore` by default unless the team intentionally versions sanitized project memory.

## Recommended session protocol
1. Start with `git status`, current branch, and baseline checks.
2. Resume a known session ID when continuing; reconcile checkpoint with current repository state.
3. Retrieve memory using the task's key terms.
4. Save a note after validated discovery, architecture decisions, reproduced bugs, and important failures.
5. Checkpoint after each batch, not only at the end.
6. Stop safely when context budget is low: write handoff with next action and evidence.
7. On restart, inspect current files/diff before trusting stored state.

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
- Preserve logs and artifacts for failures.
- Stop before destructive operations, external publishing, billing, or production deployment unless explicitly approved.
- Final release requires independent evidence for every mandatory acceptance criterion.
