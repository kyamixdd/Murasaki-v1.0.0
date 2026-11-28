import asyncio
import os
import subprocess
import sys
from pathlib import Path
from types import ModuleType

import pytest

from murasaki.engine import AgentEngine
from murasaki.provider import ProviderError, load_provider
from murasaki.registry import AgentRegistry
from murasaki.server import build_engine
from murasaki.workspace import Workspace


def test_provider_is_not_selected_without_an_explicit_factory():
    assert load_provider(None) is None


def test_provider_factory_is_loaded_by_import_path(monkeypatch):
    module = ModuleType("test_chat_adapter")

    class Adapter:
        def chat(self, messages, tools=None, temperature=0.1):
            return {"content": "ok"}

    module.create = Adapter
    monkeypatch.setitem(sys.modules, module.__name__, module)

    provider = load_provider("test_chat_adapter:create")

    assert isinstance(provider, Adapter)


def test_invalid_provider_factory_is_reported():
    with pytest.raises(ProviderError, match="module:create_provider"):
        load_provider("invalid-factory-path")


def test_engine_without_provider_fails_explicitly(tmp_path):
    root = tmp_path / "workspace"
    root.mkdir()
    engine = AgentEngine(
        None,
        AgentRegistry(Path(__file__).resolve().parents[1] / "agents"),
        Workspace(root),
        "Boss instructions",
    )

    with pytest.raises(ProviderError, match="selected in the IDE"):
        asyncio.run(engine._chat([{"role": "user", "content": "hello"}]))


def test_server_build_engine_has_no_default_provider(monkeypatch, tmp_path):
    root = Path(__file__).resolve().parents[1]
    monkeypatch.setenv("MURASAKI_HOME", str(root))
    monkeypatch.setenv("MURASAKI_WORKSPACE", str(tmp_path))
    monkeypatch.delenv("MURASAKI_PROVIDER_FACTORY", raising=False)

    engine, registry = build_engine()

    assert engine.provider is None
    assert len(registry.all()) == len(AgentRegistry(root / "agents").all())


def test_cli_reports_missing_provider_without_fallback(tmp_path):
    env = os.environ.copy()
    env["MURASAKI_HOME"] = str(Path(__file__).resolve().parents[1])
    env["MURASAKI_WORKSPACE"] = str(tmp_path)
    env.pop("MURASAKI_PROVIDER_FACTORY", None)
    result = subprocess.run(
        [sys.executable, "-m", "murasaki.cli", "run", "inspect the project"],
        cwd=Path(__file__).resolve().parents[1],
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )

    assert result.returncode == 2
    assert "use the Murasaki Boss custom agent" in result.stderr
