#!/usr/bin/env python3
"""
Wandelt Home Assistant Add-on Optionen (/data/options.json) sicher in
Pocket ID v3 Umgebungsvariablen um. Unterstützt alle offiziellen v3 Env-Vars
sowie 1..N benutzerdefinierte custom_env_vars.
"""

import argparse
import json
import os
import re
import shlex
import sys
from pathlib import Path
from typing import Any, Dict

# Mapping: Home Assistant Option Key -> Pocket ID Environment Variable
OPTION_TO_ENV: Dict[str, str] = {
    # Essentials
    "app_url": "APP_URL",
    "encryption_key": "ENCRYPTION_KEY",
    "encryption_key_file": "ENCRYPTION_KEY_FILE",
    "puid": "PUID",
    "pgid": "PGID",
    # Network & Reverse Proxy
    "port": "PORT",
    "host": "HOST",
    "internal_app_url": "INTERNAL_APP_URL",
    "trust_proxy": "TRUST_PROXY",
    "trusted_platform": "TRUSTED_PLATFORM",
    "proxy_protocol": "PROXY_PROTOCOL",
    "unix_socket": "UNIX_SOCKET",
    "unix_socket_mode": "UNIX_SOCKET_MODE",
    "systemd_socket": "SYSTEMD_SOCKET",
    "tls_cert_file": "TLS_CERT_FILE",
    "tls_key_file": "TLS_KEY_FILE",
    "tls_cert": "TLS_CERT",
    "tls_key": "TLS_KEY",
    "local_ipv6_ranges": "LOCAL_IPV6_RANGES",
    "actors_port": "ACTORS_PORT",
    "actors_host": "ACTORS_HOST",
    # Database & File Storage
    "db_connection_string": "DB_CONNECTION_STRING",
    "db_connection_string_file": "DB_CONNECTION_STRING_FILE",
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
    "allow_downgrade": "ALLOW_DOWNGRADE",
    # Security & API
    "allow_insecure_callback_urls": "ALLOW_INSECURE_CALLBACK_URLS",
    "disable_rate_limiting": "DISABLE_RATE_LIMITING",
    "static_api_key": "STATIC_API_KEY",
    "static_api_key_file": "STATIC_API_KEY_FILE",
    "audit_log_retention_days": "AUDIT_LOG_RETENTION_DAYS",
    # Outbound Requests
    "outbound_allowed_hosts_scim": "OUTBOUND_ALLOWED_HOSTS_SCIM",
    "outbound_allowed_hosts_backchannel_logout": "OUTBOUND_ALLOWED_HOSTS_BACKCHANNEL_LOGOUT",
    "outbound_allowed_hosts_federated_jwks": "OUTBOUND_ALLOWED_HOSTS_FEDERATED_JWKS",
    "outbound_allowed_hosts_client_logo": "OUTBOUND_ALLOWED_HOSTS_CLIENT_LOGO",
    "outbound_allowed_hosts_client_metadata": "OUTBOUND_ALLOWED_HOSTS_CLIENT_METADATA",
    "outbound_allowed_hosts_ldap_picture": "OUTBOUND_ALLOWED_HOSTS_LDAP_PICTURE",
    # GeoIP & Locations
    "maxmind_license_key": "MAXMIND_LICENSE_KEY",
    "maxmind_license_key_file": "MAXMIND_LICENSE_KEY_FILE",
    "geolite_db_path": "GEOLITE_DB_PATH",
    "geolite_db_url": "GEOLITE_DB_URL",
    "cloudflare_location_headers": "CLOUDFLARE_LOCATION_HEADERS",
    # Logging & Telemetry
    "log_level": "LOG_LEVEL",
    "log_json": "LOG_JSON",
    "log_query_args": "LOG_QUERY_ARGS",
    "analytics_disabled": "ANALYTICS_DISABLED",
    "version_check_disabled": "VERSION_CHECK_DISABLED",
    "icon_library_url": "ICON_LIBRARY_URL",
    # UI Configuration Override
    "ui_config_disabled": "UI_CONFIG_DISABLED",
    "app_name": "APP_NAME",
    "session_duration": "SESSION_DURATION",
    "emails_verified": "EMAILS_VERIFIED",
    "disable_animations": "DISABLE_ANIMATIONS",
    "allow_own_account_edit": "ALLOW_OWN_ACCOUNT_EDIT",
    "allow_user_signups": "ALLOW_USER_SIGNUPS",
    "signup_default_user_group_ids": "SIGNUP_DEFAULT_USER_GROUP_IDS",
    "signup_default_custom_claims": "SIGNUP_DEFAULT_CUSTOM_CLAIMS",
    "require_user_email": "REQUIRE_USER_EMAIL",
    "email_verification_enabled": "EMAIL_VERIFICATION_ENABLED",
    # SMTP / Email
    "smtp_host": "SMTP_HOST",
    "smtp_port": "SMTP_PORT",
    "smtp_from": "SMTP_FROM",
    "smtp_user": "SMTP_USER",
    "smtp_password": "SMTP_PASSWORD",
    "smtp_tls": "SMTP_TLS",
    "smtp_skip_cert_verify": "SMTP_SKIP_CERT_VERIFY",
    "email_login_notification_enabled": "EMAIL_LOGIN_NOTIFICATION_ENABLED",
    "email_one_time_access_as_admin_enabled": "EMAIL_ONE_TIME_ACCESS_AS_ADMIN_ENABLED",
    "email_one_time_access_as_unauthenticated_enabled": "EMAIL_ONE_TIME_ACCESS_AS_UNAUTHENTICATED_ENABLED",
    "email_api_key_expiration_enabled": "EMAIL_API_KEY_EXPIRATION_ENABLED",
    # LDAP
    "ldap_enabled": "LDAP_ENABLED",
    "ldap_url": "LDAP_URL",
    "ldap_bind_dn": "LDAP_BIND_DN",
    "ldap_bind_password": "LDAP_BIND_PASSWORD",
    "ldap_base": "LDAP_BASE",
    "ldap_user_search_filter": "LDAP_USER_SEARCH_FILTER",
    "ldap_user_group_search_filter": "LDAP_USER_GROUP_SEARCH_FILTER",
    "ldap_skip_cert_verify": "LDAP_SKIP_CERT_VERIFY",
    "ldap_soft_delete_users": "LDAP_SOFT_DELETE_USERS",
    "ldap_attribute_user_unique_identifier": "LDAP_ATTRIBUTE_USER_UNIQUE_IDENTIFIER",
    "ldap_attribute_user_username": "LDAP_ATTRIBUTE_USER_USERNAME",
    "ldap_attribute_user_email": "LDAP_ATTRIBUTE_USER_EMAIL",
    "ldap_attribute_user_first_name": "LDAP_ATTRIBUTE_USER_FIRST_NAME",
    "ldap_attribute_user_last_name": "LDAP_ATTRIBUTE_USER_LAST_NAME",
    "ldap_attribute_user_profile_picture": "LDAP_ATTRIBUTE_USER_PROFILE_PICTURE",
    "ldap_attribute_group_member": "LDAP_ATTRIBUTE_GROUP_MEMBER",
    "ldap_attribute_group_unique_identifier": "LDAP_ATTRIBUTE_GROUP_UNIQUE_IDENTIFIER",
    "ldap_attribute_group_name": "LDAP_ATTRIBUTE_GROUP_NAME",
    "ldap_attribute_admin_group": "LDAP_ATTRIBUTE_ADMIN_GROUP",
    # Observability
    "metrics_enabled": "METRICS_ENABLED",
    "tracing_enabled": "TRACING_ENABLED",
    "otel_exporter_otlp_endpoint": "OTEL_EXPORTER_OTLP_ENDPOINT",
    "otel_exporter_otlp_protocol": "OTEL_EXPORTER_OTLP_PROTOCOL",
}

ENV_NAME_RE = re.compile(r"^[A-Z_][A-Z0-9_]*$")


def format_value(val: Any) -> str:
    if isinstance(val, bool):
        return "true" if val else "false"
    return str(val)


def build_env_dict(
    options: Dict[str, Any],
    data_dir: str,
    resolved_key_file: str = "",
) -> Dict[str, str]:
    env: Dict[str, str] = {
        "POCKET_ID_DATA_DIR": data_dir,
    }

    for opt_key, env_key in OPTION_TO_ENV.items():
        if opt_key not in options:
            continue
        raw_val = options[opt_key]
        if raw_val is None or raw_val == "":
            continue
        env[env_key] = format_value(raw_val)

    # Sonderbehandlung: dismiss_sqlite_storage_warning erwartet exakt "i accept the risks"
    if options.get("dismiss_sqlite_storage_warning") is True:
        env["DISMISS_SQLITE_STORAGE_WARNING"] = "i accept the risks"

    # Standard-Pfade innerhalb des aufgelösten Datenverzeichnisses setzen, falls leer
    if "DB_CONNECTION_STRING" not in env and "DB_CONNECTION_STRING_FILE" not in env:
        env["DB_CONNECTION_STRING"] = f"{data_dir}/pocket-id.db"

    if "UPLOAD_PATH" not in env:
        env["UPLOAD_PATH"] = f"{data_dir}/uploads"

    if "GEOLITE_DB_PATH" not in env:
        env["GEOLITE_DB_PATH"] = f"{data_dir}/GeoLite2-City.mmdb"

    # Automatisch generierter / migrierter Encryption-Key-File
    if resolved_key_file and "ENCRYPTION_KEY" not in env and "ENCRYPTION_KEY_FILE" not in env:
        env["ENCRYPTION_KEY_FILE"] = resolved_key_file

    # 1..N Benutzerdefinierte Environment-Variablen anwenden (höchste Priorität!)
    custom_vars = options.get("custom_env_vars", [])
    if isinstance(custom_vars, list):
        for item in custom_vars:
            if not isinstance(item, dict):
                continue
            name = str(item.get("name", "")).strip()
            value = str(item.get("value", ""))
            if not name:
                continue
            if not ENV_NAME_RE.match(name):
                raise ValueError(f"Ungültiger Environment-Variablenname: {name}")
            env[name] = value

    return env


def main() -> int:
    parser = argparse.ArgumentParser(description="Render Pocket ID environment file")
    parser.add_argument("--options", required=True, help="Path to /data/options.json")
    parser.add_argument("--data-dir", required=True, help="Resolved persistent data directory")
    parser.add_argument("--resolved-key-file", default="", help="Fallback encryption key file")
    parser.add_argument("--output", required=True, help="Output .env file path")
    args = parser.parse_args()

    options_path = Path(args.options)
    if options_path.exists():
        options = json.loads(options_path.read_text(encoding="utf-8"))
    else:
        options = {}

    env_map = build_env_dict(options, args.data_dir, args.resolved_key_file)

    lines = ["# Auto-generated by Home Assistant Pocket ID App (seb5594)"]
    for k, v in sorted(env_map.items()):
        lines.append(f"{k}={shlex.quote(v)}")

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
