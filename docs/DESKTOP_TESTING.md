# Local Desktop GUI Testing (Opt-in)

Murasaki includes a consent-gated desktop interaction adapter. It can launch a specific executable, capture screenshots, click coordinates, type text, send a small set of hotkeys, and scroll. This is broad desktop control, but deliberately not unrestricted: global GUI automation can expose private windows, trigger destructive actions, or interact with credentials.

## Install

```powershell
python -m pip install -e ".[desktop]"
```

## Enable for a dedicated test session only

```powershell
$env:MURASAKI_GUI_ENABLED = "true"
$env:MURASAKI_GUI_CONSENT = "I_ALLOW_LOCAL_GUI_AUTOMATION"
```

Restart the IDE/agent process after setting the variables. Remove them after testing:

```powershell
Remove-Item Env:MURASAKI_GUI_ENABLED -ErrorAction SilentlyContinue
Remove-Item Env:MURASAKI_GUI_CONSENT -ErrorAction SilentlyContinue
```

## GUI tool actions

- `desktop_launch`: launch a specific executable (not a shell) and optionally wait.
- `desktop_action` with `screenshot`: save a screenshot under the workspace, e.g. `artifacts/gui/initial.png`.
- `click`: click an explicit screen coordinate.
- `type`: type up to 2,000 characters.
- `hotkey`: a restricted set of common keys.
- `scroll`: scroll a bounded amount.

When capturing a screenshot, the adapter also sends a downscaled JPEG image to the model as a multimodal tool result. This requires a vision-capable model and an OpenAI-compatible endpoint that accepts image content; otherwise visual interpretation will fail and must be reported as BLOCKED. The screenshot is also saved locally as evidence.

PyAutoGUI's fail-safe is enabled: move the mouse to the top-left corner to abort. Keep the desktop visible and dedicated to testing. Do not use the automation session for passwords, banking, personal messages, production admin, or any sensitive account. The agent must ask before any consequential action. A screenshot proves only what was visible at capture time; it does not prove hidden state or correctness.

## Recommended reliable visual testing

For web UI, prefer Playwright with stable `data-testid` selectors, deterministic fixtures, screenshots, and viewport matrix (mobile 390x844, tablet 768x1024, desktop 1440x900). Assert user-visible outcomes and console/network errors. For native desktop applications, use a dedicated test account/data set, fixed display scale, repeatable launch state, screenshots before/after, and explicit interaction assertions. GUI testing can be blocked by OS permissions, locked screens, dialogs, display scaling, or missing dependencies; report BLOCKED rather than claiming it passed.

## Safety

Do not enable GUI control on an unattended machine or while sensitive applications are open. This adapter is not an OS sandbox, not a security boundary, and not a guarantee that the agent cannot cause harm. Use a Windows Sandbox/VM or separate non-admin test account for higher-risk testing. User approval remains required for irreversible actions.
