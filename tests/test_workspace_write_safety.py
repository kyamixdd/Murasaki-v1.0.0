import pytest

from murasaki.workspace import Workspace, WorkspaceError


def _consent(monkeypatch):
    monkeypatch.setenv("MURASAKI_WRITES_ENABLED", "true")
    monkeypatch.setenv("MURASAKI_WRITES_CONSENT", "I_ALLOW_WORKSPACE_WRITES")


def test_workspace_write_requires_explicit_write_consent(monkeypatch, tmp_path):
    monkeypatch.delenv("MURASAKI_WRITES_ENABLED", raising=False)
    monkeypatch.delenv("MURASAKI_WRITES_CONSENT", raising=False)
    workspace = Workspace(tmp_path)
    with pytest.raises(WorkspaceError, match="Workspace writes are disabled"):
        workspace.write_file("hello.txt", "hello", "REQ-001")


def test_write_preview_does_not_mutate_and_write_can_rollback(monkeypatch, tmp_path):
    _consent(monkeypatch)
    target = tmp_path / "sample.txt"
    target.write_text("before\n", encoding="utf-8")
    workspace = Workspace(tmp_path)
    workspace.requirement_ids = {"REQ-001"}

    preview = workspace.preview_write("sample.txt", "after\n", "REQ-001")
    assert "before" in preview["diff_preview"]
    assert "after" in preview["diff_preview"]
    assert target.read_text(encoding="utf-8") == "before\n"

    record = workspace.write_file("sample.txt", "after\n", "REQ-001")
    assert target.read_text(encoding="utf-8") == "after\n"
    assert record["backup_id"]
    assert (tmp_path / ".murasaki" / "backups" / f"{record['backup_id']}.backup").read_text(encoding="utf-8") == "before\n"

    rolled_back = workspace.rollback_write(record["backup_id"])
    assert rolled_back["rolled_back"] is True
    assert target.read_text(encoding="utf-8") == "before\n"


def test_rollback_refuses_to_overwrite_changes_made_after_write(monkeypatch, tmp_path):
    _consent(monkeypatch)
    target = tmp_path / "sample.txt"
    target.write_text("old", encoding="utf-8")
    workspace = Workspace(tmp_path)
    record = workspace.write_file("sample.txt", "new", "REQ-001")
    target.write_text("later edit", encoding="utf-8")
    with pytest.raises(WorkspaceError, match="target changed"):
        workspace.rollback_write(record["backup_id"])
