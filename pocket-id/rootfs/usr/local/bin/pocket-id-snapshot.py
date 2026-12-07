#!/usr/bin/env python3
"""Create a verified, atomic SQLite and file snapshot before app upgrades."""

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
RETENTION = 10


def backup_database(source: Path, destination: Path):
    destination.parent.mkdir(parents=True, exist_ok=True)
    try:
        with closing(sqlite3.connect(f"file:{source.as_posix()}?mode=ro", uri=True)) as input_db:
            check = input_db.execute("PRAGMA quick_check").fetchone()
            if not check or check[0] != "ok":
                raise RuntimeError(f"SQLite integrity check failed for {source.name}")
            with closing(sqlite3.connect(destination)) as output_db:
                input_db.backup(output_db)
                saved = output_db.execute("PRAGMA integrity_check").fetchone()
                if not saved or saved[0] != "ok":
                    raise RuntimeError(f"Snapshot verification failed for {source.name}")
    except sqlite3.Error as error:
        raise RuntimeError(f"Could not verify SQLite database {source.name}: {error}") from error


def copy_uploads(source: Path, destination: Path):
    if not source.is_dir():
        return
    for path in source.rglob("*"):
        if path.is_symlink():
            raise RuntimeError(f"Refusing to snapshot a symlink under uploads: {path.relative_to(source)}")
    shutil.copytree(source, destination)


def create_snapshot(data_dir: Path, reason: str, retain: int = RETENTION):
    if not re.fullmatch(r"[A-Za-z0-9._-]{1,100}", reason):
        raise ValueError("Snapshot reason contains unsupported characters")
    existing = [data_dir / name for name in DATABASES if (data_dir / name).is_file()]
    if not existing:
        return None
    root = data_dir / ".snapshots"
    root.mkdir(parents=True, exist_ok=True)
    suffix = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    staging = Path(tempfile.mkdtemp(prefix=".snapshot-", dir=root))
    destination = root / f"{suffix}_{reason}"
    try:
        for database in existing:
            backup_database(database, staging / database.name)
        uploads = data_dir / "uploads"
        if uploads.is_dir():
            copy_uploads(uploads, staging / "uploads")
        for filename in FILES:
            source = data_dir / filename
            if source.is_file():
                shutil.copy2(source, staging / filename)
        metadata = {
            "created_at": datetime.now(timezone.utc).isoformat(),
            "reason": reason,
            "databases": [path.name for path in existing],
        }
        (staging / "snapshot.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
        os.replace(staging, destination)
        snapshots = sorted((path for path in root.iterdir() if path.is_dir() and not path.name.startswith(".")),
                           key=lambda path: path.stat().st_mtime, reverse=True)
        for expired in snapshots[retain:]:
            shutil.rmtree(expired)
        return destination
    except Exception:
        shutil.rmtree(staging, ignore_errors=True)
        raise


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default="/config/pocket-id")
    parser.add_argument("--reason", default="manual")
    args = parser.parse_args()
    result = create_snapshot(Path(args.data_dir), args.reason)
    if result:
        print(f"Verified pre-upgrade snapshot created: {result.name}")
    else:
        print("No Pocket ID database exists yet; no pre-upgrade snapshot is needed.")


if __name__ == "__main__":
    main()
