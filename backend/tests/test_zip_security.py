import io
import zipfile
import pytest
from pathlib import Path
from fastapi import UploadFile, HTTPException
from app.services.repository_service import RepositoryService

def create_zip(files_dict: dict) -> UploadFile:
    """Helper to construct in-memory ZIP UploadFile objects."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as zf:
        for name, content in files_dict.items():
            zf.writestr(name, content)
    buf.seek(0)
    return UploadFile(filename="test_archive.zip", file=buf)

def test_zip_dot_dot_traversal():
    upload = create_zip({"../../malicious.py": "print('attack')"})
    with pytest.raises(HTTPException) as exc_info:
        RepositoryService.extract_zip_safely(upload)
    assert exc_info.value.status_code == 400
    assert "Security violation" in exc_info.value.detail

def test_zip_nested_traversal():
    upload = create_zip({"foo/bar/../../../../evil.py": "print('attack')"})
    with pytest.raises(HTTPException) as exc_info:
        RepositoryService.extract_zip_safely(upload)
    assert exc_info.value.status_code == 400
    assert "Security violation" in exc_info.value.detail

def test_zip_absolute_unix_path():
    upload = create_zip({"/etc/passwd": "root:x:0:0"})
    with pytest.raises(HTTPException) as exc_info:
        RepositoryService.extract_zip_safely(upload)
    assert exc_info.value.status_code == 400
    assert "Security violation" in exc_info.value.detail

def test_zip_windows_drive_letter_rejection():
    upload = create_zip({"C:malicious.py": "print('drive_attack')"})
    with pytest.raises(HTTPException) as exc_info:
        RepositoryService.extract_zip_safely(upload)
    assert exc_info.value.status_code == 400
    assert "Security violation" in exc_info.value.detail

def test_zip_windows_backslash_traversal():
    upload = create_zip({"..\\..\\malicious.py": "print('backslash_attack')"})
    with pytest.raises(HTTPException) as exc_info:
        RepositoryService.extract_zip_safely(upload)
    assert exc_info.value.status_code == 400
    assert "Security violation" in exc_info.value.detail

def test_zip_valid_normal_and_nested_extraction():
    upload = create_zip({
        "main.py": "print('hello')",
        "services/utils/helper.py": "def add(x, y): return x + y",
        "models/schema.py": "class Model: pass"
    })
    extract_path, repo_name = RepositoryService.extract_zip_safely(upload)
    try:
        assert extract_path.exists()
        assert (extract_path / "main.py").exists()
        assert (extract_path / "services" / "utils" / "helper.py").exists()
        assert (extract_path / "models" / "schema.py").exists()
        assert (extract_path / "main.py").read_text() == "print('hello')"
    finally:
        RepositoryService.cleanup_directory(extract_path.parent if extract_path.name == "repo" else extract_path)
