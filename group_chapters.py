#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
group_chapters.py

Group split chapter PDFs into per-author folders (by the 'name' column in an Excel file),
and compress each author's folder into a ZIP.

Excel columns expected (case-sensitive):
- name
- chapter name chinese       (unused, but preserved for future extensions)
- chapter name               (unused, but preserved for future extensions)
- file_path                  (full path to the split PDF file)

Usage:
  python group_chapters.py --xlsx /path/to/chapters_assignment.xlsx \
                           --out-dir /path/to/output \
                           [--move] [--overwrite] [--zip-only] [--dry-run]

Options:
  --xlsx         Path to the Excel (.xlsx) file.
  --out-dir      Root directory where author folders will be created.
  --move         Move files instead of copying (default is copy).
  --overwrite    Overwrite existing files if a file with the same name already exists.
  --zip-only     Skip copying/moving and only (re)create ZIPs for already-existing folders.
  --dry-run      Print what would be done, without modifying files.

Notes:
- The script is careful with invalid path characters in folder names.
- ZIPs are created as <out-dir>/<sanitized-name>.zip
"""

import argparse
import os
import re
import shutil
from pathlib import Path

import pandas as pd


def sanitize_for_fs(name: str) -> str:
    """Sanitize a string to be safe for folder/file names across platforms."""
    if name is None:
        return "unknown"
    s = str(name).strip()
    # replace invalid characters on Windows/macOS/Linux
    s = re.sub(r'[\\/:*?"<>|]+', "_", s)
    # collapse whitespace and dots/underscores at ends
    s = re.sub(r"\s+", " ", s).strip(" ._")
    return s or "unknown"


def copy_or_move(src: Path, dst: Path, move: bool, overwrite: bool, dry_run: bool) -> None:
    """Copy or move src -> dst respecting flags."""
    if not src.exists():
        print(f"[WARN] Missing file: {src}")
        return
    if dst.exists():
        if overwrite:
            if dry_run:
                print(f"[DRY] Overwrite: {dst}  (from {src})")
            else:
                if dst.is_file():
                    dst.unlink()
                else:
                    shutil.rmtree(dst)
        else:
            print(f"[SKIP] Exists (use --overwrite): {dst}")
            return

    if dry_run:
        print(f"[DRY] {'Move' if move else 'Copy'}: {src} -> {dst}")
        return

    dst.parent.mkdir(parents=True, exist_ok=True)
    if move:
        shutil.move(str(src), str(dst))
    else:
        shutil.copy2(src, dst)


def zip_folder(folder: Path, zip_path: Path, dry_run: bool) -> None:
    """Create a ZIP archive for 'folder' at 'zip_path' (without extension)."""
    # shutil.make_archive expects base_name without extension, adds .zip
    base_name = str(zip_path.with_suffix(""))  # remove extension if present
    if dry_run:
        print(f"[DRY] Zip: {folder} -> {base_name}.zip")
        return
    if not folder.exists():
        print(f"[WARN] Cannot zip missing folder: {folder}")
        return
    # Remove old zip if exists (shutil.make_archive won't overwrite nicely)
    zip_full = Path(base_name + ".zip")
    if zip_full.exists():
        zip_full.unlink()
    shutil.make_archive(base_name, "zip", root_dir=str(folder))


def main():
    ap = argparse.ArgumentParser(description="Group split chapter PDFs by author and zip.")
    ap.add_argument("--xlsx", required=True, type=Path, help="Path to chapters_assignment.xlsx")
    ap.add_argument("--out-dir", required=True, type=Path, help="Output root directory")
    ap.add_argument("--move", action="store_true", help="Move files instead of copying")
    ap.add_argument("--overwrite", action="store_true", help="Overwrite existing files")
    ap.add_argument("--zip-only", action="store_true", help="Only (re)create ZIPs for existing folders")
    ap.add_argument("--dry-run", action="store_true", help="Print actions without changing files")
    args = ap.parse_args()

    if not args.xlsx.exists():
        raise SystemExit(f"Excel not found: {args.xlsx}")

    try:
        df = pd.read_excel(args.xlsx)
    except Exception as e:
        raise SystemExit(f"Failed to read Excel: {e}")

    required_cols = {"name", "file_path"}
    missing = required_cols - set(df.columns)
    if missing:
        raise SystemExit(f"Excel missing required columns: {', '.join(sorted(missing))}")

    out_root = args.out_dir
    if not args.dry_run:
        out_root.mkdir(parents=True, exist_ok=True)

    # Group rows by author name
    grouped = {}
    for _, row in df.iterrows():
        name_raw = row.get("name", "unknown")
        file_path = row.get("file_path", "")
        if not isinstance(file_path, str) or not file_path:
            continue
        name_clean = sanitize_for_fs(name_raw)
        grouped.setdefault(name_clean, []).append(file_path)

    # Copy/move files into per-author folders
    if not args.zip_only:
        for name, files in grouped.items():
            author_dir = out_root / name
            for fp in files:
                src = Path(fp)
                if not src.suffix.lower() == ".pdf":
                    print(f"[SKIP] Not a PDF: {src}")
                    continue
                dst = author_dir / src.name
                copy_or_move(src, dst, move=args.move, overwrite=args.overwrite, dry_run=args.dry_run)

    # Zip each author's folder
    for name in grouped.keys():
        author_dir = out_root / name
        zip_base = out_root / sanitize_for_fs(name)
        zip_folder(author_dir, zip_base.with_suffix(".zip"), dry_run=args.dry_run)

    print("[DONE] Grouping and zipping complete.")


if __name__ == "__main__":
    main()
