# VS Code native agent setup

> Project version: 1.0.0 · Updated: 2026-11-28

Murasaki's direct VS Code integration uses workspace custom agents, not a Python model endpoint. A full setup guide for Claude Code, Qoder, VS Code, Codex, OpenCode, and Antigravity is in [the user manual](../docs/USER_MANUAL.md).

1. Open this repository as a VS Code workspace.
2. Run `python scripts/sync_ide_profiles.py` after editing source profiles in `agents/`. To write profiles into another project, pass `--target-root <project-directory>`.
3. Open Chat in Agent mode. The generated root `AGENTS.md` requests Boss routing; if the host does not delegate automatically, select **murasaki-boss**.
4. Choose the model/provider in the IDE session's model selector. The Murasaki profiles intentionally omit a `model` field so they do not override that choice.
5. Let Murasaki Boss use the IDE's native subagent delegation to call the specialist profiles. The specialist wrappers are hidden from the user-facing picker but remain available for delegation.

The generated profiles live in `.github/agents/` and embed the source role prompts and shared Engineering Constitution. The project instruction file guides the active agent but cannot force it to change selection or grant tools. If profiles do not appear after generation, refresh the Customizations view or reload the VS Code window. If the project already has `.github/copilot-instructions.md`, reconcile it with `AGENTS.md` so the instructions do not conflict.

The Python CLI/MCP runtime is optional and separate. It cannot inherit the model from a VS Code conversation; it requires an explicitly installed `ChatProvider` adapter through `MURASAKI_PROVIDER_FACTORY`. The IDE-native agent workflow does not use this variable.
