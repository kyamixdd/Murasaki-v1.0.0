import json,os
from pathlib import Path
def execute(a):
 d=Path(os.getenv("MURASAKI_WORKSPACE",".")).expanduser().resolve()/".murasaki"/"sessions"
 if a.action=="list":
  for p in sorted(d.glob("*.json")) if d.exists() else []: print(p.stem)
  return 0
 if not a.session_id or not a.session_id.replace("-","").replace("_","").isalnum(): raise ValueError("A valid session ID is required")
 p=d/f"{a.session_id}.json"
 if not p.is_file(): raise FileNotFoundError(f"Session not found: {a.session_id}")
 print(json.dumps(json.loads(p.read_text(encoding="utf-8")),indent=2,ensure_ascii=False)); return 0
