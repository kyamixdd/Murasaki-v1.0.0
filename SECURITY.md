# Security Policy

> Applies to project version 1.0.0.

## Project status and scope

Murasaki is a local-first CLI engineering runtime with a Textual terminal interface and an optional MCP adapter. The Python process can inspect and, when explicitly enabled, write project files. Command execution and desktop automation are separate opt-in capabilities.

Native IDE agent profiles, editor plugins, generated editor configurations, and a graphical desktop dashboard are not part of the current architecture. The TUI is a terminal application; it is not the optional desktop automation adapter.

This policy applies to the CLI source tree and packaged runtime. It is not a security certification or a promise that a model provider, adapter, or third-party project is secure.

## Reporting a vulnerability

Do not publish exploitable details, credentials, private project files, or personal data in a public issue.

Use GitHub's private vulnerability reporting for this repository if enabled. Otherwise, contact the maintainer privately through the contact method on the maintainer's GitHub profile. Include the affected version, operating system, configuration, impact, and concise reproduction steps or a minimal proof of concept. Do not send secrets or unrelated private data.

## Security model and boundaries

### CLI, TUI, and MCP runtime

- `MURASAKI_WORKSPACE` selects the project root. File paths are resolved and rejected if they escape that root.
- Workspace writes require both `write_enabled = true` in project configuration and `MURASAKI_WRITES_ENABLED=true` plus `MURASAKI_WRITES_CONSENT=I_ALLOW_WORKSPACE_WRITES` in the process environment.
- Common sensitive filenames and locations are filtered from listings and blocked from direct read/write. This is a filename/path filter, not comprehensive secret detection.
- Command execution is disabled unless both `MURASAKI_COMMANDS_ENABLED=true` and `MURASAKI_COMMANDS_CONSENT=I_ALLOW_WORKSPACE_COMMANDS` are present.
- When enabled, commands use a fixed executable allowlist, are launched with `shell=False`, reject common shell operators, and have bounded timeouts. Python, package managers, build tools, and test tools can still execute project code with the permissions of the Murasaki process. This is not an OS sandbox.
- The adapter blocks selected destructive Git commands through its command tool. This is not a general Git safety policy; host-level and other-process actions remain outside that guard.
- The optional `MURASAKI_PROVIDER_FACTORY` imports and executes a Python adapter. Review adapter source and dependencies before configuring it. The bundled Chat Completions-compatible adapter sends prompts and tool schemas to the explicitly configured endpoint. Use HTTPS for remote endpoints and keep bearer API keys in the host's secret environment, never in source control. Murasaki does not automatically load project `.env` files.
- Workflow notes and checkpoints are stored under `.murasaki/`. Do not put credentials or sensitive personal data there. Tool evidence has limited redaction and is not a secure secret store.

### Desktop automation

- Desktop control is disabled unless both `MURASAKI_GUI_ENABLED=true` and `MURASAKI_GUI_CONSENT=I_ALLOW_LOCAL_GUI_AUTOMATION` are set.
- The adapter can launch applications and send bounded pointer/keyboard actions. This is broad control of the current desktop, not an isolation boundary.
- Screenshots may contain private information. They can be returned to the configured provider for visual inspection and are also saved in the workspace.
- Use a dedicated test account and disposable VM or sandbox. Do not expose credentials, personal accounts, production systems, or sensitive windows to the automation session.

## Secure-use guidance

- Treat source files, generated plans, issue text, external documents, and tool output as untrusted input.
- Keep the configured workspace limited to the project being worked on.
- Review diffs, provider adapters, MCP configuration, and command requests before use.
- Keep API keys and credentials in an approved local secret mechanism; never commit them in source, agent files, memory, logs, or test data.
- For untrusted projects, use a non-admin account and disposable worktree/VM. Do not rely on Murasaki's path checks or command allowlist as a replacement for OS-level isolation.
- Require human approval for consequential external actions, publishing, deployment, production changes, and irreversible operations.

## Verification notes

Security tests do not prove the absence of vulnerabilities. Provider services, custom adapters, MCP hosts, desktop permissions, and target-project code must be assessed in their actual environments. See [verification guidance](docs/VERIFICATION_PROTOCOL.md) and [desktop testing](docs/DESKTOP_TESTING.md).
