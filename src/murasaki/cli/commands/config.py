"""Show effective non-secret configuration."""
import os
import tomllib

from ...server import _resolve_home
from ..output import print_table


def execute(args) -> int:
    root = _resolve_home()
    config_path = root / "config" / "team.toml"
    config = (
        tomllib.loads(config_path.read_text(encoding="utf-8"))
        if config_path.exists()
        else {}
    )
    team = config.get("team", {})
    rows = [
        ("project_root", str(root)),
        ("workspace", os.getenv("MURASAKI_WORKSPACE", str(team.get("workspace", ".")))),
        ("provider_factory", os.getenv("MURASAKI_PROVIDER_FACTORY", "(not configured)")),
        ("provider_model", os.getenv("MURASAKI_CHAT_MODEL", "(not configured)")),
        ("writes_enabled", os.getenv("MURASAKI_WRITES_ENABLED", "false")),
        ("commands_enabled", os.getenv("MURASAKI_COMMANDS_ENABLED", "false")),
        ("desktop_enabled", os.getenv("MURASAKI_GUI_ENABLED", "false")),
    ]
    print_table(rows)
    return 0
