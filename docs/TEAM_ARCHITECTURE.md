# Team Architecture and Operating Model

## Team topology

The 30 specialist agents are capability roles, not 30 independent always-running processes. The Boss selects relevant specialists per task, creates dependency-aware work packages, and runs independent work concurrently when declared file ownership does not overlap. Each specialist receives its role playbook, shared engineering constitution, assigned requirements, and dependency results.

## Delivery stages

1. Intake and baseline
2. Requirement ledger and acceptance criteria
3. Architecture and task graph
4. Specialist execution with requirement-tagged file writes
5. Automated tests/build/static checks
6. Independent review and defect resolution
7. Evidence-based final verification
8. Human release decision

## Why task completion is not release readiness

An agent may misunderstand a request, generate incorrect tests, or misread tool output. The engine therefore labels results as agent-reported, returns write hashes and requirement IDs, and keeps release status `NOT_VERIFIED`. A human or separately configured verification process must confirm criteria against actual behavior.

## Parallelism rules

- Tasks with overlapping declared file paths are serialized.
- Tasks with no declared file paths are run alone.
- Dependencies must reference known task IDs.
- Cycles are rejected before execution.
- Parallelism is bounded (maximum 8 at runtime).
- A specialist should never edit a shared interface without communicating the contract and dependency to the Boss.

## Desktop and visual testing

The GUI adapter is opt-in and locally consent-gated. It supports real pointer/keyboard actions and screenshot capture. Screenshots are sent to the provider as image content only if the configured model/provider supports vision. Use Playwright for browser apps where possible because DOM assertions, selectors, viewport control, and repeatability are more reliable than raw coordinates.
