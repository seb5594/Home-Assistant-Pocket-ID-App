#!/usr/bin/env python3
"""Migrate saved settings from the previous full Home Assistant options form."""

import argparse
import copy
import importlib.util
import json
import os
import sys
import tempfile
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


DEFAULT_OPTIONS = {
    "log": {
        "level": "info",
        "json_format": False,
        "database_query_parameters": False,
        "accept_sqlite_warning": False,
    },
    "app_url": "http://localhost:1411",
    "trust_proxy": False,
    "maxmind": {
        "license_key": "",
        "license_key_file": "",
        "database_path": "",
        "download_url": "",
        "cloudflare_headers": False,
    },
    "icon_library_url": "",
    "migration": {
        "backup_file": "",
        "backup_password": "",
        "source_version": "",
        "restore_snapshot": "",
    },
    "custom_env_vars": [],
}

OLD_DEFAULTS = {
    "app_url": "http://localhost:1411",
    "app_env": "production",
    "encryption_key": "",
    "encryption_key_file": "",
    "puid": 1000,
    "pgid": 1000,
    "analytics_disabled": False,
    "version_check_disabled": False,
    "ui_config_disabled": False,
    "db_connection_string": "",
    "db_connection_string_file": "",
    "file_backend": "filesystem",
    "upload_path": "/config/pocket-id/uploads",
    "cache_path": "/run/pocket-id/cache",
    "s3_bucket": "",
    "s3_region": "",
    "s3_endpoint": "",
    "s3_access_key_id": "",
    "s3_secret_access_key": "",
    "s3_secret_access_key_file": "",
    "s3_force_path_style": False,
    "s3_disable_default_integrity_checks": False,
    "host": "0.0.0.0",
    "port": 1411,
    "internal_app_url": "",
    "trust_proxy": "",
    "trusted_platform": "",
    "proxy_protocol": "",
    "unix_socket": "",
    "unix_socket_mode": "0660",
    "systemd_socket": False,
    "local_ipv6_ranges": "",
    "allow_downgrade": False,
    "allow_insecure_callback_urls": False,
    "disable_rate_limiting": False,
    "static_api_key": "",
    "static_api_key_file": "",
    "allowed_frame_ancestors": "",
    "tls_cert": "",
    "tls_cert_file": "",
    "tls_key": "",
    "tls_key_file": "",
    "outbound_allowed_hosts_scim": "private,loopback",
    "outbound_allowed_hosts_backchannel_logout": "private,loopback",
    "outbound_allowed_hosts_federated_jwks": "private,loopback",
    "outbound_allowed_hosts_client_logo": "",
    "outbound_allowed_hosts_client_metadata": "",
    "outbound_allowed_hosts_ldap_picture": "",
    "maxmind_license_key": "",
    "maxmind_license_key_file": "",
    "geolite_db_path": "",
    "geolite_db_url": "",
    "cloudflare_location_headers": False,
    "icon_library_url": "",
    "fido_mds_url": "",
    "fido_cmds_url": "",
    "cluster_port": 1414,
    "cluster_address": "0.0.0.0",
    "francis_runtime_address": "embedded",
    "francis_host_psk": "",
    "francis_host_psk_file": "",
    "francis_host_jwt_file": "",
    "francis_ca": "",
    "francis_ca_file": "",
    "ha_enabled": False,
    "audit_log_retention_days": 90,
    "log_level": "info",
    "log_json": False,
    "log_query_args": False,
    "accept_sqlite_storage_warning": False,
    "auto_migrate_from_v2": True,
    "migration_backup": "",
    "migration_backup_password": "",
    "migration_source_version": "",
    "restore_snapshot": "",
    "custom_env_vars": [],
}

LEGACY_GROUP_PATHS = {
    "log_level": "log.level",
    "log_json": "log.json_format",
    "log_query_args": "log.database_query_parameters",
    "accept_sqlite_storage_warning": "log.accept_sqlite_warning",
    "maxmind_license_key": "maxmind.license_key",
    "maxmind_license_key_file": "maxmind.license_key_file",
    "geolite_db_path": "maxmind.database_path",
    "geolite_db_url": "maxmind.download_url",
    "cloudflare_location_headers": "maxmind.cloudflare_headers",
    "migration_backup": "migration.backup_file",
    "migration_backup_password": "migration.backup_password",
    "migration_source_version": "migration.source_version",
    "restore_snapshot": "migration.restore_snapshot",
}
CURRENT_TOP_LEVEL = set(DEFAULT_OPTIONS)
LEGACY_KEYS = set(OLD_DEFAULTS) - CURRENT_TOP_LEVEL
LEGACY_KEYS.update(LEGACY_GROUP_PATHS)
ENV_RENDERER_PATH = Path(__file__).with_name("render_env.py")
spec = importlib.util.spec_from_file_location("pocket_id_render_env", ENV_RENDERER_PATH)
if spec is None or spec.loader is None:
    raise SystemExit("Could not load the Pocket ID environment renderer")
render_env = importlib.util.module_from_spec(spec)
spec.loader.exec_module(render_env)


class OptionsMigrationError(RuntimeError):
    """Saved options could not be migrated safely."""


def get_path(options: dict, path: str):
    value = options
    for part in path.split("."):
        if not isinstance(value, dict):
            return None
        value = value.get(part)
    return value


def set_path(options: dict, path: str, value):
    target = options
    parts = path.split(".")
    for part in parts[:-1]:
        target = target.setdefault(part, {})
        if not isinstance(target, dict):
            raise OptionsMigrationError(f"Cannot migrate the saved option {path}")
    target[parts[-1]] = value


def parse_legacy_trust_proxy(value):
    if value is None:
        return False, None
    if isinstance(value, bool):
        return value, None
    if not isinstance(value, str):
        raise OptionsMigrationError("Saved TRUST_PROXY setting is not a boolean or string")
    value = value.strip()
    if not value or value.casefold() == "false":
        return False, None
    if value.casefold() == "true":
        return True, None
    return True, value


def normalize_options(saved_options: dict, effective_options: dict | None = None):
    """Return normalized options and whether the previous form was detected."""
    if not isinstance(saved_options, dict):
        raise OptionsMigrationError("Supervisor returned invalid saved options")
    source = copy.deepcopy(effective_options or {})
    if not isinstance(source, dict):
        raise OptionsMigrationError("Current options file is invalid")
    source.update(copy.deepcopy(saved_options))
    legacy_present = any(key in source for key in LEGACY_KEYS)
    if not legacy_present and all(key in CURRENT_TOP_LEVEL for key in source):
        return source, False, False

    result = copy.deepcopy(DEFAULT_OPTIONS)
    result["custom_env_vars"] = copy.deepcopy(source.get("custom_env_vars", []))
    if not isinstance(result["custom_env_vars"], list):
        raise OptionsMigrationError("Saved custom environment variables are invalid")

    # Keep any settings already saved in the new nested form.
    for group in ("log", "maxmind", "migration"):
        existing = source.get(group)
        if isinstance(existing, dict):
            result[group].update(copy.deepcopy(existing))
    for key in ("app_url", "icon_library_url"):
        if key in source:
            result[key] = copy.deepcopy(source[key])

    custom_names = {
        str(item.get("name", ""))
        for item in result["custom_env_vars"]
        if isinstance(item, dict)
    }

    for old_key, path in LEGACY_GROUP_PATHS.items():
        if old_key not in source:
            continue
        value = source[old_key]
        if value == OLD_DEFAULTS.get(old_key):
            continue
        current_value = get_path(result, path)
        if current_value == get_path(DEFAULT_OPTIONS, path):
            set_path(result, path, copy.deepcopy(value))

    old_proxy = source.get("trust_proxy", OLD_DEFAULTS["trust_proxy"])
    proxy_enabled, proxy_ranges = parse_legacy_trust_proxy(old_proxy)
    if old_proxy != OLD_DEFAULTS["trust_proxy"] and result["trust_proxy"] is False:
        result["trust_proxy"] = proxy_enabled
    old_proxy_list = source.get("TRUST_PROXY_LIST", "")
    if proxy_enabled and isinstance(old_proxy_list, str) and old_proxy_list.strip():
        proxy_ranges = old_proxy_list.strip()
    if proxy_enabled and proxy_ranges and "TRUST_PROXY" not in custom_names:
        result["custom_env_vars"].append({"name": "TRUST_PROXY", "value": proxy_ranges})
        custom_names.add("TRUST_PROXY")

    old_migration_disabled = source.get("auto_migrate_from_v2", True) is False

    for old_key, env_name in render_env.LEGACY_OPTION_TO_ENV.items():
        if old_key not in source or old_key in {"allow_downgrade"}:
            continue
        value = source[old_key]
        default = OLD_DEFAULTS.get(old_key, "")
        if value in (None, "") or value == default:
            continue
        if env_name in custom_names:
            continue
        result["custom_env_vars"].append({"name": env_name, "value": copy.deepcopy(value)})
        custom_names.add(env_name)

    # The old TRUST_PROXY_LIST was an einschmidt-specific companion to its boolean.
    # Only migrate it when the old switch was enabled; Pocket ID v3 accepts CIDRs in TRUST_PROXY.
    result.pop("TRUST_PROXY_LIST", None)
    return result, legacy_present or any(key not in CURRENT_TOP_LEVEL for key in source), old_migration_disabled


def supervisor_request(method: str, endpoint: str, payload: dict | None = None):
    token = os.environ.get("SUPERVISOR_TOKEN", "")
    if not token:
        raise OptionsMigrationError("Supervisor API token is unavailable; saved options were not changed")
    base_url = os.environ.get("SUPERVISOR_API", "http://supervisor").rstrip("/")
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    request = Request(
        f"{base_url}{endpoint}", data=data, method=method,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    try:
        with urlopen(request, timeout=15) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        raise OptionsMigrationError(
            f"Supervisor rejected the saved options migration (HTTP {error.code}); app startup stopped"
        ) from error
    except (URLError, TimeoutError, OSError, json.JSONDecodeError) as error:
        raise OptionsMigrationError("Could not safely update Pocket ID options through Supervisor API") from error


def response_data(response: dict, operation: str):
    if not isinstance(response, dict) or response.get("result") not in (None, "ok"):
        raise OptionsMigrationError(f"Supervisor returned an error while {operation}")
    return response.get("data", response)


def write_private_json(path: Path, value: dict):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    if path.parent.is_symlink() or path.is_symlink():
        raise OptionsMigrationError("Runtime options path must not be a symlink")
    path.parent.chmod(0o700)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, prefix=".options-", delete=False) as handle:
            temporary = Path(handle.name)
            os.chmod(temporary, 0o600)
            json.dump(value, handle, ensure_ascii=False)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        path.chmod(0o600)
    finally:
        if temporary and temporary.exists():
            temporary.unlink()


def write_migration_disabled_marker(config_dir: Path):
    config_dir.mkdir(parents=True, exist_ok=True)
    if config_dir.is_symlink():
        raise OptionsMigrationError("App configuration directory must not be a symlink")
    marker = config_dir / ".pocket-id-v2-import-disabled"
    if marker.is_symlink():
        raise OptionsMigrationError("The legacy migration marker must not be a symlink")
    temporary = None
    try:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=config_dir,
                                         prefix=".migration-disabled-", delete=False) as handle:
            temporary = Path(handle.name)
            os.chmod(temporary, 0o600)
            handle.write("The previous Pocket ID configuration disabled automatic v2 import.\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, marker)
        marker.chmod(0o600)
    finally:
        if temporary and temporary.exists():
            temporary.unlink()


def migrate_saved_options(options_path: Path, runtime_path: Path, config_dir: Path, api_request=None):
    """Move old saved options to the compact schema and emit resolved runtime values."""
    if runtime_path.exists() or runtime_path.is_symlink():
        if runtime_path.is_symlink():
            raise OptionsMigrationError("Runtime options path must not be a symlink")
        runtime_path.unlink()
    effective = json.loads(options_path.read_text(encoding="utf-8")) if options_path.is_file() else {}
    if not isinstance(effective, dict):
        raise OptionsMigrationError("Home Assistant options are invalid")
    has_obsolete_options = (
        any(key in effective for key in LEGACY_KEYS)
        or any(key not in CURRENT_TOP_LEVEL for key in effective)
        or ("trust_proxy" in effective and not isinstance(effective["trust_proxy"], bool))
    )
    if not has_obsolete_options:
        return False
    api = api_request or supervisor_request
    info = response_data(api("GET", "/addons/self/info"), "reading current settings")
    saved = info.get("options") if isinstance(info, dict) else None
    if not isinstance(saved, dict):
        raise OptionsMigrationError("Supervisor did not return the saved Pocket ID options")
    saved = copy.deepcopy(saved)
    for key in ("app_url", "trust_proxy", "icon_library_url", "custom_env_vars"):
        default = DEFAULT_OPTIONS[key]
        previous_value = effective.get(key)
        if (
            key in saved
            and saved[key] == default
            and previous_value not in (None, "")
            and previous_value != default
        ):
            # The Supervisor may have materialized a new default while old saved
            # values are still present in /data/options.json. Keep the user's value.
            saved[key] = copy.deepcopy(previous_value)
    normalized, changed, migration_disabled = normalize_options(saved, effective)
    if not changed:
        return False
    if migration_disabled:
        write_migration_disabled_marker(config_dir)
    api("POST", "/addons/self/options", {"options": normalized})
    resolved = response_data(api("GET", "/addons/self/options/config"), "resolving migrated settings")
    write_private_json(runtime_path, resolved)
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Migrate old Pocket ID app options")
    parser.add_argument("--options", default="/data/options.json")
    parser.add_argument("--runtime-options", required=True)
    parser.add_argument("--config-dir", default="/config")
    args = parser.parse_args()
    changed = migrate_saved_options(Path(args.options), Path(args.runtime_options), Path(args.config_dir))
    if changed:
        print("Migrated saved Pocket ID options to the compact configuration form.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, OptionsMigrationError, json.JSONDecodeError) as error:
        print(f"Configuration migration error: {error}", file=sys.stderr)
        raise SystemExit(1)
