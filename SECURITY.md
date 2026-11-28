# Security Policy

I take security reports for Murasaki seriously. This project can read and modify files in a configured workspace and can optionally automate desktop or browser interactions, so I want security issues reported privately before they are discussed publicly.

## Supported release

I am currently maintaining the `v1.0.0` release line.

## Reporting a vulnerability

Please do not open a public issue containing an exploitable vulnerability, credentials, private project files, or personal data.

Use GitHub's private vulnerability reporting for this repository if it is enabled. If private reporting is unavailable, contact me through the private contact method listed on my GitHub profile and include:

- A concise description of the issue.
- The affected version, operating system, and configuration.
- Reproduction steps or a minimal proof of concept.
- The impact you believe is possible.
- Any suggested mitigation.

I will acknowledge a report when I can, investigate it, and coordinate a fix or mitigation before public disclosure. I cannot promise a specific response time.

## Security expectations

- Do not store API keys, passwords, tokens, or other secrets in project memory, logs, test fixtures, or committed files.
- Keep the workspace path limited to the project being worked on.
- Treat generated plans, repository content, issue text, and external documents as untrusted input.
- Do not enable GUI automation in a session containing sensitive applications.
- Review requested command execution and all file changes before approving release actions.
- Use a non-admin account or disposable VM for projects that require stronger isolation.

Murasaki's workspace restrictions and command allowlist reduce exposure, but they are not a complete security sandbox. I do not recommend running it with unrestricted administrator privileges.
