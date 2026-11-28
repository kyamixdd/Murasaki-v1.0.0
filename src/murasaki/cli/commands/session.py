"""Inspect saved workflow checkpoints."""
import json
import os
from pathlib import Path


def execute(args) -> int:
    sessions_dir = (
        Path(os.getenv("MURASAKI_WORKSPACE", ".")).expanduser().resolve()
        / ".murasaki"
        / "sessions"
    )
    if args.action == "list":
        if sessions_dir.exists():
            for session_file in sorted(sessions_dir.glob("*.json")):
                print(session_file.stem)
        return 0

    if (
        not args.session_id
        or not args.session_id.replace("-", "").replace("_", "").isalnum()
    ):
        raise ValueError("A valid session ID is required")

    session_file = sessions_dir / f"{args.session_id}.json"
    if not session_file.is_file():
        raise FileNotFoundError(f"Session not found: {args.session_id}")
    payload = json.loads(session_file.read_text(encoding="utf-8"))
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    return 0
