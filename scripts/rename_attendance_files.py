#!/usr/bin/env python3
"""
Rename attendance image files to ASCII-safe slugs.
Usage:
  python scripts/rename_attendance_files.py --apply
  python scripts/rename_attendance_files.py --dry-run

This script will convert filenames like "attendance_Lê Văn Tùng_...jpg" to
"attendance_Le_Van_Tung_...jpg" by normalizing Unicode and replacing unsafe chars.
"""
import os
import sys
import argparse
import unicodedata
from pathlib import Path


def slugify(s: str) -> str:
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(ch for ch in s if not unicodedata.combining(ch))
    s = ''.join(c if c.isalnum() or c in ('_', '-') else '_' for c in s)
    return s


def fix_mojibake(s: str) -> str:
    """Try to fix mojibake where UTF-8 bytes were decoded as latin-1.

    Example: the bytes for 'Lê' (utf-8) may appear as 'LÃª' when decoded
    incorrectly. This function will attempt to round-trip by encoding the
    current str as latin-1 bytes and decoding as utf-8. If that fails or
    produces the same result, return the original string.
    """
    try:
        # encode as latin-1 to get the original bytes, then decode as utf-8
        repaired = s.encode('latin-1').decode('utf-8')
        if repaired and repaired != s:
            return repaired
    except Exception:
        pass
    return s


def main():
    parser = argparse.ArgumentParser(description="Rename attendance image files to ASCII-safe names")
    parser.add_argument('--dir', '-d', default='uploads/attendance_images', help='Directory with attendance images (default: uploads/attendance_images)')
    parser.add_argument('--apply', action='store_true', help='Perform rename (default: dry-run)')
    args = parser.parse_args()

    base = Path(args.dir)
    if not base.exists():
        print(f"Directory not found: {base.resolve()}")
        sys.exit(1)

    files = sorted([p for p in base.iterdir() if p.is_file()])
    if not files:
        print("No files found.")
        return

    changes = []
    for p in files:
        name = p.name
        # split prefix if startswith "attendance_" else slug whole name
        if name.lower().startswith('attendance_'):
            rest = name[len('attendance_'):]
            # keep extension
            stem, ext = os.path.splitext(rest)
            new_stem = slugify(stem)
            new_name = 'attendance_' + new_stem + ext
        else:
            stem, ext = os.path.splitext(name)
            new_name = slugify(stem) + ext

        if new_name != name:
            src = p
            dst = p.with_name(new_name)
            changes.append((src, dst))

    if not changes:
        print('No filenames need renaming.')
        return

    print('Planned renames:')
    for src, dst in changes:
        print(f'  {src.name} -> {dst.name}')

    if not args.apply:
        print('\nDry-run: no files were changed. Re-run with --apply to perform renames.')
        return

    # Apply changes, but ensure we don't overwrite existing files
    for src, dst in changes:
        if dst.exists():
            print(f'SKIP (target exists): {dst}')
            continue
        try:
            src.rename(dst)
            print(f'RENAMED: {src.name} -> {dst.name}')
        except Exception as e:
            print(f'ERROR renaming {src} -> {dst}: {e}')

if __name__ == '__main__':
    main()
