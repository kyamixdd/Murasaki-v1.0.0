# Requirement-to-Evidence Verification Protocol

## Gate sequence
1. Baseline: record git status, project instructions, existing tests/build, and current behavior.
2. Requirements: stable REQ IDs, observable acceptance criteria, and a named verification method.
3. Change: every changed file is mapped to requirement IDs; scope is reviewed.
4. Tests: add regression tests first where practical; run focused and broad suites after final edits.
5. Independent review: a different specialist checks the diff and acceptance mapping.
6. Final verification: verifier reads actual command output/artifacts and marks each criterion.
7. Release: separate human-authorized decision; no release actions by default.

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
