# Team Architecture and Operating Model

> Project version: 1.0.0 · Updated: 2026-11-28

## Team topology

The 33 specialist agents are capability roles, not 33 independent always-running processes. The Boss selects relevant specialists per task, creates dependency-aware work packages, and runs independent work concurrently when declared file ownership does not overlap. Each specialist receives its role playbook, shared engineering constitution, assigned requirements, and dependency results. The AI engineering and project-structure roles are normal selectable specialists; `recovery_specialist` is reserved for bounded runtime reassignment after task failure or interruption.

## Delivery stages

1. Intake and baseline
2. Requirement ledger and acceptance criteria
3. Architecture and task graph
4. Specialist execution with requirement-tagged file writes
5. Automated tests/build/static checks
6. Independent review after implementation and initial checks, followed by in-scope defect resolution and re-verification
7. Evidence-based final verification
8. Human release decision

For implementation requests, intake and architecture are preparation rather than terminal responses. The Boss remains responsible for integrating specialist output through the final verification; a review report is a gate to act on, not a reason to abandon the requested work.

## Why task completion is not release readiness

An agent may misunderstand a request, generate incorrect tests, or misread tool output. The engine therefore labels results as agent-reported, returns write hashes and requirement IDs, and keeps release status `NOT_VERIFIED`. A human or separately configured verification process must confirm criteria against actual behavior.

## Parallelism rules

- Tasks with overlapping declared file paths are serialized, and file writes are limited to the exact paths declared for that task.
- Tasks with no declared file paths are run alone.
- Dependencies must reference known task IDs.
- Cycles are rejected before execution.
- The checked-in Python config allows 6 concurrent agents; the runtime enforces a hard maximum of 8.
- A specialist should never edit a shared interface without communicating the contract and dependency to the Boss.

## Desktop and visual testing

The GUI adapter is opt-in and locally consent-gated. It supports real pointer/keyboard actions and screenshot capture. Screenshots are sent to the provider as image content only if the configured model/provider supports vision. Murasaki does not currently register browser tools; use a separate browser-capable MCP client or run project Playwright tests through an explicitly enabled command environment.

## Host activation

IDE-native agent profiles are loaded by the host. Generated project instructions request Boss-led work in instruction-aware hosts, while the OpenCode workspace configuration selects the Boss for new sessions. Other hosts may require explicit agent selection or invocation. These files are not a daemon and cannot bypass host permissions or guarantee that a model follows an instruction.
