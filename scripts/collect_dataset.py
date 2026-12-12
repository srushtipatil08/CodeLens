#!/usr/bin/env python3
"""
CodeLens Dataset Collector Script.
Collects and indexes Python repositories for software metric extraction.
"""
import sys
import argparse
from pathlib import Path

# Add backend to sys.path
backend_dir = Path(__file__).resolve().parent.parent / "backend"
sys.path.insert(0, str(backend_dir))

from app.services.repository_service import RepositoryService

def main():
    parser = argparse.ArgumentParser(description="Collect and discover Python source files for CodeLens dataset pipeline.")
    parser.add_argument("--repo-path", required=True, help="Path to local Python repository or source folder.")
    parser.add_argument("--output-list", default="discovered_files.txt", help="Path to write discovered file paths.")
    args = parser.parse_args()

    repo_path = Path(args.repo_path)
    if not repo_path.exists():
        print(f"Error: Target path '{repo_path}' does not exist.")
        sys.exit(1)

    print(f"[*] Discovering Python files in {repo_path}...")
    files = RepositoryService.discover_python_files(repo_path)
    print(f"[+] Found {len(files)} eligible Python source files.")

    out_p = Path(args.output_list)
    with open(out_p, "w", encoding="utf-8") as f:
        for p in files:
            f.write(f"{p}\n")

    print(f"[+] File list written to {out_p.resolve()}")

if __name__ == "__main__":
    main()
