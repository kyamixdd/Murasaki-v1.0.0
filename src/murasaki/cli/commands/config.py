import os,tomllib
from ...server import _resolve_home
from ..output import print_table
def execute(a):
 root=_resolve_home(); f=root/"config"/"team.toml"; cfg=tomllib.loads(f.read_text(encoding="utf-8")) if f.exists() else {}; t=cfg.get("team",{})
 print_table([("project_root",str(root)),("workspace",os.getenv("MURASAKI_WORKSPACE",str(t.get("workspace",".")))),("provider_factory",os.getenv("MURASAKI_PROVIDER_FACTORY","(not configured)")),("provider_model",os.getenv("MURASAKI_CHAT_MODEL","(not configured)")),("writes_enabled",os.getenv("MURASAKI_WRITES_ENABLED","false")),("commands_enabled",os.getenv("MURASAKI_COMMANDS_ENABLED","false")),("desktop_enabled",os.getenv("MURASAKI_GUI_ENABLED","false"))]); return 0
