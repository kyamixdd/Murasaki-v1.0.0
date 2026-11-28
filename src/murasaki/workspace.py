import difflib
import hashlib
import json
import os
import re
import shlex
import subprocess
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path


class WorkspaceError(RuntimeError): pass

class Workspace:
    def __init__(self, root: str | Path, write_enabled=True):
        self.root = Path(root).resolve()
        self.write_enabled = bool(write_enabled)
        self.write_consent = (
            os.getenv("MURASAKI_WRITES_ENABLED", "").lower() == "true"
            and os.getenv("MURASAKI_WRITES_CONSENT", "") == "I_ALLOW_WORKSPACE_WRITES"
        )
        self.commands_enabled = (
            os.getenv("MURASAKI_COMMANDS_ENABLED", "").lower() == "true"
            and os.getenv("MURASAKI_COMMANDS_CONSENT", "") == "I_ALLOW_WORKSPACE_COMMANDS"
        )
        self.requirement_ids = set()
        self.change_log = []
        self.root.mkdir(parents=True, exist_ok=True)

    def _path(self, relative: str) -> Path:
        p = (self.root / relative).resolve()
        if p != self.root and self.root not in p.parents: raise WorkspaceError("Path escapes workspace")
        return p

    def list_files(self, path=".", limit=200):
        base = self._path(path)
        if not base.exists(): return []
        ignored = {".git", ".murasaki", "node_modules", ".venv", "venv", "dist", "build", "__pycache__"}
        out=[]
        for p in base.rglob("*"):
            if any(part in ignored for part in p.parts): continue
            if p.is_file() and not self._is_sensitive_path(p):
                out.append(str(p.relative_to(self.root)))
            if len(out)>=max(1,min(limit,500)): break
        return out

    def _is_sensitive_path(self, path: Path) -> bool:
        parts = [part.lower() for part in path.relative_to(self.root).parts]
        name = path.name.lower()
        if name == ".env.example":
            return False
        if name == ".env" or name.startswith(".env."):
            return True
        if name in {
            ".npmrc", ".pypirc", "credentials", "credentials.json",
            "service-account.json", "id_rsa", "id_ed25519", "id_ecdsa",
            "id_dsa",
        }:
            return True
        if path.suffix.lower() in {".key", ".pem", ".p12", ".pfx"}:
            return True
        return any(part in {".git", ".ssh", ".aws", ".azure"} for part in parts)

    def read_file(self, path, max_chars=30000):
        p=self._path(path)
        if self._is_sensitive_path(p): raise WorkspaceError("Reading secret files is blocked")
        if not p.is_file(): raise WorkspaceError("File not found")
        return p.read_text(encoding="utf-8", errors="replace")[:max_chars]

    def search(self, query, limit=50):
        results=[]
        for name in self.list_files(limit=1000):
            try: lines=self.read_file(name, 100000).splitlines()
            except (WorkspaceError, OSError): continue
            for n,line in enumerate(lines,1):
                if query.casefold() in line.casefold():
                    results.append(f"{name}:{n}: {line[:500]}")
                    if len(results)>=limit: return results
        return results

    def _require_write_consent(self):
        if not self.write_enabled:
            raise WorkspaceError("Workspace writes are disabled by configuration")
        if not self.write_consent:
            raise WorkspaceError(
                "Workspace writes are disabled. Set MURASAKI_WRITES_ENABLED=true "
                "and MURASAKI_WRITES_CONSENT=I_ALLOW_WORKSPACE_WRITES only after "
                "reviewing the write-safety policy."
            )

    def preview_write(self, path, content, requirement_id=None):
        """Return a bounded unified diff without changing the workspace."""
        self._require_write_consent()
        if self.requirement_ids and (not requirement_id or requirement_id not in self.requirement_ids):
            raise WorkspaceError("Every agent write must include a valid requirement_id from the current requirements ledger")
        if requirement_id and not re.fullmatch(r"REQ-[A-Z0-9-]{2,32}", requirement_id):
            raise WorkspaceError("Invalid requirement ID format")
        p = self._path(path)
        if self._is_sensitive_path(p):
            raise WorkspaceError("Writing secret files is blocked")
        if not isinstance(content, str):
            raise WorkspaceError("Workspace content must be text")
        before = p.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True) if p.is_file() else []
        after = content.splitlines(keepends=True)
        diff = "".join(difflib.unified_diff(
            before, after, fromfile=f"a/{p.relative_to(self.root)}",
            tofile=f"b/{p.relative_to(self.root)}", n=3,
        ))
        return {
            "path": str(p.relative_to(self.root)),
            "requirement_id": requirement_id,
            "change": "updated" if p.exists() else "created",
            "diff_preview": diff[:20000],
            "preview_truncated": len(diff) > 20000,
            "written": False,
        }

    def write_file(self, path, content, requirement_id=None):
        self._require_write_consent()
        preview = self.preview_write(path, content, requirement_id)
        p = self._path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        backup_id = uuid.uuid4().hex
        backup_root = self.root / ".murasaki" / "backups"
        backup_root.mkdir(parents=True, exist_ok=True)
        backup_path = backup_root / f"{backup_id}.backup"
        existed = p.is_file()
        before_bytes = p.read_bytes() if existed else None
        before_hash = hashlib.sha256(before_bytes).hexdigest() if existed else None
        if existed:
            backup_path.write_bytes(before_bytes)
        # Write to a sibling temp file and atomically replace the target.
        fd, temp_name = tempfile.mkstemp(prefix=f".{p.name}.", suffix=".tmp", dir=str(p.parent))
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
                handle.write(content)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temp_name, p)
        except Exception:
            try:
                os.unlink(temp_name)
            except OSError:
                pass
            if existed and backup_path.exists():
                p.write_bytes(backup_path.read_bytes())
            raise
        after_hash = hashlib.sha256(p.read_bytes()).hexdigest()
        manifest = {
            "backup_id": backup_id,
            "path": str(p.relative_to(self.root)),
            "backup_path": str(backup_path.relative_to(self.root)) if existed else None,
            "existed_before": existed,
            "before_sha256": before_hash,
            "after_sha256": after_hash,
            "requirement_id": requirement_id,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        manifest_path = backup_root / f"{backup_id}.json"
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        record = {
            **{k: v for k, v in manifest.items() if k not in {"backup_path"}},
            "bytes": p.stat().st_size,
            "change": preview["change"],
            "diff_preview": preview["diff_preview"],
            "written": True,
        }
        self.change_log.append(record)
        return record

    def rollback_write(self, backup_id):
        """Restore a previous version only if the target still matches this write."""
        self._require_write_consent()
        if not re.fullmatch(r"[0-9a-f]{32}", str(backup_id)):
            raise WorkspaceError("Invalid backup ID")
        backup_root = self.root / ".murasaki" / "backups"
        manifest_path = backup_root / f"{backup_id}.json"
        if not manifest_path.is_file():
            raise WorkspaceError("Backup manifest not found")
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        target = self._path(manifest["path"])
        if self._is_sensitive_path(target):
            raise WorkspaceError("Rollback of secret files is blocked")
        current_hash = hashlib.sha256(target.read_bytes()).hexdigest() if target.is_file() else None
        if current_hash != manifest["after_sha256"]:
            raise WorkspaceError("Rollback refused: target changed after the recorded write")
        if manifest["existed_before"]:
            backup_path = self._path(manifest["backup_path"])
            if not backup_path.is_file():
                raise WorkspaceError("Backup payload is missing")
            payload = backup_path.read_bytes()
            if hashlib.sha256(payload).hexdigest() != manifest["before_sha256"]:
                raise WorkspaceError("Backup integrity check failed")
            fd, temp_name = tempfile.mkstemp(prefix=f".{target.name}.rollback.", dir=str(target.parent))
            try:
                with os.fdopen(fd, "wb") as handle:
                    handle.write(payload)
                    handle.flush()
                    os.fsync(handle.fileno())
                os.replace(temp_name, target)
            except Exception:
                try:
                    os.unlink(temp_name)
                except OSError:
                    pass
                raise
        else:
            target.unlink()
        manifest["rolled_back_at"] = datetime.now(timezone.utc).isoformat()
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        return {"backup_id": backup_id, "path": manifest["path"], "rolled_back": True}

    def run_command(self, command: str, timeout=300):
        if not self.commands_enabled:
            raise WorkspaceError(
                "Workspace command execution is disabled. Set "
                "MURASAKI_COMMANDS_ENABLED=true and "
                "MURASAKI_COMMANDS_CONSENT=I_ALLOW_WORKSPACE_COMMANDS to enable it."
            )
        args=shlex.split(command)
        if not args: raise WorkspaceError("Empty command")
        if any(x in command for x in [";", "&&", "||", "|", ">", "<", "`", "$(`"]):
            raise WorkspaceError("Shell operators are blocked; run one command at a time")
        executable=Path(args[0]).name.lower()
        allowed={"python", "python3", "pytest", "ruff", "mypy", "npm", "pnpm", "yarn", "bun", "git", "cargo", "go", "dotnet"}
        if executable not in allowed: raise WorkspaceError(f"Command not allowlisted: {executable}")
        if executable=="git" and len(args)>1 and args[1] in {"commit","push","merge","reset","clean","checkout","switch","tag"}:
            raise WorkspaceError("Git write/release commands require human approval and are blocked by default")
        proc=subprocess.run(args,check=False,cwd=self.root,capture_output=True,text=True,timeout=min(timeout,600),shell=False)
        return {"returncode":proc.returncode,"stdout":proc.stdout[-20000:],"stderr":proc.stderr[-10000:]}
