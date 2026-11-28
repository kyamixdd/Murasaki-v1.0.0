# Workspace write safety

Murasaki's Python runtime refuses workspace writes unless **both** the project
configuration and the process-level consent flags permit them.

## Enable writes intentionally

1. Set `write_enabled = true` under `[team]` in `config/team.toml`.
2. In the process environment used to launch Murasaki, set:

   - `MURASAKI_WRITES_ENABLED=true`
   - `MURASAKI_WRITES_CONSENT=I_ALLOW_WORKSPACE_WRITES`

3. Inspect the proposed patch with the `workspace_preview_write` tool before
   invoking `workspace_write`. The preview is read-only and bounded to 20,000
   characters.
4. Use `workspace_rollback` with the returned `backup_id` to restore the
   previous file version.

Writes use a sibling temporary file and atomic replacement. Replaced files are
backed up under `.murasaki/backups/` with a JSON manifest and SHA-256 hashes.
Rollback verifies the current target hash and backup hash; it refuses to
overwrite a file that has changed since the recorded write. Newly created files
are removed on rollback. Backup metadata is hidden from normal workspace file
listing.

## Keep other permissions separate

Command execution remains disabled unless both
`MURASAKI_COMMANDS_ENABLED=true` and
`MURASAKI_COMMANDS_CONSENT=I_ALLOW_WORKSPACE_COMMANDS` are present.
Desktop GUI automation remains disabled unless its existing two explicit GUI
consent flags are set. Do not enable write, command, or GUI permissions for
untrusted workspaces or prompts.

## Recovery limitations

Backups are local recovery aids, not a substitute for version control. Keep
Git commits or other external backups for important work. Rollback is
conservative: if the target changed after the write, restore it manually after
review rather than forcing rollback.
