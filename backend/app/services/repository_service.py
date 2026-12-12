import os
import re
import stat
import shutil
import zipfile
import tempfile
import uuid
from pathlib import Path
from typing import List, Tuple
from fastapi import UploadFile, HTTPException
from app.config import settings

IGNORED_DIRECTORIES = {
    ".git", ".svn", ".hg",
    "node_modules",
    "__pycache__",
    ".venv", "venv", "env", ".env",
    "build", "dist", ".egg-info",
    ".pytest_cache", ".mypy_cache", ".ruff_cache",
    ".idea", ".vscode"
}

class RepositoryService:
    @staticmethod
    def extract_zip_safely(upload_file: UploadFile) -> Tuple[Path, str]:
        """
        Extracts an uploaded zip archive safely into an isolated temporary directory.
        Strictly guards against Zip Slip / directory traversal, absolute paths,
        Windows drive letter paths, symlink attacks, and out-of-boundary writes.
        """
        temp_dir = Path(tempfile.mkdtemp(prefix="codelens_extract_", dir=str(settings.TEMP_UPLOAD_DIR)))
        zip_path = temp_dir / f"upload_{uuid.uuid4().hex}.zip"

        # Check upload size while streaming to disk
        bytes_written = 0
        with open(zip_path, "wb") as f:
            while chunk := upload_file.file.read(1024 * 64):
                bytes_written += len(chunk)
                if bytes_written > settings.MAX_UPLOAD_SIZE_BYTES:
                    shutil.rmtree(temp_dir, ignore_errors=True)
                    raise HTTPException(
                        status_code=413,
                        detail=f"Uploaded ZIP exceeds maximum allowed size of {settings.MAX_UPLOAD_SIZE_BYTES // (1024*1024)}MB."
                    )
                f.write(chunk)

        repo_name = Path(upload_file.filename or "repository").stem

        # Validate and extract archive safely
        try:
            with zipfile.ZipFile(zip_path, 'r') as zf:
                extract_target = (temp_dir / "repo").resolve()
                extract_target.mkdir(parents=True, exist_ok=True)

                for member in zf.infolist():
                    raw_name = member.filename

                    # 1. Reject empty names or leading separators (absolute Unix paths)
                    if not raw_name or raw_name.startswith(("/", "\\")):
                        raise HTTPException(
                            status_code=400,
                            detail=f"Security violation: Archive contains absolute path entry: '{raw_name}'."
                        )

                    # 2. Reject Windows drive letter paths (e.g. C:foo, D:/bar)
                    if re.match(r'^[a-zA-Z]:', raw_name):
                        raise HTTPException(
                            status_code=400,
                            detail=f"Security violation: Archive contains Windows drive path entry: '{raw_name}'."
                        )

                    # 3. Reject symlinks (prevent symlink-based directory escape)
                    mode = member.external_attr >> 16
                    if stat.S_ISLNK(mode):
                        raise HTTPException(
                            status_code=400,
                            detail=f"Security violation: Archive contains symbolic link entry: '{raw_name}'."
                        )

                    # 4. Normalize and check for traversal sequences
                    norm_parts = Path(raw_name).parts
                    if ".." in norm_parts or raw_name.startswith(".."):
                        raise HTTPException(
                            status_code=400,
                            detail=f"Security violation: Archive contains relative path traversal (Zip Slip): '{raw_name}'."
                        )

                    # 5. Construct and canonicalize destination path
                    target_file = (extract_target / raw_name).resolve()

                    # 6. Canonical containment check: target MUST be strictly inside extract_target
                    try:
                        if not target_file.is_relative_to(extract_target):
                            raise HTTPException(
                                status_code=400,
                                detail=f"Security violation: Archive member '{raw_name}' resolves outside extraction root."
                            )
                    except AttributeError:
                        if not str(target_file).startswith(str(extract_target)):
                            raise HTTPException(
                                status_code=400,
                                detail=f"Security violation: Archive member '{raw_name}' resolves outside extraction root."
                            )

                    # Target cannot equal the root itself
                    if target_file == extract_target:
                        continue

                    # 7. Extract safely
                    if member.is_dir():
                        target_file.mkdir(parents=True, exist_ok=True)
                    else:
                        target_file.parent.mkdir(parents=True, exist_ok=True)
                        with zf.open(member) as src, open(target_file, "wb") as dst:
                            shutil.copyfileobj(src, dst)

            # Remove zip archive file itself, leaving only extracted contents
            zip_path.unlink(missing_ok=True)

            # If zip contained a single top-level folder, set extract_target to that folder
            extracted_items = list(extract_target.iterdir())
            if len(extracted_items) == 1 and extracted_items[0].is_dir():
                return extracted_items[0], repo_name

            return extract_target, repo_name
        except HTTPException:
            shutil.rmtree(temp_dir, ignore_errors=True)
            raise
        except zipfile.BadZipFile:
            shutil.rmtree(temp_dir, ignore_errors=True)
            raise HTTPException(status_code=400, detail="Uploaded file is not a valid ZIP archive.")
        except Exception as e:
            shutil.rmtree(temp_dir, ignore_errors=True)
            raise HTTPException(status_code=500, detail=f"Archive extraction failed: {str(e)}")

    @staticmethod
    def discover_python_files(repo_path: Path) -> List[Path]:
        """Discovers valid Python source files while ignoring third-party, cache, and virtual environment dirs."""
        python_files = []
        
        for root, dirs, files in os.walk(repo_path):
            # Prune ignored directories in-place
            dirs[:] = [d for d in dirs if d not in IGNORED_DIRECTORIES and not d.startswith(".")]

            for file in files:
                if file.endswith(".py"):
                    full_path = Path(root) / file
                    try:
                        # Skip files exceeding max size limit (e.g. 2MB)
                        if full_path.stat().st_size <= settings.MAX_FILE_SIZE_FOR_ANALYSIS_BYTES:
                            python_files.append(full_path)
                    except Exception:
                        continue

        return sorted(python_files)

    @staticmethod
    def cleanup_directory(dir_path: Path):
        """Safely removes a temporary analysis directory."""
        try:
            if dir_path.exists() and str(dir_path.resolve()).startswith(str(settings.TEMP_UPLOAD_DIR.resolve())):
                shutil.rmtree(dir_path, ignore_errors=True)
        except Exception:
            pass
