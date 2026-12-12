#!/usr/bin/env python3
"""
CodeLens Dataset Builder Script.
Extracts 18 structural and complexity features from Python code into tabular CSV data.
"""
import sys
import argparse
from pathlib import Path

# Add backend to sys.path
backend_dir = Path(__file__).resolve().parent.parent / "backend"
sys.path.insert(0, str(backend_dir))

from app.services.dataset_service import DatasetService

def main():
    parser = argparse.ArgumentParser(description="Extract 18-feature defect prediction dataset from a Python project.")
    parser.add_argument("--repo-path", required=True, help="Path to Python repository directory.")
    parser.add_argument("--output-csv", default=None, help="Path to output CSV file.")
    parser.add_argument("--source-tag", default="LOCAL_REPO", help="Data source tag (e.g. REAL_PUBLIC_DATA, LOCAL_REPO).")
    args = parser.parse_args()

    repo_path = Path(args.repo_path)
    if not repo_path.exists():
        print(f"Error: Target path '{repo_path}' does not exist.")
        sys.exit(1)

    print(f"[*] Extracting features from {repo_path}...")
    df = DatasetService.extract_features_from_directory(
        repo_path,
        source_label=args.source_tag,
        heuristic_labeling=True
    )

    if df.empty:
        print("[-] No Python files found or no features could be extracted.")
        sys.exit(1)

    out_csv = Path(args.output_csv) if args.output_csv else backend_dir / "datasets" / f"dataset_{repo_path.name}.csv"
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_csv, index=False)

    print(f"[+] Successfully extracted {len(df)} records with {len(df.columns)} columns.")
    print(f"[+] Output written to: {out_csv.resolve()}")
    print("[*] Label distribution:")
    print(df["defect_prone"].value_counts().to_dict())

if __name__ == "__main__":
    main()
