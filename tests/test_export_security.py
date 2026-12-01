import os
import pytest

from app.models import Task
from app.services import export_service


def test_legitimate_export_and_read_inside_export_dir(tmp_path, monkeypatch):
    export_dir = tmp_path / "exports"
    export_dir.mkdir()
    monkeypatch.setattr(export_service, "EXPORT_DIR", str(export_dir))

    task = Task(id=1, title="Legit Task", description="ok", status="todo", priority="medium", completed=False)
    out_path = export_service.export_tasks_to_file([task], "legit.json", fmt="json")
    assert out_path is not None
    assert os.path.isfile(out_path)

    content = export_service.read_exported_file("legit.json")
    assert "Legit Task" in content


def test_read_exported_file_blocks_path_traversal(tmp_path, monkeypatch):
    export_dir = tmp_path / "exports"
    export_dir.mkdir()
    outside_secret = tmp_path / "outside_secret.txt"
    outside_secret.write_text("HARMLESS_OUTSIDE_MARKER", encoding="utf-8")

    monkeypatch.setattr(export_service, "EXPORT_DIR", str(export_dir))

    with pytest.raises((ValueError, PermissionError, FileNotFoundError)):
        result = export_service.read_exported_file("../outside_secret.txt")
        if "HARMLESS_OUTSIDE_MARKER" in result:
            pytest.fail("Path traversal escaped EXPORT_DIR and read outside file")
