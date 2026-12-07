#!/usr/bin/env python3
"""Restore one verified app snapshot by swapping whole data directories atomically."""

import argparse
from contextlib import closing
import json
import os
import re
import shutil
import sqlite3
import tempfile
from datetime import datetime, timezone
from pathlib import Path

DATABASES = ("pocket-id.db", "francis.db")
FILES = (".encryption_key", ".migration-source.json", ".last_running_version", "GeoLite2-City.mmdb")


def verify_db(path: Path):
    try:
        with closing(sqlite3.connect(f"file:{path.as_posix()}?mode=ro", uri=True)) as db:
            result = db.execute("PRAGMA quick_check").fetchone()
            if not result or result[0] != "ok":
                raise RuntimeError(f"Snapshot database is corrupt: {path.name}")
    except sqlite3.Error as error:
        raise RuntimeError(f"Could not verify snapshot database {path.name}: {error}") from error


def restore_snapshot(data_dir: Path, selection: str, marker: Path):
    if not selection or Path(selection).name != selection or not re.fullmatch(r"[A-Za-z0-9._-]{1,140}", selection):
        raise ValueError("restore_snapshot must be the name of a snapshot folder")
    if marker.is_file() and marker.read_text(encoding="utf-8").strip() == selection:
        print(f"Snapshot {selection} was already restored; leaving current data unchanged.")
        return None
    source = data_dir / ".snapshots" / selection
    if not source.is_dir() or source.is_symlink():
        raise RuntimeError(f"Snapshot not found or unsafe: {selection}")
    metadata_file = source / "snapshot.json"
    if not metadata_file.is_file() or metadata_file.is_symlink():
        raise RuntimeError("Selected snapshot has missing or unsafe metadata")
    metadata = json.loads(metadata_file.read_text(encoding="utf-8"))
    database_names = metadata.get("databases", [])
    if not isinstance(database_names, list) or any(not isinstance(name, str) for name in database_names):
        raise RuntimeError("Snapshot database list is invalid")
    if "pocket-id.db" not in database_names:
        raise RuntimeError("Selected snapshot does not contain pocket-id.db")
    parent = data_dir.parent
    staging = Path(tempfile.mkdtemp(prefix=".pocket-id-restore-", dir=parent))
    quarantine = parent / (".pocket-id-before-restore-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ"))
    swapped = False
    try:
        for filename in database_names:
            if filename not in DATABASES:
                raise RuntimeError("Snapshot metadata contains an unknown database")
            database = source / filename
            if not database.is_file() or database.is_symlink():
                raise RuntimeError(f"Snapshot is missing {filename}")
            shutil.copy2(database, staging / filename)
            verify_db(staging / filename)
        uploads = source / "uploads"
        if uploads.is_dir():
            if uploads.is_symlink() or any(path.is_symlink() for path in uploads.rglob("*")):
                raise RuntimeError("Snapshot uploads contain a symlink")
            shutil.copytree(uploads, staging / "uploads")
        for filename in FILES:
            file = source / filename
            if file.is_file() and not file.is_symlink():
                shutil.copy2(file, staging / filename)
        snapshots = staging / ".snapshots"
        snapshots.mkdir()
        selected_copy = snapshots / selection
        selected_copy.mkdir()
        for filename in database_names:
            shutil.copy2(source / filename, selected_copy / filename)
        for filename in FILES:
            item = source / filename
            if item.is_file() and not item.is_symlink():
                shutil.copy2(item, selected_copy / filename)
        if uploads.is_dir():
            shutil.copytree(uploads, selected_copy / "uploads")
        shutil.copy2(metadata_file, selected_copy / "snapshot.json")

        if data_dir.exists():
            os.replace(data_dir, quarantine)
        try:
            os.replace(staging, data_dir)
            swapped = True
            marker.parent.mkdir(parents=True, exist_ok=True)
            temporary_marker = marker.with_name(marker.name + ".tmp")
            temporary_marker.write_text(selection + "\n", encoding="utf-8")
            os.replace(temporary_marker, marker)
        except Exception:
            if swapped and data_dir.exists():
                failed_restore = parent / (".pocket-id-failed-restore-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ"))
                os.replace(data_dir, failed_restore)
            if quarantine.exists() and not data_dir.exists():
                os.replace(quarantine, data_dir)
            raise
        return quarantine if quarantine.exists() else None
    finally:
        shutil.rmtree(staging, ignore_errors=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default="/config/pocket-id")
    parser.add_argument("--selection", required=True)
    parser.add_argument("--marker", default="/config/.pocket-id-restore-applied")
    args = parser.parse_args()
    result = restore_snapshot(Path(args.data_dir), args.selection, Path(args.marker))
    if result:
        print(f"Snapshot restored. Previous data retained at {result}")


if __name__ == "__main__":
    main()
