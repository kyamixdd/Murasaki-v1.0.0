# Requirement-to-Evidence Verification Protocol

> Project version: 1.0.0 · Updated: 2026-11-28

## Gate sequence
1. Baseline: record Git status, project instructions, existing tests/build, and current behavior. For IDE routing changes, identify the host, session, and project instruction/configuration file actually loaded.
2. Requirements: stable REQ IDs, observable acceptance criteria, and a named verification method.
3. Change: every changed file is mapped to requirement IDs; scope is reviewed.
4. Tests: add regression tests first where practical; run focused and broad suites after final edits.
5. Independent review: a different specialist checks the diff and acceptance mapping.
6. Final verification: verifier reads actual command output/artifacts and marks each criterion.
7. Release: separate human-authorized decision; no release actions by default.

Generated profile presence or a default-agent config file is not proof that the host activated the Boss. Confirm the host's active agent/session for runtime claims. OpenCode's `default_agent` applies to a new session that has no saved agent selection; existing sessions may retain their prior agent.

## Evidence states
- PASS: executed; objective evidence meets criterion.
- FAIL: executed; criterion not met.
- BLOCKED: execution prevented by missing permission/tool/dependency/environment.
- NOT RUN: not attempted.
- INCONCLUSIVE: evidence does not establish outcome.

An agent's narrative, code generation, static reasoning, or screenshot alone is not sufficient to mark the whole feature PASS. A release is NOT VERIFIED if any critical criterion lacks evidence, a required test is missing, or a critical/high review finding remains open.

## Visual interaction acceptance checklist
- App launched from documented command and reached expected state.
- Tested actual interactions (not just screenshot appearance).
- Captured before/after evidence in workspace artifacts.
- Verified visible result, navigation, validation, persistence, and failure states as applicable.
- Repeated at narrow/medium/wide viewport for responsive web UI.
- Checked keyboard/focus and accessible labels for critical paths.
- Reported device/OS/display scale, test data, and limitations.

## Security and integration evidence

- Verify both secure defaults and explicit opt-in behavior for Python command execution and desktop automation.
- Treat provider adapters as executable code; record their configuration without exposing credentials.
- Distinguish Python CLI/MCP evidence from IDE-native behavior. MCP server startup or tool listing does not prove that `run_coding_team` can execute without a provider adapter.
- Record each IDE/version/harness and whether the result was static validation, profile discovery, or an end-to-end task. Do not generalize one host's result to the other supported IDEs.
