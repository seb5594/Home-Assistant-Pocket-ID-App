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
            raise MigrationError("The Migration backup file must be a filename from the read-only /backup folder")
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
        raise MigrationError("More than one Pocket ID backup was found; choose a filename in the Migration group: " + names)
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
        with urlopen(request, timeout=15) as response:
            return json.loads(response.read().decode("utf-8"))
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
        api("POST", "/addons/self/options", {"options": merged})

    # This endpoint resolves !secret references without changing how they are stored.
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
    for member in inner_tar:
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
        total = copy_member(stream, raw_dir / output_name, member.size, total)
        key_found |= name in LEGACY_KEY_NAMES
        database_found |= name == "pocket-id.db"
    if not database_found:
        raise MigrationError("Pocket ID backup has no pocket-id.db; no data was imported")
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
            "Legacy backup has no encryption key. Add the original Pocket ID key as ENCRYPTION_KEY or ENCRYPTION_KEY_FILE in custom environment variables before importing."
        )


def version_parts(value: str):
    match = VERSION_RE.fullmatch(value.strip())
    if not match:
        raise MigrationError(f"Cannot safely compare Pocket ID versions: {value!r}")
    major, minor, patch, prerelease = match.groups()
    return (int(major), int(minor), int(patch)), prerelease


def ensure_compatible_upgrade(data_dir: Path, upstream_version: str, source_server_version: str = ""):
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
    source_numbers, source_suffix = version_parts(source_version)
    target_numbers, target_suffix = version_parts(upstream_version)
    is_older = target_numbers < source_numbers or (
        target_numbers == source_numbers and source_suffix is None and target_suffix is not None
    ) or (target_numbers == source_numbers and source_suffix and target_suffix and source_suffix != target_suffix)
    if is_older:
        raise MigrationError(
            f"Imported Pocket ID {source_version} data is newer than this upstream build {upstream_version}. "
            "The app will not start against a potentially newer database schema. Keep the source backup and "
            "wait for a compatible upstream build."
        )


def import_backup(backup_dir: Path, target: Path, selected: str, password: str,
                  key_is_configured: bool, return_options: bool = False,
                  source_server_version: str = ""):
    if target.exists():
        if target.is_symlink() or not target.is_dir() or any(target.iterdir()):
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
                    total, has_key, legacy_options = collect_payload(inner, raw_dir)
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
            "source_server_version": source_server_version.strip(),
            "source_addon_name": str(entry.get("name", "Pocket ID")),
            "imported_at": datetime.now(timezone.utc).isoformat(),
            "verified_bytes": total,
        }, indent=2) + "\n", encoding="utf-8")
        if target.exists():
            raise MigrationError("App data appeared during migration; refusing to overwrite it")
        os.replace(data_dir, target)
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
    args = parser.parse_args()
    if args.check_compatibility:
        ensure_compatible_upgrade(
            Path(args.target), args.upstream_version, args.source_server_version,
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
        legacy_options = read_backup_options(Path(args.backup_dir), backup_name, password)
        applied, kept = apply_legacy_options(legacy_options, target, backup_name, runtime_options)
        print(f"Recovered legacy settings from {backup_name}; applied {len(applied)} and kept {len(kept)} existing app settings.")
        return 0

    result = import_backup(
        Path(args.backup_dir), target, args.selected, password,
        any(
            isinstance(item, dict) and item.get("name") in {"ENCRYPTION_KEY", "ENCRYPTION_KEY_FILE"}
            and item.get("value") not in (None, "")
            for item in options.get("custom_env_vars", [])
        ),
        return_options=True,
        source_server_version=args.source_server_version or str(get_option_path(options, "migration.source_version") or ""),
    )
    if result:
        backup_name, legacy_options = result
        applied, kept = apply_legacy_options(
            legacy_options, target, backup_name, runtime_options
        )
        print(
            f"Verified Pocket ID data and migrated {len(applied)} legacy settings from "
            f"Supervisor backup {backup_name}; kept {len(kept)} existing app settings."
        )
    else:
        print("No legacy Pocket ID backup found; continuing with a new installation.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (MigrationError, OSError, json.JSONDecodeError) as error:
        print(f"Migration aborted before app startup: {error}", file=sys.stderr)
        raise SystemExit(1)
