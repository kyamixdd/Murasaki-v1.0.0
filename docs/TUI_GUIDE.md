# TUI Guide

Murasaki's Textual terminal interface is the primary interactive entry point. It provides a keyboard-first command center for launching workflows and navigating the specialist directory.

## Launch

```bash
murasaki
murasaki tui
murasaki-tui
```

The first command opens the TUI when no subcommand is supplied. Direct CLI commands remain available for scripted use.

## Visual system

The interface follows a restrained monochrome industrial direction: near-black surfaces, warm ivory primary text, muted grey secondary text, geometric/pixel-inspired marks, compact system labels, and a two-column index. It is intended to read like an engineering operations terminal rather than a conventional graphical dashboard.

## Main index

| Entry | Current behavior |
|---|---|
| Run Workflow | Focuses the task input |
| Agent Index | Opens the registered specialist directory |
| Search | Prompts for a specialist name or role ID |
| Discover | Opens the specialist directory |
| ML Specialists | Filters specialist names and IDs using ML-related terms |
| Filter | Prompts for a keyword filter |
| E-commerce | Filters specialist names and IDs using commerce-related terms |
| Merge / Review | Filters specialist names and IDs using review/integration terms |
| Personalisation | Displays workspace and provider configuration information |
| Analytics | Displays basic Python, platform, registry, workspace, and provider diagnostics |

Category views currently perform simple text matching over registered specialist IDs and display names. They are not dedicated domain workflow engines.

## Keyboard controls

- Arrow keys: navigate focused controls using Textual's standard widget navigation.
- Enter: activate a focused menu item or submit the task input.
- `R`: focus the task input.
- `A`: open the specialist directory.
- `Q` or Escape: exit the main TUI.
- Escape closes modal dialogs.

## Submitting a task

1. Launch the TUI.
2. Select Run Workflow or press `R`.
3. Enter the task for Murasaki Boss.
4. Press Enter to submit.
5. Read progress and results in the activity console.

A workflow requires a configured provider. Workspace writes, command execution, and desktop automation remain governed by their independent configuration and consent gates. The TUI does not grant additional permissions.

## Specialist directory

The Agent Index and Discover entries open the registered directory. Search and Filter prompt for text, then display matching specialist names and IDs in the activity console. Use the direct CLI for the full role prompt:

```bash
murasaki agents list
murasaki agents show <agent_id>
```

## Current limitations

The current TUI is an initial command-center implementation. Personalisation and Analytics are read-only diagnostic views, not editable settings or live telemetry. Search/filter/category results are text-based and limited in the console. It does not yet include a visual workflow graph, multi-pane task inspector, live agent activity map, configurable themes, or integrated file editor.

The interface has a smoke test in `tests/test_tui.py`; successful test execution and terminal usability across operating systems/sizes must be established by CI and manual verification before release claims are made.

## Related documentation

- [User manual](USER_MANUAL.md)
- [Team architecture](TEAM_ARCHITECTURE.md)
- [Verification protocol](VERIFICATION_PROTOCOL.md)
- [Desktop testing](DESKTOP_TESTING.md)
