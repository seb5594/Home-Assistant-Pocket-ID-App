#!/usr/bin/env python3
"""Safely import Pocket ID data from an encrypted or unencrypted Supervisor backup."""

import argparse
from contextlib import closing
import ipaddress
import json
import os
import re
import shutil
import sqlite3
import sys
import tarfile
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

try:
    from securetar import InvalidPasswordError, SecureTarError, SecureTarFile
except ImportError as error:  # pragma: no cover - exercised in the built image
    raise SystemExit("securetar runtime dependency is missing; refusing Supervisor backup import") from error


class MigrationError(RuntimeError):
    """The selected Supervisor backup cannot be safely imported."""


def log(message: str) -> None:
    """Write migration progress immediately to the Home Assistant app log."""
    print(f"[migration] {message}", file=sys.stderr, flush=True)


MAX_BACKUP_METADATA = 1024 * 1024
MAX_OPTIONS_SIZE = 1024 * 1024
MAX_FILE_SIZE = 8 * 1024 * 1024 * 1024
MAX_IMPORT_SIZE = 32 * 1024 * 1024 * 1024
LEGACY_KEY_NAMES = {"encryption_key", ".encryption_key"}
DATABASES = {"pocket-id.db", "francis.db"}
VERSION_RE = re.compile(r"^v?(\d+)\.(\d+)\.(\d+)(?:[-+]([0-9A-Za-z.-]+))?$")
CURRENT_OPTION_DEFAULTS = {
    "app_url": "http://localhost:1411",
    "trust_proxy": False,
    "log.level": "info",
    "maxmind.license_key": "",
}
LEGACY_DEFAULTS = {"APP_URL": "http://localhost", "TRUST_PROXY": False, "log_level": "info"}


def safe_parts(name: str) -> tuple[str, ...]:
    normalized = name.replace("\\", "/")
    path = PurePosixPath(normalized)
    if path.is_absolute() or any(part in ("..", "") for part in path.parts):
        raise MigrationError(f"Unsafe path in Supervisor backup: {name!r}")
    return tuple(part for part in path.parts if part not in (".", "/"))


def metadata_member(archive: tarfile.TarFile):
    log("Reading Supervisor backup metadata.")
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
        log(f"Inspecting backup archive ({path.stat().st_size} bytes).")
        with tarfile.open(path, "r:*") as archive:
            metadata = metadata_member(archive)
            matches = [entry for entry in components(metadata) if is_legacy_pocket_id(entry)]
            log(f"Backup metadata contains {len(matches)} Pocket ID add-on entries.")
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
            raise MigrationError("The Migration backup file must be a filename from the read-only /backup folder")
        path = backup_dir / name
        if not path.is_file():
            raise MigrationError(f"Selected backup was not found in /backup: {name}")
        log(f"Checking the selected backup file {name}.")
        matches = inspect_backup(path)
        if len(matches) != 1:
            raise MigrationError("Selected Supervisor backup must contain exactly one Pocket ID add-on")
        log(f"Selected Pocket ID backup found: {name}.")
        return path, matches[0][0], matches[0][1]

    log("No backup filename was selected; searching /backup for one Pocket ID backup.")
    found = []
    for path in list_backups(backup_dir):
        try:
            matches = inspect_backup(path)
        except MigrationError:
            continue  # Ignore unrelated or malformed backups during automatic discovery.
        found.extend((path, entry, member) for entry, member in matches)
    if len(found) > 1:
        names = ", ".join(f"{backup.name} ({entry.get('slug', 'Pocket ID')})" for backup, entry, _ in found)
        raise MigrationError("More than one Pocket ID backup was found; choose a filename in the Migration group: " + names)
    if not found:
        log("No Pocket ID backup was found in /backup.")
        return None
    log(f"Found one Pocket ID backup: {found[0][0].name}.")
    return found[0]


def relative_data_path(name: str) -> tuple[str, ...]:
    parts = safe_parts(name)
    if parts and parts[0] == "data":
        parts = parts[1:]
    return parts


def copy_member(source, destination: Path, size: int, total: int, label: str) -> int:
    if size < 0 or size > MAX_FILE_SIZE or total + size > MAX_IMPORT_SIZE:
        raise MigrationError("Pocket ID backup exceeds the safe import size limit")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("xb") as output:
        copied = 0
        last_report = time.monotonic()
        next_report = 64 * 1024 * 1024
        while chunk := source.read(1024 * 1024):
            output.write(chunk)
            copied += len(chunk)
            now = time.monotonic()
            if copied >= next_report or now - last_report >= 15:
                log(f"Import progress: {total + copied} bytes copied; current item is {label}.")
                next_report = copied + 64 * 1024 * 1024
                last_report = now
        output.flush()
        os.fsync(output.fileno())
    if destination.stat().st_size != size:
        raise MigrationError(f"Backup file size changed while reading: {destination.name}")
    return total + size


def _read_json_member(archive, member, label: str):
    if member.size > MAX_OPTIONS_SIZE:
        raise MigrationError(f"Legacy {label} is unexpectedly large")
    stream = archive.extractfile(member)
    if stream is None:
        raise MigrationError(f"Legacy {label} could not be read")
    try:
        content = stream.read(MAX_OPTIONS_SIZE + 1)
        if len(content) != member.size:
            raise MigrationError(f"Legacy {label} size does not match its TAR metadata")
        value = json.loads(content.decode("utf-8"))
    except MigrationError:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise MigrationError(f"Legacy {label} is not valid JSON") from error
    if not isinstance(value, dict):
        raise MigrationError(f"Legacy {label} must contain a JSON object")
    return value


def _user_options_from_metadata(metadata: dict) -> dict:
    """Return user-saved app options from Supervisor's add-on/app metadata."""
    user = metadata.get("user", {})
    if not isinstance(user, dict):
        return {}
    options = user.get("options", {})
    return options if isinstance(options, dict) else {}


def collect_legacy_options(inner_tar) -> dict:
    """Read v2 config from both current Supervisor metadata and the options file."""
    saved_options = {}
    effective_options = {}
    metadata_seen = False
    options_seen = False
    for member in inner_tar:
        name = "/".join(safe_parts(member.name))
        if not member.isfile():
            if name in {"addon.json", "app.json", "data/options.json"}:
                raise MigrationError("Legacy configuration contains a link or special file")
            continue
        if name in {"addon.json", "app.json"}:
            if metadata_seen:
                raise MigrationError("Legacy backup contains duplicate app metadata")
            metadata_seen = True
            saved_options = _user_options_from_metadata(_read_json_member(inner_tar, member, "app metadata"))
        elif name == "data/options.json":
            if options_seen:
                raise MigrationError("Legacy backup contains duplicate options.json files")
            options_seen = True
            effective_options = _read_json_member(inner_tar, member, "options.json")

    # Supervisor writes secret references to addon.json's user state. Prefer those
    # over options.json, which can contain resolved secret values.
    merged = dict(effective_options)
    merged.update(saved_options)
    return merged


def map_legacy_options(options: dict) -> dict:
    """Map the supported einschmidt v2 settings to current Pocket ID options."""
    result = {}

    app_url = options.get("APP_URL")
    if app_url not in (None, "", LEGACY_DEFAULTS["APP_URL"]):
        if not isinstance(app_url, str):
            raise MigrationError("Legacy APP_URL is not a string")
        parsed = urlsplit(app_url)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.username or parsed.password:
            raise MigrationError("Legacy APP_URL is not a safe HTTP or HTTPS URL")
        result["app_url"] = app_url

    log_level = options.get("log_level", LEGACY_DEFAULTS["log_level"])
    if log_level != LEGACY_DEFAULTS["log_level"]:
        if log_level not in {"debug", "info", "warn", "error"}:
            raise MigrationError("Legacy log_level is not supported")
        result["log.level"] = log_level

    trust_proxy = options.get("TRUST_PROXY", LEGACY_DEFAULTS["TRUST_PROXY"])
    proxy_list = options.get("TRUST_PROXY_LIST", "")
    if not isinstance(trust_proxy, bool):
        raise MigrationError("Legacy TRUST_PROXY must be a boolean")
    if not isinstance(proxy_list, str):
        raise MigrationError("Legacy TRUST_PROXY_LIST must be a string")
    if trust_proxy:
        proxy_list = proxy_list.strip()
        if proxy_list:
            proxies = [item.strip() for item in proxy_list.split(",")]
            if any(not item for item in proxies):
                raise MigrationError("Legacy TRUST_PROXY_LIST contains an empty entry")
            try:
                for proxy in proxies:
                    ipaddress.ip_network(proxy, strict=False)
            except ValueError as error:
                raise MigrationError("Legacy TRUST_PROXY_LIST contains an invalid IP address or CIDR range") from error
            result["trust_proxy"] = True
            result["custom_env_vars"] = [{"name": "TRUST_PROXY", "value": ",".join(proxies)}]
        else:
            # In v2, true with an empty list meant trust all proxies.
            result["trust_proxy"] = True

    maxmind_key = options.get("MAXMIND_LICENSE_KEY")
    if maxmind_key not in (None, ""):
        if not isinstance(maxmind_key, str):
            raise MigrationError("Legacy MAXMIND_LICENSE_KEY is not a string")
        result["maxmind.license_key"] = maxmind_key
    return result


def get_option_path(options: dict, path: str):
    value = options
    for part in path.split("."):
        if not isinstance(value, dict):
            return None
        value = value.get(part)
    return value


def set_option_path(options: dict, path: str, value):
    target = options
    parts = path.split(".")
    for part in parts[:-1]:
        target = target.setdefault(part, {})
        if not isinstance(target, dict):
            raise MigrationError(f"Current Pocket ID options cannot accept {path}")
    target[parts[-1]] = value


def _response_data(response: dict, operation: str):
    if not isinstance(response, dict):
        raise MigrationError(f"Supervisor returned an invalid response while {operation}")
    if response.get("result") not in (None, "ok"):
        raise MigrationError(f"Supervisor rejected migrated configuration while {operation}")
    data = response.get("data", response)
    return data


def supervisor_api_request(method: str, endpoint: str, payload: dict | None = None):
    token = os.environ.get("SUPERVISOR_TOKEN", "")
    if not token:
        raise MigrationError("Supervisor API token is unavailable; legacy options were not changed")
    base_url = os.environ.get("SUPERVISOR_API", "http://supervisor").rstrip("/")
    body = json.dumps(payload).encode("utf-8") if payload is not None else None
    request = Request(
        f"{base_url}{endpoint}", data=body, method=method,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    try:
        log(f"Calling Supervisor API {method} {endpoint}.")
        with urlopen(request, timeout=15) as response:
            result = json.loads(response.read().decode("utf-8"))
            log(f"Supervisor API {method} {endpoint} completed (HTTP {response.status}).")
            return result
    except HTTPError as error:
        # Do not log the response body: Supervisor validation messages can echo secrets.
        raise MigrationError(
            f"Supervisor rejected migrated configuration (HTTP {error.code}); no Pocket ID process was started"
        ) from error
    except (URLError, TimeoutError, OSError, json.JSONDecodeError) as error:
        raise MigrationError("Could not securely update/read Pocket ID options through Supervisor API") from error


def _write_runtime_options(path: Path, options: dict):
    if not isinstance(options, dict):
        raise MigrationError("Supervisor returned invalid Pocket ID options")
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    if path.parent.is_symlink() or path.is_symlink():
        raise MigrationError("Runtime options path must not be a symlink")
    path.parent.chmod(0o700)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, prefix=".options-", delete=False) as handle:
            temporary = Path(handle.name)
            os.chmod(temporary, 0o600)
            json.dump(options, handle, ensure_ascii=False)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        path.chmod(0o600)
    finally:
        if temporary and temporary.exists():
            temporary.unlink()


def apply_legacy_options(legacy_options: dict, target: Path, backup_name: str,
                         runtime_options: Path | None, api_request=None):
    """Merge legacy settings without replacing non-default settings on the new app."""
    api = api_request or supervisor_api_request
    log("Reading current app settings before merging legacy v2 configuration.")
    info = _response_data(api("GET", "/addons/self/info"), "reading current settings")
    current = info.get("options") if isinstance(info, dict) else None
    if not isinstance(current, dict):
        raise MigrationError("Supervisor did not return the current Pocket ID options")
    merged = dict(current)
    candidate = map_legacy_options(legacy_options)
    applied, kept = [], []
    for key, value in candidate.items():
        if key == "custom_env_vars":
            current_custom = merged.get(key, [])
            if not isinstance(current_custom, list):
                raise MigrationError("Current custom environment variables are invalid")
            existing_names = {
                str(item.get("name", ""))
                for item in current_custom
                if isinstance(item, dict)
            }
            additions = [item for item in value if item.get("name") not in existing_names]
            if additions:
                merged[key] = current_custom + additions
                applied.append(key)
            else:
                kept.append(key)
        else:
            default = CURRENT_OPTION_DEFAULTS[key]
            current_value = get_option_path(merged, key)
            if current_value in (None, "") or current_value == default:
                set_option_path(merged, key, value)
                applied.append(key)
            else:
                kept.append(key)

    if applied:
        log(f"Saving {len(applied)} migrated legacy setting group(s) in Supervisor.")
        api("POST", "/addons/self/options", {"options": merged})
    else:
        log("No legacy settings need to overwrite the current app options.")

    # This endpoint resolves !secret references without changing how they are stored.
    log("Resolving effective app options for this startup.")
    resolved = _response_data(api("GET", "/addons/self/options/config"), "resolving migrated settings")
    if runtime_options is not None:
        _write_runtime_options(runtime_options, resolved)

    marker = {
        "source_backup": backup_name,
        "applied_options": sorted(applied),
        "kept_existing_options": sorted(kept),
        "imported_at": datetime.now(timezone.utc).isoformat(),
    }
    marker_path = target / ".migration-options-applied.json"
    temporary = None
    try:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=target,
                                         prefix=".migration-options-", delete=False) as handle:
            temporary = Path(handle.name)
            os.chmod(temporary, 0o600)
            json.dump(marker, handle, indent=2)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, marker_path)
        marker_path.chmod(0o600)
    finally:
        if temporary and temporary.exists():
            temporary.unlink()
    return applied, kept


def read_backup_options(backup_dir: Path, selected: str, password: str):
    source = find_source(backup_dir, selected)
    if source is None:
        raise MigrationError("The source Supervisor backup for the imported data was not found")
    backup, entry, inner_member = source
    with tarfile.open(backup, "r:*") as outer:
        stream = outer.extractfile(inner_member)
        if stream is None:
            raise MigrationError("Pocket ID add-on archive could not be read")
        try:
            with SecureTarFile(fileobj=stream, gzip=inner_member.name.endswith(".gz"), password=password or None) as inner:
                return collect_legacy_options(inner)
        except InvalidPasswordError as error:
            raise MigrationError("Supervisor backup password is wrong or missing") from error
        except SecureTarError as error:
            raise MigrationError(f"Could not decrypt the Pocket ID backup; check its password: {error}") from error
        except (tarfile.TarError, OSError, ValueError) as error:
            raise MigrationError(f"Pocket ID add-on archive is invalid: {error}") from error


def collect_payload(inner_tar, raw_dir: Path):
    seen = set()
    total = 0
    key_found = False
    database_found = False
    saved_options = {}
    effective_options = {}
    metadata_seen = False
    options_seen = False
    log("Scanning the Pocket ID archive for databases, uploads, encryption key, and saved settings.")
    relevant_files = 0
    last_scan_report = time.monotonic()
    for member_index, member in enumerate(inner_tar, start=1):
        now = time.monotonic()
        if member_index % 5000 == 0 or now - last_scan_report >= 15:
            log(f"Archive scan progress: {member_index} entries checked, {total} bytes staged.")
            last_scan_report = now
        normalized_name = "/".join(safe_parts(member.name))
        if normalized_name in {"addon.json", "app.json", "data/options.json"}:
            if not member.isfile():
                raise MigrationError("Legacy configuration contains a link or special file")
            if normalized_name in {"addon.json", "app.json"}:
                if metadata_seen:
                    raise MigrationError("Legacy backup contains duplicate app metadata")
                metadata_seen = True
                saved_options = _user_options_from_metadata(
                    _read_json_member(inner_tar, member, "app metadata")
                )
            else:
                if options_seen:
                    raise MigrationError("Legacy backup contains duplicate options.json files")
                options_seen = True
                effective_options = _read_json_member(inner_tar, member, "options.json")
            continue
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
        if name in DATABASES:
            label = name
        elif name in LEGACY_KEY_NAMES:
            label = "Pocket ID encryption key"
        else:
            label = "upload data"
        if label != "upload data":
            log(f"Importing {label} ({member.size} bytes).")
        total = copy_member(stream, raw_dir / output_name, member.size, total, label)
        relevant_files += 1
        key_found |= name in LEGACY_KEY_NAMES
        database_found |= name == "pocket-id.db"
    if not database_found:
        raise MigrationError("Pocket ID backup has no pocket-id.db; no data was imported")
    log(f"Archive scan complete: {relevant_files} relevant files and {total} bytes staged.")
    # Supervisor writes secret references to addon.json's user state. Prefer those
    # over options.json, which can contain resolved secret values.
    legacy_options = dict(effective_options)
    legacy_options.update(saved_options)
    return total, key_found, legacy_options


def find_raw_file(raw_dir: Path, filename: str):
    matches = list(raw_dir.rglob(filename))
    if len(matches) > 1:
        raise MigrationError(f"More than one {filename} was found in the add-on backup")
    return matches[0] if matches else None


def sqlite_backup(source: Path, destination: Path):
    destination.parent.mkdir(parents=True, exist_ok=True)
    try:
        with closing(sqlite3.connect(f"file:{source.as_posix()}?mode=ro", uri=True)) as source_db:
            log(f"Checking SQLite integrity for {source.name}.")
            last_check_report = time.monotonic()

            def report_integrity_check():
                nonlocal last_check_report
                now = time.monotonic()
                if now - last_check_report >= 15:
                    log(f"SQLite integrity check is still running for {source.name}.")
                    last_check_report = now
                return 0

            source_db.set_progress_handler(report_integrity_check, 1_000_000)
            check = source_db.execute("PRAGMA quick_check").fetchone()
            source_db.set_progress_handler(None, 0)
            if not check or check[0] != "ok":
                raise MigrationError(f"SQLite integrity check failed for {source.name}")
            with closing(sqlite3.connect(destination)) as target_db:
                log(f"Creating a verified SQLite copy of {source.name}.")
                last_backup_report = time.monotonic()

                def report_backup(_status, remaining, total):
                    nonlocal last_backup_report
                    now = time.monotonic()
                    if now - last_backup_report >= 15:
                        copied_pages = total - remaining
                        log(f"SQLite copy progress for {source.name}: {copied_pages}/{total} pages.")
                        last_backup_report = now

                source_db.backup(target_db, pages=256, progress=report_backup)
                log(f"Verifying the imported SQLite database {source.name}.")
                last_check_report = time.monotonic()

                def report_target_integrity_check():
                    nonlocal last_check_report
                    now = time.monotonic()
                    if now - last_check_report >= 15:
                        log(f"Imported SQLite integrity check is still running for {source.name}.")
                        last_check_report = now
                    return 0

                target_db.set_progress_handler(report_target_integrity_check, 1_000_000)
                target_check = target_db.execute("PRAGMA integrity_check").fetchone()
                target_db.set_progress_handler(None, 0)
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
            "Legacy backup has no encryption key. Add the original Pocket ID key as ENCRYPTION_KEY or ENCRYPTION_KEY_FILE in custom environment variables before importing."
        )


def version_parts(value: str):
    match = VERSION_RE.fullmatch(value.strip())
    if not match:
        raise MigrationError(f"Cannot safely compare Pocket ID versions: {value!r}")
    major, minor, patch, prerelease = match.groups()
    return (int(major), int(minor), int(patch)), prerelease


def ensure_compatible_versions(source_version: str, upstream_version: str,
                               supports_v2_upgrade: bool = False) -> None:
    """Fail before extraction if a legacy database would be opened by an older server."""
    if not source_version.strip():
        raise MigrationError(
            "Source Pocket ID server version is empty. Set Migration → Source Pocket ID server version "
            "to the exact v2 server version from the old add-on logs. No backup data was imported."
        )
    if not upstream_version.strip():
        raise MigrationError("The bundled Pocket ID server version is unavailable; no backup data was imported.")
    source_numbers, source_suffix = version_parts(source_version)
    target_numbers, target_suffix = version_parts(upstream_version)
    if source_numbers[0] == 2 and target_numbers[0] == 2 and supports_v2_upgrade:
        log(
            "The bundled Pocket ID source includes its verified v2-to-v3 database upgrader; "
            f"Pocket ID {source_version} will be upgraded by that tool on first startup."
        )
        return
    is_older = target_numbers < source_numbers or (
        target_numbers == source_numbers and source_suffix is None and target_suffix is not None
    ) or (target_numbers == source_numbers and source_suffix and target_suffix and source_suffix != target_suffix)
    if is_older:
        raise MigrationError(
            f"Selected backup uses Pocket ID {source_version}, newer than this upstream build "
            f"(bundled server {upstream_version}). "
            "No backup data was imported; wait for a compatible upstream build."
        )


def ensure_compatible_upgrade(data_dir: Path, upstream_version: str, source_server_version: str = "",
                              supports_v2_upgrade: bool = False):
    """Block a legacy import from starting on an older/unverifiable Pocket ID server build."""
    source_metadata = data_dir / ".migration-source.json"
    if not source_metadata.is_file():
        return
    metadata = json.loads(source_metadata.read_text(encoding="utf-8"))
    # Supervisor's add-on version is not the embedded Pocket ID server version
    # (einschmidt's add-on, for example, reports "dev" while pinning Pocket ID).
    source_version = source_server_version.strip() or str(metadata.get("source_server_version", "")).strip()
    if not source_version:
        raise MigrationError(
            "The backup does not identify its Pocket ID server version. Set Source Pocket ID server version "
            "to the exact version shown in the old add-on logs before starting this database."
        )
    log(f"Checking database compatibility: source Pocket ID {source_version}, bundled server {upstream_version}.")
    ensure_compatible_versions(source_version, upstream_version, supports_v2_upgrade)


def import_backup(backup_dir: Path, target: Path, selected: str, password: str,
                  key_is_configured: bool, return_options: bool = False,
                  source_server_version: str = "", source=None):
    if target.exists():
        if target.is_symlink() or not target.is_dir() or any(target.iterdir()):
            raise MigrationError("App data already exists; refusing to overwrite it with a legacy backup")
        target.rmdir()
    source = source or find_source(backup_dir, selected)
    if source is None:
        return None
    backup, entry, inner_member = source
    log(f"Beginning verified import from {backup.name}; the backup will remain untouched.")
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
                log("Opening the Pocket ID add-on archive; encrypted backups may take longer to validate.")
                with SecureTarFile(fileobj=stream, gzip=compressed, password=password or None) as inner:
                    total, has_key, legacy_options = collect_payload(inner, raw_dir)
            except InvalidPasswordError as error:
                raise MigrationError("Supervisor backup password is wrong or missing") from error
            except SecureTarError as error:
                raise MigrationError(f"Could not decrypt the Pocket ID backup; check its password: {error}") from error
            except (tarfile.TarError, OSError, ValueError) as error:
                raise MigrationError(f"Pocket ID add-on archive is invalid: {error}") from error
        log("Validating and copying the staged SQLite databases and uploads.")
        build_data(raw_dir, data_dir, has_key, key_is_configured)
        (data_dir / ".migration-source.json").write_text(json.dumps({
            "backup": backup.name,
            "source_addon_slug": str(entry.get("slug", "")),
            "source_addon_version": str(entry.get("version", "")),
            "source_server_version": source_server_version.strip(),
            "source_addon_name": str(entry.get("name", "Pocket ID")),
            "imported_at": datetime.now(timezone.utc).isoformat(),
            "verified_bytes": total,
        }, indent=2) + "\n", encoding="utf-8")
        if target.exists():
            raise MigrationError("App data appeared during migration; refusing to overwrite it")
        log("Verified import is ready; moving the complete data set into the app data directory.")
        os.replace(data_dir, target)
        log(f"Backup data import completed successfully ({total} bytes verified).")
        return (backup.name, legacy_options) if return_options else backup.name
    finally:
        shutil.rmtree(stage_root, ignore_errors=True)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--backup-dir", default="/backup")
    parser.add_argument("--target", required=True)
    parser.add_argument("--selected", default="")
    parser.add_argument("--options", default="/data/options.json")
    parser.add_argument("--runtime-options", default="")
    parser.add_argument("--migrate-options-only", action="store_true")
    parser.add_argument("--source-server-version", default="")
    parser.add_argument("--check-compatibility", action="store_true")
    parser.add_argument("--upstream-version", default="")
    parser.add_argument("--supports-v2-upgrade", action="store_true",
                        help="the pinned server source contains the v2-to-v3 database upgrader")
    args = parser.parse_args()
    if args.check_compatibility:
        ensure_compatible_upgrade(
            Path(args.target), args.upstream_version, args.source_server_version,
            args.supports_v2_upgrade,
        )
        return 0
    options_path = Path(args.options)
    options = json.loads(options_path.read_text(encoding="utf-8")) if options_path.is_file() else {}
    if not isinstance(options, dict):
        raise MigrationError("Home Assistant options are invalid")
    target = Path(args.target)
    runtime_options = Path(args.runtime_options) if args.runtime_options else None
    password = os.environ.get("MIGRATION_BACKUP_PASSWORD", "")

    if args.migrate_options_only:
        source_metadata = target / ".migration-source.json"
        if not source_metadata.is_file():
            raise MigrationError("No imported v2 source metadata exists for options recovery")
        source = json.loads(source_metadata.read_text(encoding="utf-8"))
        backup_name = args.selected or str(source.get("backup", ""))
        if not backup_name:
            raise MigrationError("Imported source backup name is missing")
        log(f"Recovering migrated app settings from {backup_name}.")
        legacy_options = read_backup_options(Path(args.backup_dir), backup_name, password)
        applied, kept = apply_legacy_options(legacy_options, target, backup_name, runtime_options)
        print(f"Recovered legacy settings from {backup_name}; applied {len(applied)} and kept {len(kept)} existing app settings.", flush=True)
        return 0

    source = find_source(Path(args.backup_dir), args.selected)
    if source is None:
        print("No legacy Pocket ID backup found; continuing with a new installation.", flush=True)
        return 0

    source_server_version = args.source_server_version or str(
        get_option_path(options, "migration.source_version") or ""
    )
    upstream_version = args.upstream_version
    if not upstream_version:
        try:
            upstream_version = Path("/app/upstream-version").read_text(encoding="utf-8").strip()
        except OSError:
            upstream_version = ""
    log("Checking source and bundled Pocket ID versions before importing any backup data.")
    ensure_compatible_versions(source_server_version, upstream_version, args.supports_v2_upgrade)

    result = import_backup(
        Path(args.backup_dir), target, args.selected, password,
        any(
            isinstance(item, dict) and item.get("name") in {"ENCRYPTION_KEY", "ENCRYPTION_KEY_FILE"}
            and item.get("value") not in (None, "")
            for item in options.get("custom_env_vars", [])
        ),
        return_options=True,
        source_server_version=source_server_version,
        source=source,
    )
    if result:
        backup_name, legacy_options = result
        applied, kept = apply_legacy_options(
            legacy_options, target, backup_name, runtime_options
        )
        print(
            f"Verified Pocket ID data and migrated {len(applied)} legacy settings from "
            f"Supervisor backup {backup_name}; kept {len(kept)} existing app settings.",
            flush=True,
        )
    else:
        print("No legacy Pocket ID backup found; continuing with a new installation.", flush=True)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (MigrationError, OSError, json.JSONDecodeError) as error:
        print(f"[migration] Migration aborted before app startup: {error}", file=sys.stderr, flush=True)
        raise SystemExit(1)
