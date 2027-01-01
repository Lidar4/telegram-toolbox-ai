import io
import zipfile
import pytest
from toolbox.zip_inspector import inspect_zip, ZipInspectionError


def make_zip(entries):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for name, content in entries.items():
            archive.writestr(name, content)
    return buffer.getvalue()


def test_inspects_normal_python_zip_without_execution():
    report = inspect_zip(make_zip({"project/main.py": "print('hello')", "project/requirements.txt": ""}))
    assert report["file_count"] == 2
    assert "main.py" in report["entry_hints"]
    assert report["execution_allowed"] is False


def test_rejects_path_traversal():
    with pytest.raises(ZipInspectionError):
        inspect_zip(make_zip({"../escape.txt": "bad"}))


def test_rejects_oversized_archive():
    with pytest.raises(ZipInspectionError):
        inspect_zip(make_zip({"large.txt": "x" * 100}), max_zip_mb=0)
