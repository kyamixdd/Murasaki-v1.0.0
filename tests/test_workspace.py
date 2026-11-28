from pathlib import Path
import pytest
from murasaki.workspace import Workspace, WorkspaceError

def test_path_escape_is_blocked(tmp_path):
    ws=Workspace(tmp_path)
    with pytest.raises(WorkspaceError): ws.read_file("../outside.txt")

def test_secret_file_write_blocked(tmp_path):
    ws=Workspace(tmp_path)
    with pytest.raises(WorkspaceError): ws.write_file(".env", "secret")

def test_shell_operators_blocked(tmp_path):
    ws=Workspace(tmp_path)
    with pytest.raises(WorkspaceError): ws.run_command("python -V && git status")

def test_unknown_command_blocked(tmp_path):
    ws=Workspace(tmp_path)
    with pytest.raises(WorkspaceError): ws.run_command("curl https://example.com")

def test_desktop_gui_is_disabled_without_explicit_consent(monkeypatch, tmp_path):
    from murasaki.gui import DesktopGUI, GUIError
    monkeypatch.delenv("MURASAKI_GUI_ENABLED", raising=False)
    monkeypatch.delenv("MURASAKI_GUI_CONSENT", raising=False)
    gui = DesktopGUI(Workspace(tmp_path))
    try:
        gui.action("screenshot")
    except GUIError as exc:
        assert "disabled" in str(exc).lower()
    else:
        raise AssertionError("GUI automation must remain disabled by default")
