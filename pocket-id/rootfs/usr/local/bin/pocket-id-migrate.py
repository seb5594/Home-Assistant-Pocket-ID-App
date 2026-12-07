#!/usr/bin/env python3
"""Safely import Pocket ID data from an encrypted or unencrypted Supervisor backup."""

import argparse
from contextlib import closing
import json
import os
import re
import shutil
import sqlite3
import sys
import tarfile
import tempfile
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

try:
    from securetar import InvalidPasswordError, SecureTarError, SecureTarFile
except ImportError as error:  # pragma: no cover - exercised in the built image
    raise SystemExit("securetar runtime dependency is missing; refusing Supervisor backup import") from error


class MigrationError(RuntimeError):
    """The selected Supervisor backup cannot be safely imported."""


MAX_BACKUP_METADATA = 1024 * 1024
MAX_FILE_SIZE = 8 * 1024 * 1024 * 1024
MAX_IMPORT_SIZE = 32 * 1024 * 1024 * 1024
LEGACY_KEY_NAMES = {"encryption_key", ".encryption_key"}
DATABASES = {"pocket-id.db", "francis.db"}
VERSION_RE = re.compile(r"^v?(\d+)\.(\d+)\.(\d+)(?:[-+]([0-9A-Za-z.-]+))?$")


def safe_parts(name: str) -> tuple[str, ...]:
    normalized = name.replace("\\", "/")
    path = PurePosixPath(normalized)
    if path.is_absolute() or any(part in ("..", "") for part in path.parts):
        raise MigrationError(f"Unsafe path in Supervisor backup: {name!r}")
    return tuple(part for part in path.parts if part not in (".", "/"))


def metadata_member(archive: tarfile.TarFile):
    for member in archive.getmembers():
        if PurePosixPath(member.name).name == "backup.json" and member.isfile():
            if member.size > MAX_BACKUP_METADATA:
                raise MigrationError("Supervisor backup metadata is unexpectedly large")
            stream = archive.extractfile(member)
            if stream is None:
                raise MigrationError("Supervisor backup metadata could not be read")
            return json.loads(stream.read().decode("utf-8"))
    raise MigrationError("This TAR file has no Supervisor backup.json metadata")


def components(metadata: dict) -> list[dict]:
    values = metadata.get("addons") or metadata.get("apps") or []
    return [entry for entry in values if isinstance(entry, dict)]


def is_legacy_pocket_id(entry: dict) -> bool:
    slug = str(entry.get("slug", "")).casefold()
    name = str(entry.get("name", "")).casefold()
    return "pocket-id" in slug or name.strip() == "pocket id"


def archive_name(archive: tarfile.TarFile, component: dict):
    slug = str(component.get("slug", ""))
    candidates = {f"{slug}.tar", f"{slug}.tar.gz"}
    found = [member for member in archive.getmembers()
             if member.isfile() and PurePosixPath(member.name).name in candidates]
    if len(found) != 1:
        raise MigrationError(f"Backup does not contain one unambiguous archive for {slug or 'Pocket ID'}")
    return found[0]


def inspect_backup(path: Path):
    try:
        with tarfile.open(path, "r:*") as archive:
            metadata = metadata_member(archive)
            matches = [entry for entry in components(metadata) if is_legacy_pocket_id(entry)]
            return [(entry, archive_name(archive, entry)) for entry in matches]
    except (OSError, tarfile.TarError, json.JSONDecodeError, KeyError) as error:
        raise MigrationError(f"Could not inspect Supervisor backup {path.name}: {error}") from error


def list_backups(backup_dir: Path):
    if not backup_dir.is_dir():
        return []
    return sorted((path for path in backup_dir.iterdir()
                   if path.is_file() and (path.name.endswith(".tar") or path.name.endswith(".tar.gz"))),
                  key=lambda path: (path.stat().st_mtime, path.name), reverse=True)


def find_source(backup_dir: Path, selected: str):
    if selected:
        name = Path(selected).name
        if name != selected or name in (".", ".."):
            raise MigrationError("migration_backup must be a filename from the read-only /backup folder")
        path = backup_dir / name
        if not path.is_file():
            raise MigrationError(f"Selected backup was not found in /backup: {name}")
        matches = inspect_backup(path)
        if len(matches) != 1:
            raise MigrationError("Selected Supervisor backup must contain exactly one Pocket ID add-on")
        return path, matches[0][0], matches[0][1]

    found = []
    for path in list_backups(backup_dir):
        try:
            matches = inspect_backup(path)
        except MigrationError:
            continue  # Ignore unrelated or malformed backups during automatic discovery.
        found.extend((path, entry, member) for entry, member in matches)
    if len(found) > 1:
        names = ", ".join(f"{backup.name} ({entry.get('slug', 'Pocket ID')})" for backup, entry, _ in found)
        raise MigrationError("More than one Pocket ID backup was found; set migration_backup explicitly: " + names)
    if not found:
        return None
    return found[0]


def relative_data_path(name: str) -> tuple[str, ...]:
    parts = safe_parts(name)
    if parts and parts[0] == "data":
        parts = parts[1:]
    return parts


def copy_member(source, destination: Path, size: int, total: int) -> int:
    if size < 0 or size > MAX_FILE_SIZE or total + size > MAX_IMPORT_SIZE:
        raise MigrationError("Pocket ID backup exceeds the safe import size limit")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("xb") as output:
        shutil.copyfileobj(source, output, length=1024 * 1024)
        output.flush()
        os.fsync(output.fileno())
    if destination.stat().st_size != size:
        raise MigrationError(f"Backup file size changed while reading: {destination.name}")
    return total + size


def collect_payload(inner_tar, raw_dir: Path):
    seen = set()
    total = 0
    key_found = False
    database_found = False
    for member in inner_tar:
        if member.isdir():
            continue
        if not member.isfile():
            if "pocket-id" in member.name.casefold() or "uploads" in member.name.casefold():
                raise MigrationError("Pocket ID data archive contains a link or special file")
            continue
        parts = relative_data_path(member.name)
        if not parts:
            continue
        relative = PurePosixPath(*parts)
        name = relative.name
        relevant = (
            name in DATABASES
            or name in {f"{db}-wal" for db in DATABASES}
            or name in {f"{db}-shm" for db in DATABASES}
            or (len(parts) >= 2 and parts[0] == "uploads")
            or name in LEGACY_KEY_NAMES and (len(parts) == 1 or parts[-2] == "secrets")
        )
        if not relevant:
            continue
        key = str(relative)
        if key in seen:
            raise MigrationError(f"Duplicate file in Pocket ID backup: {key}")
        seen.add(key)
        stream = inner_tar.extractfile(member)
        if stream is None:
            raise MigrationError(f"Could not read file from Pocket ID backup: {key}")
        output_name = name if name in LEGACY_KEY_NAMES else key
        total = copy_member(stream, raw_dir / output_name, member.size, total)
        key_found |= name in LEGACY_KEY_NAMES
        database_found |= name == "pocket-id.db"
    if not database_found:
        raise MigrationError("Pocket ID backup has no pocket-id.db; no data was imported")
    return total, key_found


def find_raw_file(raw_dir: Path, filename: str):
    matches = list(raw_dir.rglob(filename))
    if len(matches) > 1:
        raise MigrationError(f"More than one {filename} was found in the add-on backup")
    return matches[0] if matches else None


def sqlite_backup(source: Path, destination: Path):
    destination.parent.mkdir(parents=True, exist_ok=True)
    try:
        with closing(sqlite3.connect(f"file:{source.as_posix()}?mode=ro", uri=True)) as source_db:
            check = source_db.execute("PRAGMA quick_check").fetchone()
            if not check or check[0] != "ok":
                raise MigrationError(f"SQLite integrity check failed for {source.name}")
            with closing(sqlite3.connect(destination)) as target_db:
                source_db.backup(target_db)
                target_check = target_db.execute("PRAGMA integrity_check").fetchone()
                if not target_check or target_check[0] != "ok":
                    raise MigrationError(f"SQLite verification failed for imported {source.name}")
    except sqlite3.Error as error:
        raise MigrationError(f"Could not verify {source.name}: {error}") from error


def build_data(raw_dir: Path, data_dir: Path, has_key: bool, key_is_configured: bool):
    pocket_db = find_raw_file(raw_dir, "pocket-id.db")
    if pocket_db is None:
        raise MigrationError("Pocket ID backup has no pocket-id.db")
    sqlite_backup(pocket_db, data_dir / "pocket-id.db")
    francis_db = find_raw_file(raw_dir, "francis.db")
    if francis_db:
        sqlite_backup(francis_db, data_dir / "francis.db")
    uploads = raw_dir / "uploads"
    if uploads.is_dir():
        shutil.copytree(uploads, data_dir / "uploads", dirs_exist_ok=True)
    key = find_raw_file(raw_dir, "encryption_key") or find_raw_file(raw_dir, ".encryption_key")
    if key:
        shutil.copyfile(key, data_dir / ".encryption_key")
        (data_dir / ".encryption_key").chmod(0o600)
    if not (has_key or key or key_is_configured):
        raise MigrationError(
            "Legacy backup has no encryption key. Configure the original Pocket ID key in encryption_key or encryption_key_file before importing."
        )


def version_parts(value: str):
    match = VERSION_RE.fullmatch(value.strip())
    if not match:
        raise MigrationError(f"Cannot safely compare Pocket ID versions: {value!r}")
    major, minor, patch, prerelease = match.groups()
    return (int(major), int(minor), int(patch)), prerelease


def ensure_compatible_upgrade(data_dir: Path, upstream_version: str, allow_downgrade: bool = False):
    """Block a legacy import from starting on an older/unverifiable Pocket ID server build."""
    source_metadata = data_dir / ".migration-source.json"
    if not source_metadata.is_file():
        return
    metadata = json.loads(source_metadata.read_text(encoding="utf-8"))
    source_version = str(metadata.get("source_addon_version", ""))
    source_numbers, source_suffix = version_parts(source_version)
    target_numbers, target_suffix = version_parts(upstream_version)
    if allow_downgrade:
        return
    is_older = target_numbers < source_numbers or (
        target_numbers == source_numbers and source_suffix is None and target_suffix is not None
    ) or (target_numbers == source_numbers and source_suffix and target_suffix and source_suffix != target_suffix)
    if is_older:
        raise MigrationError(
            f"Imported Pocket ID {source_version} data is newer than this upstream build {upstream_version}. "
            "The app will not start against a potentially newer database schema. Keep the source backup and "
            "wait for a compatible upstream build, or explicitly enable allow_downgrade after reviewing the risk."
        )


def import_backup(backup_dir: Path, target: Path, selected: str, password: str, key_is_configured: bool):
    if target.exists():
        if any(target.iterdir()):
            raise MigrationError("App data already exists; refusing to overwrite it with a legacy backup")
        target.rmdir()
    source = find_source(backup_dir, selected)
    if source is None:
        return None
    backup, entry, inner_member = source
    stage_root = Path(tempfile.mkdtemp(prefix=".pocket-id-migration-", dir=target.parent))
    raw_dir, data_dir = stage_root / "raw", stage_root / "data"
    raw_dir.mkdir()
    data_dir.mkdir()
    try:
        with tarfile.open(backup, "r:*") as outer:
            stream = outer.extractfile(inner_member)
            if stream is None:
                raise MigrationError("Pocket ID add-on archive could not be read")
            compressed = inner_member.name.endswith(".gz")
            try:
                with SecureTarFile(fileobj=stream, gzip=compressed, password=password or None) as inner:
                    total, has_key = collect_payload(inner, raw_dir)
            except InvalidPasswordError as error:
                raise MigrationError("Supervisor backup password is wrong or missing") from error
            except SecureTarError as error:
                raise MigrationError(f"Could not decrypt the Pocket ID backup; check its password: {error}") from error
            except (tarfile.TarError, OSError, ValueError) as error:
                raise MigrationError(f"Pocket ID add-on archive is invalid: {error}") from error
        build_data(raw_dir, data_dir, has_key, key_is_configured)
        (data_dir / ".migration-source.json").write_text(json.dumps({
            "backup": backup.name,
            "source_addon_slug": str(entry.get("slug", "")),
            "source_addon_version": str(entry.get("version", "")),
            "source_addon_name": str(entry.get("name", "Pocket ID")),
            "imported_at": datetime.now(timezone.utc).isoformat(),
            "verified_bytes": total,
        }, indent=2) + "\n", encoding="utf-8")
        if target.exists():
            raise MigrationError("App data appeared during migration; refusing to overwrite it")
        os.replace(data_dir, target)
        return backup.name
    finally:
        shutil.rmtree(stage_root, ignore_errors=True)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--backup-dir", default="/backup")
    parser.add_argument("--target", required=True)
    parser.add_argument("--selected", default="")
    parser.add_argument("--options", default="/data/options.json")
    parser.add_argument("--check-compatibility", action="store_true")
    parser.add_argument("--upstream-version", default="")
    parser.add_argument("--allow-downgrade", action="store_true")
    args = parser.parse_args()
    if args.check_compatibility:
        ensure_compatible_upgrade(Path(args.target), args.upstream_version, args.allow_downgrade)
        return 0
    options_path = Path(args.options)
    options = json.loads(options_path.read_text(encoding="utf-8")) if options_path.is_file() else {}
    if not isinstance(options, dict):
        raise MigrationError("Home Assistant options are invalid")
    result = import_backup(
        Path(args.backup_dir), Path(args.target), args.selected,
        os.environ.get("MIGRATION_BACKUP_PASSWORD", ""),
        bool(options.get("encryption_key") or options.get("encryption_key_file")),
    )
    if result:
        print(f"Verified Pocket ID data from Supervisor backup {result}; original backup remains unchanged.")
    else:
        print("No legacy Pocket ID backup found; continuing with a new installation.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (MigrationError, OSError, json.JSONDecodeError) as error:
        print(f"Migration aborted before app startup: {error}", file=sys.stderr)
        raise SystemExit(1)
