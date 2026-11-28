# Security Policy

> Applies to project version 1.0.0 · Updated: 2026-11-28

## Project status and scope

Murasaki is a local-first CLI engineering runtime with an optional MCP adapter. The Python process can inspect and write project files; command execution and desktop automation are separate opt-in capabilities. The project does not ship native IDE profiles, plugins, editor-specific generated files, or a graphical dashboard.

The project reports version **1.0.0** (`VERSION`). This policy applies to the CLI source tree and packaged runtime. It is not a security certification or a promise that a model provider, adapter, or third-party project is secure.

## Reporting a vulnerability

Please do not publish exploitable details, credentials, private project files, or personal data in a public issue.

Use GitHub's private vulnerability reporting for this repository if it is enabled. Otherwise, contact the maintainer privately through the contact method on the maintainer's GitHub profile. Include the affected version, operating system, configuration, impact, and concise reproduction steps or a minimal proof of concept. Avoid sending secrets or unrelated private data.

Reports will be investigated and coordinated before public disclosure where practical. No specific acknowledgement or remediation timeline is guaranteed.

## Security model and boundaries

### Python CLI/MCP runtime

- `MURASAKI_WORKSPACE` selects the project root. File paths are resolved and rejected if they escape that root.
- Workspace writes are recorded with hashes and requirement IDs and must target files assigned to the task. The configured `write_enabled` setting defaults to `false`; it is not a per-file human approval gate. Explicit environment consent is also required.
- Common sensitive filenames and locations are filtered from listings and blocked from direct read/write: `.env` files (except `.env.example`), credential/key filenames, `.key`/`.pem`/`.p12`/`.pfx` files, and `.git`, `.ssh`, `.aws`, and `.azure` directories. This is a filename/path filter, not comprehensive secret detection.
- Command execution is disabled unless both `MURASAKI_COMMANDS_ENABLED=true` and `MURASAKI_COMMANDS_CONSENT=I_ALLOW_WORKSPACE_COMMANDS` are present in the process environment.
- When enabled, commands use a fixed executable allowlist, are launched with `shell=False`, reject common shell operators, and have a bounded timeout. Python, package managers, build tools, and test tools can still execute project code with the permissions of the Murasaki process. This is not an OS sandbox.
- The adapter blocks `git commit`, `push`, `merge`, `reset`, `clean`, `checkout`, `switch`, and `tag` through its command tool. This list is not a general Git safety policy; host-level and other-process actions remain outside that guard.
- The optional `MURASAKI_PROVIDER_FACTORY` imports and executes a Python adapter. Review adapter source and its dependencies before configuring it. Murasaki does not select a provider, endpoint, or credential by default. The bundled Chat Completions-compatible adapter sends prompts and tool schemas to the explicitly configured endpoint; use HTTPS for remote endpoints and keep its bearer API key in the MCP/CLI host's secret environment, never in source control. It does not load `.env` files automatically.
- Workflow notes and checkpoints are stored under `.murasaki/`. Do not put credentials or sensitive personal data there. Tool evidence has limited redaction and must not be treated as a secure secret store.

### Desktop automation

- Desktop control is disabled unless both `MURASAKI_GUI_ENABLED=true` and `MURASAKI_GUI_CONSENT=I_ALLOW_LOCAL_GUI_AUTOMATION` are set.
- The adapter can launch applications and send bounded pointer/keyboard actions. PyAutoGUI's corner fail-safe is enabled, but this is broad control of the current desktop, not an isolation boundary.
- Screenshots may contain private information. The Python runtime returns a downscaled image to its configured provider for visual inspection and also saves the screenshot in the workspace.
- Use a dedicated test account and a disposable VM or sandbox; do not expose credentials, personal accounts, production systems, or sensitive windows to the automation session.

## Secure-use guidance

- Treat source files, generated plans, issue text, external documents, and tool output as untrusted input.
- Keep the configured workspace limited to the project being worked on.
- Review generated profiles, MCP configuration, adapter code, diffs, and command requests before use.
- Keep API keys and credentials in the host or adapter's approved local secret mechanism; never commit them in source, agent files, memory, logs, or test data.
- For untrusted projects, use a non-admin account and a disposable worktree/VM. Do not rely on Murasaki's path checks or command allowlist as a replacement for OS-level isolation.
- Require human approval for consequential external actions, publishing, deployment, production changes, and irreversible operations.

## Verification notes

Security behavior is covered by repository tests, but tests do not prove the absence of vulnerabilities. IDE-specific permission behavior, external adapters, provider services, provider services, and target-project code must be assessed in their actual environment. See the [security and verification guidance](docs/VERIFICATION_PROTOCOL.md) and [desktop testing guide](docs/DESKTOP_TESTING.md).
