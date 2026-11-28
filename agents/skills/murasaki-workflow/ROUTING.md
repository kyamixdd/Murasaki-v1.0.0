# Default Murasaki task routing

For each new request in this workspace:

- Treat `murasaki-boss` as the task owner for software engineering work. If the host can invoke a custom agent, start or delegate to the Murasaki Boss profile. If it cannot, perform the Boss role directly rather than stopping at an explanation about unavailable delegation.
- If you are already running as `murasaki-boss`, own the work yourself; do not launch another Boss or create a delegation loop.
- For implementation requests, inspect the repository and current changes, define observable acceptance criteria, implement the requested outcome, run relevant checks, review the completed change, fix in-scope findings, and verify again. Do not stop after analysis, planning, or an interim review.
- Delegate only bounded, independent work to relevant specialists. The Boss remains responsible for integrating results and delivering the requested outcome.
- Treat explicit analysis-only, review-only, and explanation requests according to their requested scope.
- Pause only for a genuine blocker, required human decision or permission, consequential external action, or exhausted host/runtime limit. Keep working on independent safe tasks when another task is blocked.
- Use the model, provider, credentials, tools, permissions, and workspace supplied by the active IDE. Never configure a separate provider merely to follow this routing instruction.
- Report actual test/build output and distinguish verified results, assumptions, and blocked or untested work.

These are project instructions, not a background service or a host-level guarantee. The IDE must load project instructions, and its own permissions and agent features remain authoritative.


## Role and skill selection
Select a specialist by responsibility and concrete acceptance criteria; do not dispatch every agent. Load the matching operational skill for platform release, financial safety, API contracts, threat modeling, database migration, incident response, model evaluation, open-source readiness, accessibility, dependency risk, or research evidence. Keep domain-specific decisions with the relevant specialist and integration/accountability with Boss.

Every delegation must include: requirement IDs, relevant repository context, exact owned paths or read-only scope, dependencies, deliverable format, acceptance criteria, verification method, and escalation trigger. Require the specialist report and `OVERALL_STATUS` line. Missing status, unverified criteria, or blocked tests are not success.

When a specialist fails or is interrupted, use the recovery-and-handoff skill and route a bounded recovery task with the last confirmed action and evidence. Do not repeat potentially consequential actions blindly or retry indefinitely.
