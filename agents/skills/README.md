# Murasaki operational skills

These reusable playbooks supplement the canonical role prompts in `agents/*.md`. The Boss selects a skill when its trigger matches the task; specialists must follow the Engineering Constitution and host permissions first.

## Core workflow
- [Murasaki workflow](murasaki-workflow/SKILL.md) — multi-agent task lifecycle and IDE-native execution
- [Structured delivery](structured-delivery/SKILL.md) — requirements, bounded implementation, verification, handoff
- [Agent quality gates](agent-quality-gates/SKILL.md) — prompt structure, skill design, and repeatable agent evaluation
- [Recovery and handoff](recovery-and-handoff/SKILL.md) — interruption, partial work, safe resume

## Domain playbooks
- [Platform release validation](platform-release-validation/SKILL.md) — desktop, Windows, macOS, iOS, Android packaging and validation
- [Financial systems safety](financial-systems-safety/SKILL.md) — money precision, reconciliation, simulation-first and no unauthorized execution
- [API contract engineering](api-contract-engineering/SKILL.md) — schemas, auth, idempotency, provider boundaries
- [Security threat model](security-threat-model/SKILL.md) — assets, trust boundaries, abuse cases, safe verification
- [Database change safety](database-change-safety/SKILL.md) — migrations, backfills, rollback and recovery
- [Incident response](incident-response/SKILL.md) — triage, containment, restoration, corrective action
- [Model evaluation](model-evaluation/SKILL.md) — representative tasks, adversarial cases, repeatable metrics
- [Open-source release readiness](opensource-release-readiness/SKILL.md) — clean install, licensing, governance, release gates
- [Accessible interface verification](accessible-interface-verification/SKILL.md) — semantics, keyboard, focus, responsive and assistive technology
- [Dependency risk review](dependency-risk-review/SKILL.md) — provenance, advisories, licenses, lockfiles
- [Research evidence](research-evidence/SKILL.md) — source quality, freshness, corroboration, uncertainty

## Maintenance contract
Keep source prompts canonical. Update generated IDE profiles with `python scripts/sync_ide_profiles.py`; build the Qoder plugin with `python scripts/build_qoder_plugin.py`. Review generated diffs and run the full test suite. A prompt or profile existing is not proof that a host IDE loads it or that the agent performs correctly; validate actual host behavior separately.
