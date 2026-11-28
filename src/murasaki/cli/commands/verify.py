"""Report verification evidence without inferring success from agent claims."""
import json
import os
from pathlib import Path

from ...core.verification import VerificationLedger, VerificationRecord


def execute(args) -> int:
    session_file = (
        Path(os.getenv("MURASAKI_WORKSPACE", ".")).expanduser().resolve()
        / ".murasaki"
        / "sessions"
        / f"{args.session_id}.json"
    )
    if not session_file.is_file():
        raise FileNotFoundError(f"Session not found: {args.session_id}")

    payload = json.loads(session_file.read_text(encoding="utf-8")).get("payload", {})
    ledger = VerificationLedger()
    for index, requirement in enumerate(payload.get("requirements", []), 1):
        requirement_id = str(requirement.get("id", f"REQ-{index:03d}"))
        criterion = str(
            requirement.get("criterion", requirement.get("description", ""))
        )
        ledger.add(VerificationRecord(requirement_id, criterion))

    print(json.dumps(ledger.summary(), indent=2))
    print("Independent evidence is absent; release remains NOT_VERIFIED.")
    return 0
