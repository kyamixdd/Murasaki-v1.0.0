import json,os
from pathlib import Path
from ...core.verification import VerificationLedger,VerificationRecord
def execute(a):
 p=Path(os.getenv("MURASAKI_WORKSPACE",".")).expanduser().resolve()/".murasaki"/"sessions"/f"{a.session_id}.json"
 if not p.is_file(): raise FileNotFoundError(f"Session not found: {a.session_id}")
 payload=json.loads(p.read_text(encoding="utf-8")).get("payload",{}); ledger=VerificationLedger()
 for i,x in enumerate(payload.get("requirements",[]),1): ledger.add(VerificationRecord(str(x.get("id",f"REQ-{i:03d}")),str(x.get("criterion",x.get("description","")))))
 print(json.dumps(ledger.summary(),indent=2)); print("Independent evidence absent; release remains NOT_VERIFIED."); return 0
