#!/usr/bin/env python3
"""Render validated Home Assistant options as a shell-safe Pocket ID env file."""

import argparse
import json
import re
import shlex
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit


OPTION_TO_ENV = {
    "app_url": "APP_URL",
    "encryption_key": "ENCRYPTION_KEY",
    "encryption_key_file": "ENCRYPTION_KEY_FILE",
    "puid": "PUID",
    "pgid": "PGID",
    "app_env": "APP_ENV",
    "db_connection_string": "DB_CONNECTION_STRING",
    "db_connection_string_file": "DB_CONNECTION_STRING_FILE",
    "trust_proxy": "TRUST_PROXY",
    "proxy_protocol": "PROXY_PROTOCOL",
    "trusted_platform": "TRUSTED_PLATFORM",
    "audit_log_retention_days": "AUDIT_LOG_RETENTION_DAYS",
    "analytics_disabled": "ANALYTICS_DISABLED",
    "allow_downgrade": "ALLOW_DOWNGRADE",
    "allow_insecure_callback_urls": "ALLOW_INSECURE_CALLBACK_URLS",
    "internal_app_url": "INTERNAL_APP_URL",
    "ui_config_disabled": "UI_CONFIG_DISABLED",
    "disable_rate_limiting": "DISABLE_RATE_LIMITING",
    "version_check_disabled": "VERSION_CHECK_DISABLED",
    "static_api_key": "STATIC_API_KEY",
    "static_api_key_file": "STATIC_API_KEY_FILE",
    "allowed_frame_ancestors": "ALLOWED_FRAME_ANCESTORS",
    "cache_path": "CACHE_PATH",
    "file_backend": "FILE_BACKEND",
    "upload_path": "UPLOAD_PATH",
    "s3_bucket": "S3_BUCKET",
    "s3_region": "S3_REGION",
    "s3_endpoint": "S3_ENDPOINT",
    "s3_access_key_id": "S3_ACCESS_KEY_ID",
    "s3_secret_access_key": "S3_SECRET_ACCESS_KEY",
    "s3_secret_access_key_file": "S3_SECRET_ACCESS_KEY_FILE",
    "s3_force_path_style": "S3_FORCE_PATH_STYLE",
    "s3_disable_default_integrity_checks": "S3_DISABLE_DEFAULT_INTEGRITY_CHECKS",
    "port": "PORT",
    "host": "HOST",
    "unix_socket": "UNIX_SOCKET",
    "unix_socket_mode": "UNIX_SOCKET_MODE",
    "systemd_socket": "SYSTEMD_SOCKET",
    "local_ipv6_ranges": "LOCAL_IPV6_RANGES",
    "outbound_allowed_hosts_scim": "OUTBOUND_ALLOWED_HOSTS_SCIM",
    "outbound_allowed_hosts_backchannel_logout": "OUTBOUND_ALLOWED_HOSTS_BACKCHANNEL_LOGOUT",
    "outbound_allowed_hosts_federated_jwks": "OUTBOUND_ALLOWED_HOSTS_FEDERATED_JWKS",
    "outbound_allowed_hosts_client_logo": "OUTBOUND_ALLOWED_HOSTS_CLIENT_LOGO",
    "outbound_allowed_hosts_client_metadata": "OUTBOUND_ALLOWED_HOSTS_CLIENT_METADATA",
    "outbound_allowed_hosts_ldap_picture": "OUTBOUND_ALLOWED_HOSTS_LDAP_PICTURE",
    "tls_cert": "TLS_CERT",
    "tls_cert_file": "TLS_CERT_FILE",
    "tls_key": "TLS_KEY",
    "tls_key_file": "TLS_KEY_FILE",
    "maxmind_license_key": "MAXMIND_LICENSE_KEY",
    "maxmind_license_key_file": "MAXMIND_LICENSE_KEY_FILE",
    "geolite_db_path": "GEOLITE_DB_PATH",
    "geolite_db_url": "GEOLITE_DB_URL",
    "cloudflare_location_headers": "CLOUDFLARE_LOCATION_HEADERS",
    "icon_library_url": "ICON_LIBRARY_URL",
    "fido_mds_url": "FIDO_MDS_URL",
    "fido_cmds_url": "FIDO_CMDS_URL",
    "cluster_port": "CLUSTER_PORT",
    "cluster_address": "CLUSTER_ADDRESS",
    "francis_runtime_address": "FRANCIS_RUNTIME_ADDRESS",
    "francis_host_psk": "FRANCIS_HOST_PSK",
    "francis_host_psk_file": "FRANCIS_HOST_PSK_FILE",
    "francis_host_jwt_file": "FRANCIS_HOST_JWT_FILE",
    "francis_ca": "FRANCIS_CA",
    "francis_ca_file": "FRANCIS_CA_FILE",
    "ha_enabled": "HA_ENABLED",
    "log_level": "LOG_LEVEL",
    "log_json": "LOG_JSON",
    "log_query_args": "LOG_QUERY_ARGS",
}

ENV_NAME_RE = re.compile(r"^[A-Z_][A-Z0-9_]*$")
RESERVED_CUSTOM_ENV = set(OPTION_TO_ENV.values()) | {
    "DISMISS_SQLITE_STORAGE_WARNING", "POCKET_ID_DATA_DIR", "PATH", "LD_PRELOAD",
    "LD_LIBRARY_PATH", "HOME", "USER", "SHELL",
}
FILE_SECRET_ALIASES = {
    "ENCRYPTION_KEY_FILE", "DB_CONNECTION_STRING_FILE", "STATIC_API_KEY_FILE",
    "S3_SECRET_ACCESS_KEY_FILE", "MAXMIND_LICENSE_KEY_FILE", "FRANCIS_HOST_PSK_FILE", "FRANCIS_CA_FILE",
    "TLS_CERT_FILE", "TLS_KEY_FILE",
}


def format_value(value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (str, int, float)):
        return str(value)
    raise ValueError(f"Environment values must be strings, numbers, or booleans (got {type(value).__name__})")


def build_env_dict(options: dict[str, Any], data_dir: str, resolved_key_file: str = "") -> dict[str, str]:
    geolite_db_url = options.get("geolite_db_url")
    if geolite_db_url not in (None, ""):
        if not isinstance(geolite_db_url, str):
            raise ValueError("GEOLITE_DB_URL must be an HTTP or HTTPS URL")
        try:
            parsed_url = urlsplit(geolite_db_url)
        except ValueError as error:
            raise ValueError("GEOLITE_DB_URL must be an HTTP or HTTPS URL") from error
        if parsed_url.scheme not in {"http", "https"} or not parsed_url.hostname:
            raise ValueError("GEOLITE_DB_URL must be an HTTP or HTTPS URL")

    env = {"POCKET_ID_DATA_DIR": data_dir}
    for option, name in OPTION_TO_ENV.items():
        if option not in options:
            continue
        value = options[option]
        if value is None or value == "":
            continue
        env[name] = format_value(value)

    if options.get("accept_sqlite_storage_warning") is True:
        env["DISMISS_SQLITE_STORAGE_WARNING"] = "i accept the risks"
    if "DB_CONNECTION_STRING" not in env and "DB_CONNECTION_STRING_FILE" not in env:
        env["DB_CONNECTION_STRING"] = data_dir
    if "UPLOAD_PATH" not in env:
        env["UPLOAD_PATH"] = f"{data_dir}/uploads"
    if not env.get("CACHE_PATH"):
        env["CACHE_PATH"] = "/run/pocket-id/cache"
    if resolved_key_file and not env.get("ENCRYPTION_KEY") and not env.get("ENCRYPTION_KEY_FILE"):
        env["ENCRYPTION_KEY_FILE"] = resolved_key_file

    custom = options.get("custom_env_vars", [])
    if not isinstance(custom, list):
        raise ValueError("custom_env_vars must be a list of name/value entries")
    seen = set()
    for index, item in enumerate(custom, 1):
        if not isinstance(item, dict):
            raise ValueError(f"Custom environment entry {index} must be a mapping")
        name = str(item.get("name", "")).strip()
        if not ENV_NAME_RE.fullmatch(name):
            raise ValueError(f"Invalid custom environment variable name at entry {index}: {name!r}")
        if name in RESERVED_CUSTOM_ENV:
            raise ValueError(f"Custom environment variable {name} is reserved by the app")
        if name in seen:
            raise ValueError(f"Duplicate custom environment variable: {name}")
        if "value" not in item:
            raise ValueError(f"Custom environment variable {name} has no value")
        seen.add(name)
        env[name] = format_value(item["value"])
    for alias in FILE_SECRET_ALIASES:
        value_name = alias.removesuffix("_FILE")
        if env.get(alias) and env.get(value_name):
            raise ValueError(f"Set either {value_name} or {alias}, not both")
    return env


def stage_secret_files(env: dict[str, str], secret_dir: Path):
    """Copy Docker-style *_FILE secrets into a private runtime directory owned by the app user."""
    secret_dir.mkdir(parents=True, exist_ok=True)
    for alias in FILE_SECRET_ALIASES:
        source_value = env.get(alias)
        if not source_value:
            continue
        source = Path(source_value).expanduser()
        if not source.is_file():
            raise ValueError(f"Secret file for {alias} does not exist or is not a regular file")
        destination = secret_dir / alias.removesuffix("_FILE")
        destination.write_bytes(source.read_bytes())
        destination.chmod(0o600)
        env[alias] = str(destination)


def main() -> int:
    parser = argparse.ArgumentParser(description="Render Pocket ID environment file")
    parser.add_argument("--options", required=True, help="Path to /data/options.json")
    parser.add_argument("--data-dir", required=True, help="Resolved persistent app data directory")
    parser.add_argument("--resolved-key-file", default="", help="Persisted encryption key path")
    parser.add_argument("--secret-dir", required=True, help="Private runtime directory for *_FILE secrets")
    parser.add_argument("--output", required=True, help="Output .env file path")
    args = parser.parse_args()
    options_path = Path(args.options)
    options = json.loads(options_path.read_text(encoding="utf-8")) if options_path.exists() else {}
    if not isinstance(options, dict):
        raise ValueError("Home Assistant options must be a JSON object")
    env = build_env_dict(options, args.data_dir, args.resolved_key_file)
    stage_secret_files(env, Path(args.secret_dir))
    lines = ["# Generated by the Home Assistant Pocket ID app"]
    lines.extend(f"{name}={shlex.quote(value)}" for name, value in sorted(env.items()))
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    output.chmod(0o600)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"Configuration error: {error}", file=sys.stderr)
        raise SystemExit(1)
