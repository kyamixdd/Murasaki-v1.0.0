"""Durable, local project memory and resumable workflow checkpoints."""
from __future__ import annotations

import hashlib
import json
import os
import re
import time
from pathlib import Path
from typing import Any


class ProjectMemory:
    """Append-only memory journal with importance-ranked retrieval.

    Memory is project-local, transparent, and editable. It stores no model hidden
    state; it stores explicit notes, decisions, facts, and evidence.
    """
    def __init__(self, workspace_root: str | Path):
        self.root = Path(workspace_root).resolve()
        self.state_dir = self.root / ".murasaki"
        self.state_dir.mkdir(parents=True, exist_ok=True)
        self.journal = self.state_dir / "memory.jsonl"
        self.checkpoint_dir = self.state_dir / "sessions"
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)

    def _safe(self, text: str, limit=5000) -> str:
        text = str(text).strip()
        text = re.sub(r"(?i)(api[_-]?key|token|secret|password)\s*[:=]\s*\S+", r"\1=[REDACTED]", text)
        text = re.sub(r"(sk-[A-Za-z0-9_-]{12,}|gh[pousr]_[A-Za-z0-9]{12,}|github_pat_[A-Za-z0-9_]{12,})", "[REDACTED_TOKEN]", text)
        return text[:limit]

    def remember(self, content: str, category="note", importance=3, tags=None, source="agent") -> dict:
        content=self._safe(content)
        if not content: raise ValueError("Memory content cannot be empty")
        importance=max(1,min(5,int(importance)))
        record={"id":hashlib.sha256(f"{time.time_ns()}:{content}".encode()).hexdigest()[:16],
                "timestamp":time.time(),"category":self._safe(category,80),
                "importance":importance,"tags":[self._safe(x,80) for x in (tags or [])[:20]],
                "source":self._safe(source,100),"content":content}
        with self.journal.open("a",encoding="utf-8") as f:
            f.write(json.dumps(record,ensure_ascii=False)+"\n")
        return record

    def records(self) -> list[dict]:
        if not self.journal.exists(): return []
        out=[]
        for line in self.journal.read_text(encoding="utf-8").splitlines():
            try: out.append(json.loads(line))
            except json.JSONDecodeError: continue
        return out

    def retrieve(self, query: str, limit=8) -> list[dict]:
        words={w.lower() for w in re.findall(r"[\w-]{2,}",query)}
        ranked=[]
        for r in self.records():
            text=(r.get("content","")+" "+r.get("category","")+" "+" ".join(r.get("tags",[]))).lower()
            overlap=sum(1 for w in words if w in text)
            score=overlap*3 + int(r.get("importance",3))*1.2
            if overlap: ranked.append((score,r))
        ranked.sort(key=lambda x:(x[0],x[1].get("timestamp",0)),reverse=True)
        return [r for _,r in ranked[:max(1,min(int(limit),30))]]

    def checkpoint(self, session_id: str, payload: dict[str,Any]) -> Path:
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,80}",session_id):
            raise ValueError("Invalid session id")
        path=self.checkpoint_dir/f"{session_id}.json"
        safe_payload=json.loads(json.dumps(payload,default=str))
        tmp=path.with_suffix(".tmp")
        tmp.write_text(json.dumps({"updated_at":time.time(),"payload":safe_payload},indent=2,ensure_ascii=False),encoding="utf-8")
        os.replace(tmp,path)
        return path

    def resume(self, session_id: str) -> dict | None:
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,80}",session_id): raise ValueError("Invalid session id")
        path=self.checkpoint_dir/f"{session_id}.json"
        if not path.exists(): return None
        return json.loads(path.read_text(encoding="utf-8")).get("payload")
