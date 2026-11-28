# Workspace Write Safety

Murasaki's Python runtime refuses workspace writes unless both the project configuration and process-level consent flags permit them. The TUI does not bypass these checks.

## Enable writes intentionally

1. Set `write_enabled = true` under `[team]` in `config/team.toml`.
2. In the process environment used to launch Murasaki, set:
   - `MURASAKI_WRITES_ENABLED=true`
   - `MURASAKI_WRITES_CONSENT=I_ALLOW_WORKSPACE_WRITES`
3. Inspect the proposed patch with `workspace_preview_write` before invoking `workspace_write`.
4. Use `workspace_rollback` with the returned `backup_id` to restore a previous file version when safe.

Writes use a sibling temporary file and atomic replacement. Replaced files are backed up under `.murasaki/backups/` with a JSON manifest and SHA-256 hashes. Rollback verifies the current target hash and backup hash; it refuses to overwrite a file that has changed since the recorded write. Newly created files are removed on rollback. Backup metadata is hidden from normal workspace file listing.

## Keep other permissions separate

Command execution remains disabled unless both `MURASAKI_COMMANDS_ENABLED=true` and `MURASAKI_COMMANDS_CONSENT=I_ALLOW_WORKSPACE_COMMANDS` are present.

Desktop GUI automation remains disabled unless both `MURASAKI_GUI_ENABLED=true` and `MURASAKI_GUI_CONSENT=I_ALLOW_LOCAL_GUI_AUTOMATION` are present. It also requires the optional desktop dependencies.

Do not enable write, command, or GUI permissions for untrusted workspaces or prompts. These consent flags are safeguards, not an OS sandbox.

## Recovery limitations

Backups are local recovery aids, not a substitute for version control. Keep Git commits or other external backups for important work. Rollback is conservative: if the target changed after the write, restore it manually after review rather than forcing rollback.
