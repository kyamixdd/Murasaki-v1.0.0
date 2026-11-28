import fnmatch, os, shlex, subprocess, hashlib, re
from pathlib import Path

class WorkspaceError(RuntimeError): pass

class Workspace:
    def __init__(self, root: str | Path, write_enabled=True):
        self.root = Path(root).resolve()
        self.write_enabled = write_enabled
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
        ignored = {".git", "node_modules", ".venv", "venv", "dist", "build", "__pycache__"}
        out=[]
        for p in base.rglob("*"):
            if any(part in ignored for part in p.parts): continue
            if p.is_file(): out.append(str(p.relative_to(self.root)))
            if len(out)>=max(1,min(limit,500)): break
        return out

    def read_file(self, path, max_chars=30000):
        p=self._path(path)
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

    def write_file(self, path, content, requirement_id=None):
        if not self.write_enabled: raise WorkspaceError("Workspace writes are disabled")
        if self.requirement_ids and (not requirement_id or requirement_id not in self.requirement_ids):
            raise WorkspaceError("Every agent write must include a valid requirement_id from the current requirements ledger")
        if requirement_id and not re.fullmatch(r"REQ-[A-Z0-9-]{2,32}", requirement_id):
            raise WorkspaceError("Invalid requirement ID format")
        p=self._path(path)
        if p.name in {".env", ".env.production", "id_rsa", "id_ed25519"}: raise WorkspaceError("Writing secret files is blocked")
        p.parent.mkdir(parents=True, exist_ok=True)
        before = hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else None
        p.write_text(content, encoding="utf-8")
        after = hashlib.sha256(p.read_bytes()).hexdigest()
        record={"path": str(p.relative_to(self.root)), "bytes": p.stat().st_size, "requirement_id": requirement_id, "before_sha256": before, "after_sha256": after, "change": "updated" if before else "created"}
        self.change_log.append(record)
        return record

    def run_command(self, command: str, timeout=300):
        args=shlex.split(command)
        if not args: raise WorkspaceError("Empty command")
        if any(x in command for x in [";", "&&", "||", "|", ">", "<", "`", "$(`"]):
            raise WorkspaceError("Shell operators are blocked; run one command at a time")
        executable=Path(args[0]).name.lower()
        allowed={"python", "python3", "pytest", "ruff", "mypy", "npm", "pnpm", "yarn", "bun", "git", "cargo", "go", "dotnet"}
        if executable not in allowed: raise WorkspaceError(f"Command not allowlisted: {executable}")
        if executable=="git" and len(args)>1 and args[1] in {"commit","push","merge","reset","clean","checkout","switch","tag"}:
            raise WorkspaceError("Git write/release commands require human approval and are blocked by default")
        proc=subprocess.run(args,cwd=self.root,capture_output=True,text=True,timeout=min(timeout,600),shell=False)
        return {"returncode":proc.returncode,"stdout":proc.stdout[-20000:],"stderr":proc.stderr[-10000:]}
