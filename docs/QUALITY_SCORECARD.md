# Engineering Quality Scorecard

> Project version: 1.0.0 · Updated: 2026-11-28

A release verifier should assess each category with evidence, not agent confidence.

| Category | Evidence expected |
|---|---|
| Requirement fidelity | Every REQ ID mapped to code/tests/docs and acceptance results |
| Correctness | Focused, regression, boundary, and negative tests |
| Integration | API/schema compatibility and cross-module tests |
| Security/privacy | Threat review, authz checks, secret handling, dependency findings |
| UX/accessibility | Real user journey, keyboard/focus, responsive viewports, error states |
| Reliability | Timeouts, retries, recovery, persistence, graceful failure |
| Performance | Baseline and measured comparison when performance is in scope |
| Maintainability | Diff scope, conventions, types, readable design, no avoidable duplication |
| Delivery | Clean install, reproducible build, documented setup, rollback notes |
| IDE integration | Profile discovery, actual active-agent behavior, host version/account, model/permission boundaries |

## Finding severity

- **Critical:** exploitable security issue, data loss, financial harm, or core system unusable.
- **High:** major requirement failure, severe regression, broken critical workflow, or unsafe authorization.
- **Medium:** important edge-case failure, accessibility gap, significant usability issue.
- **Low:** minor polish, non-blocking documentation or maintainability issue.

READY requires no open critical/high findings and objective evidence for every critical acceptance criterion. Otherwise report PARTIAL, NOT READY, or BLOCKED with explicit reasons.

For multi-IDE claims, report static profile generation and each runtime-tested host separately. A configured routing instruction or default agent is not evidence that every host honored it.
