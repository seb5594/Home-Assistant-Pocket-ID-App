"""Fail-safe migration, update, rootless runtime, and branding scenarios."""

import datetime as dt
from contextlib import closing
import importlib.util
import http.client
import io
import json
import os
import shlex
import sqlite3
import subprocess
import tarfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
import yaml
from securetar import SecureTarArchive

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "pocket-id"
SCRIPTS = APP / "rootfs" / "usr" / "local" / "bin"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


watcher = load_module("upstream_watcher", ROOT / ".github" / "scripts" / "upstream_watcher.py")
render_env = load_module("render_env", SCRIPTS / "render_env.py")
migration = load_module("pocket_id_migrate", SCRIPTS / "pocket-id-migrate.py")
snapshot = load_module("pocket_id_snapshot", SCRIPTS / "pocket-id-snapshot.py")
restore = load_module("pocket_id_restore", SCRIPTS / "pocket-id-restore.py")
options_migration = load_module("pocket_id_options", SCRIPTS / "pocket-id-options.py")
schema_repair = load_module("pocket_id_schema_repair", SCRIPTS / "pocket-id-schema-repair.py")
proxy = load_module("pocket_id_ingress_proxy", SCRIPTS / "footer_injector_proxy.py")


def make_db(path: Path, username: str = "sebastian") -> bytes:
    with closing(sqlite3.connect(path)) as database:
        database.execute("DROP TABLE IF EXISTS users")
        database.execute("CREATE TABLE users (id TEXT PRIMARY KEY, username TEXT)")
        database.execute("INSERT INTO users VALUES ('u1', ?)", (username,))
        database.commit()
    return path.read_bytes()


def make_v310_handover_database(data_dir: Path) -> Path:
    """Model the exact old-name schema that Pocket ID upgrade v3.10 handed to goose."""
    data_dir.mkdir(parents=True, exist_ok=True)
    database_path = data_dir / "pocket-id.db"
    with closing(sqlite3.connect(database_path)) as db:
        db.executescript("""
            PRAGMA foreign_keys = ON;
            CREATE TABLE goose_db_version (id INTEGER PRIMARY KEY AUTOINCREMENT, version_id BIGINT NOT NULL, is_applied BOOLEAN NOT NULL);
            INSERT INTO goose_db_version (version_id, is_applied) VALUES (0, 1), (20261114130000, 1);
            CREATE TABLE oidc_claim_mapping_policies (
                id TEXT NOT NULL PRIMARY KEY, created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                name TEXT NOT NULL, is_default BOOLEAN NOT NULL DEFAULT FALSE, claim_mappings BLOB NOT NULL
            );
            CREATE UNIQUE INDEX idx_oidc_claim_mapping_policies_default
                ON oidc_claim_mapping_policies (is_default) WHERE is_default;
            CREATE TABLE oidc_clients (
                id TEXT NOT NULL PRIMARY KEY, created_at DATETIME NOT NULL, name TEXT, notes TEXT,
                claim_mapping_policy_id TEXT REFERENCES oidc_claim_mapping_policies(id) ON DELETE SET NULL
            );
            CREATE TABLE oidc_clients_allowed_user_groups (
                oidc_client_id TEXT NOT NULL REFERENCES oidc_clients(id), user_group_id TEXT NOT NULL
            );
            CREATE TABLE oidc_clients_allowed_apis (
                oidc_client_id TEXT NOT NULL REFERENCES oidc_clients(id), api_id TEXT NOT NULL
            );
            CREATE INDEX idx_oidc_clients_allowed_apis_api_id ON oidc_clients_allowed_apis(api_id);
            CREATE TABLE oidc_clients_allowed_api_permissions (
                oidc_client_id TEXT NOT NULL REFERENCES oidc_clients(id), api_permission_id TEXT NOT NULL
            );
            CREATE TABLE user_authorized_oidc_clients (
                user_id TEXT NOT NULL, oidc_client_id TEXT NOT NULL REFERENCES oidc_clients(id)
            );
            CREATE TABLE oidc_custom_scopes (id TEXT NOT NULL PRIMARY KEY, oidc_client_id TEXT NOT NULL);
            CREATE TABLE scim_service_providers (id TEXT NOT NULL PRIMARY KEY, oidc_client_id TEXT NOT NULL);
            CREATE TABLE apis (
                id TEXT NOT NULL PRIMARY KEY, created_at DATETIME NOT NULL, updated_at DATETIME,
                name TEXT NOT NULL, audience TEXT NOT NULL UNIQUE,
                allow_cimd_clients BOOLEAN NOT NULL DEFAULT FALSE
            );
            INSERT INTO oidc_claim_mapping_policies (id, name, is_default, claim_mappings)
                VALUES ('policy-1', 'Keep me', 1, X'7B7D');
            INSERT INTO oidc_clients (id, created_at, name, notes, claim_mapping_policy_id)
                VALUES ('client-1', '2026-12-10', 'Example', 'Existing client', 'policy-1');
            INSERT INTO apis (id, created_at, name, audience)
                VALUES ('api-1', '2026-12-10', 'Existing API', 'https://api.example.test');
            INSERT INTO oidc_clients_allowed_user_groups VALUES ('client-1', 'group-1');
            INSERT INTO oidc_clients_allowed_apis VALUES ('client-1', 'api-1');
            INSERT INTO oidc_clients_allowed_api_permissions VALUES ('client-1', 'permission-1');
            INSERT INTO user_authorized_oidc_clients VALUES ('user-1', 'client-1');
            INSERT INTO oidc_custom_scopes VALUES ('scope-1', 'client-1');
            INSERT INTO scim_service_providers VALUES ('provider-1', 'client-1');
        """)
        db.commit()
    (data_dir / ".migration-source.json").write_text(
        json.dumps({"source_server_version": "v2.19.3"}), encoding="utf-8"
    )
    return database_path


def make_missing_signing_alg_database(
    data_dir: Path,
    version: int = 20261114130000,
    client_signing_alg: bool = False,
    api_signing_alg: bool = False,
) -> Path:
    """Model imported v2 data with independently repairable signing migrations."""
    data_dir.mkdir(parents=True, exist_ok=True)
    database_path = data_dir / "pocket-id.db"
    with closing(sqlite3.connect(database_path)) as db:
        db.executescript(f"""
            CREATE TABLE goose_db_version (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                version_id BIGINT NOT NULL,
                is_applied BOOLEAN NOT NULL
            );
            INSERT INTO goose_db_version (version_id, is_applied) VALUES (0, 1), ({version}, 1);
            CREATE TABLE claim_mapping_policies (
                id TEXT NOT NULL PRIMARY KEY,
                name TEXT NOT NULL
            );
            CREATE TABLE clients (
                id TEXT NOT NULL PRIMARY KEY,
                created_at DATETIME NOT NULL,
                name TEXT
            );
            CREATE TABLE apis (
                id TEXT NOT NULL PRIMARY KEY,
                created_at DATETIME NOT NULL,
                updated_at DATETIME,
                name TEXT NOT NULL,
                audience TEXT NOT NULL UNIQUE,
                allow_cimd_clients BOOLEAN NOT NULL DEFAULT FALSE
            );
            INSERT INTO apis (id, created_at, name, audience)
                VALUES ('api-1', '2026-12-10', 'Existing API', 'https://api.example.test');
            INSERT INTO clients (id, created_at, name)
                VALUES ('client-1', '2026-12-10', 'Existing client');
        """)
        if client_signing_alg:
            db.execute("ALTER TABLE clients ADD COLUMN token_signing_alg TEXT NOT NULL DEFAULT ''")
        if api_signing_alg:
            db.execute("ALTER TABLE apis ADD COLUMN access_token_signing_alg TEXT NOT NULL DEFAULT ''")
        db.commit()
    (data_dir / ".migration-source.json").write_text(
        json.dumps({"source_server_version": "v2.19.3"}), encoding="utf-8"
    )
    return database_path


def patch_signing_migration_files(monkeypatch) -> None:
    migrations = APP / "rootfs" / "usr" / "local" / "share" / "pocket-id" / "migrations"
    monkeypatch.setattr(
        schema_repair,
        "CLIENT_SIGNING_ALG_MIGRATION_FILE",
        migrations / "20261114125997_client_token_signing_alg.sqlite.sql",
    )
    monkeypatch.setattr(
        schema_repair,
        "API_SIGNING_ALG_MIGRATION_FILE",
        migrations / "20261114125999_api_access_token_signing_alg.sqlite.sql",
    )


def tar_add_bytes(archive: tarfile.TarFile, name: str, payload: bytes, kind=tarfile.REGTYPE):
    member = tarfile.TarInfo(name)
    member.size = len(payload)
    member.type = kind
    archive.addfile(member, io.BytesIO(payload) if kind == tarfile.REGTYPE else None)


def make_supervisor_backup(tmp_path: Path, files: dict[str, bytes] | None = None,
                           password: str | None = None, slug: str = "pocket-id",
                           options: dict | None = None,
                           saved_options: dict | None = None) -> Path:
    """Create the Supervisor outer TAR and encrypted inner add-on TAR."""
    tmp_path.mkdir(parents=True, exist_ok=True)
    files = files or {}
    metadata = {"slug": "test-backup", "addons": [
        {"slug": slug, "name": "Pocket ID", "version": "2.19.3"},
    ]}
    outer_bytes = io.BytesIO()
    with SecureTarArchive(fileobj=outer_bytes, mode="w", password=password) as outer:
        tar_add_bytes(outer.tar, "backup.json", json.dumps(metadata).encode())
        with outer.create_tar(f"{slug}.tar", gzip=False) as inner:
            if saved_options is not None:
                tar_add_bytes(inner, "addon.json", json.dumps({"user": {"options": saved_options}}).encode())
            if options is not None:
                tar_add_bytes(inner, "data/options.json", json.dumps(options).encode())
            for name, payload in files.items():
                if isinstance(payload, tuple) and payload[0] == "symlink":
                    member = tarfile.TarInfo(name)
                    member.type = tarfile.SYMTYPE
                    member.linkname = payload[1]
                    inner.addfile(member)
                else:
                    tar_add_bytes(inner, name, payload)
    destination = tmp_path / "pocket-id-supervisor-backup.tar"
    destination.write_bytes(outer_bytes.getvalue())
    return destination


def test_manifest_options_translations_arches_and_official_pngs():
    config = yaml.safe_load((APP / "config.yaml").read_text(encoding="utf-8"))
    expected = {"amd64", "aarch64", "armv7", "armhf", "i386"}
    assert config["stage"] == "stable"
    state = json.loads((ROOT / ".github" / "upstream_state.json").read_text(encoding="utf-8"))
    project = json.loads((ROOT / "project.json").read_text(encoding="utf-8"))
    assert config["name"] == project["display_name"] == f"Pocket ID (v{state['last_upstream_version']})"
    assert config["version"] == state["last_version"]
    assert config["image"] == "ghcr.io/seb5594/hass-pocket-id-app"
    assert not config.get("hassio_api", False)
    assert set(config["options"]) == {
        "log", "app_url", "trust_proxy", "maxmind", "icon_library_url", "migration", "custom_env_vars"
    }
    assert config["options"]["log"]["level"] == "info"
    assert config["options"]["trust_proxy"] is False
    assert set(config["options"]["migration"]) == {
        "import_backup", "backup_file", "backup_password", "source_version", "restore_snapshot"
    }
    assert config["options"]["migration"]["import_backup"] is True
    assert config["schema"]["migration"]["import_backup"] == "bool"
    assert config["ports"]["5594/tcp"] is None
    assert config["ports"]["1414/udp"] is None
    assert config["ingress"] is False
    assert config["homeassistant"] == "2026.12.0"
    assert "ingress_entry" not in config
    # Supervisor's ingress URL includes the root slash before concatenating ingress_entry.
    # Leaving the entry unset must preserve a single canonical slash after the token.
    ingress_root = "/api/hassio_ingress/test-token/"
    ingress_entry = config.get("ingress_entry")
    generated_ingress_url = ingress_root + ingress_entry if ingress_entry else ingress_root
    assert generated_ingress_url == "/api/hassio_ingress/test-token/"
    assert config["webui"] == "http://[HOST]:[PORT:5594]"
    assert set(config["arch"]) == expected
    assert not (APP / "build.yaml").exists()
    assert set(config["options"]) == set(config["schema"])
    for language in ("en", "de"):
        translations = yaml.safe_load((APP / "translations" / f"{language}.yaml").read_text(encoding="utf-8"))
        assert set(config["options"]) == set(translations["configuration"])
        assert translations["configuration"]["log"]["name"] == "Log"
        assert translations["configuration"]["maxmind"]["name"] == "MaxMind GeoLite2"
        assert translations["configuration"]["migration"]["name"] == "Migration"
        for group in ("log", "maxmind", "migration"):
            assert set(config["options"][group]) == set(translations["configuration"][group]["fields"])
        assert "1..N" not in translations["configuration"]["custom_env_vars"]["name"]
        assert "pocket-id.org/docs/configuration/environment-variables" in translations["configuration"]["custom_env_vars"]["description"]
    assert config["schema"]["trust_proxy"] == "bool"
    assert config["schema"]["maxmind"]["download_url"] == "str?"
    for filename in ("logo.png", "icon.png"):
        data = (APP / filename).read_bytes()
        assert data.startswith(b"\x89PNG\r\n\x1a\n")
        assert data[16:24] == (512).to_bytes(4, "big") * 2
    dockerfile = (APP / "Dockerfile").read_text(encoding="utf-8")
    proxy_service = (APP / "rootfs" / "etc" / "s6-overlay" / "s6-rc.d" / "pocket-id-proxy" / "run").read_text(encoding="utf-8")
    assert f"ARG BUILD_VERSION={config['version']}" in dockerfile
    base_image = "ghcr.io/seb5594/home-assistant-base:3.25-2026.11.1"
    assert project["base_image"] == base_image
    assert set(project["base_images"].values()) == {base_image}
    assert base_image in dockerfile
    assert f"ARG BUILD_FROM={base_image}" in dockerfile
    assert "ARG VITE_PLUS_IMAGE=ghcr.io/voidzero-dev/vite-plus:1.10.0" in dockerfile
    assert "ARG GO_VERSION=1.27.5" in dockerfile
    assert "EXPOSE 1411 5594 1414/udp" in dockerfile
    assert "frontend-patches/patch-ingress-routes.cjs" in dockerfile
    assert "src/routes/+page.ts" in dockerfile
    assert "src/lib/utils/redirection-util.ts" in dockerfile
    assert 'INGRESS_PORT="5594"' in proxy_service
    assert 'INJECT_ENABLED="false"' in proxy_service
    assert '--inject-footer "${INJECT_ENABLED}"' in proxy_service
    assert "--upstream-port \"${UPSTREAM_PORT}\"" in proxy_service
    assert "TARGETARCH" in dockerfile and "TARGETVARIANT" in dockerfile
    assert f"ARG UPSTREAM_TAG=v{state['last_upstream_version']}" in dockerfile
    assert "UPSTREAM_IMAGE_DIGEST" not in dockerfile
    assert "UPSTREAM_REF" not in dockerfile
    assert "@sha256:" not in dockerfile
    assert "GO_SHA256" not in dockerfile
    assert "func upgradeLegacyDatabase" in dockerfile
    assert "upstream-v2-upgrade-supported" in dockerfile
    assert "COPY rootfs /" in dockerfile
    assert '[ "${BUILD_ARCH}" = "amd64" ]' in dockerfile
    assert "distroless" not in dockerfile.lower()
    assert not (ROOT / "github").exists()


def test_managed_ci_and_daily_watcher_are_wired_to_hass_workflows():
    ci = yaml.safe_load((ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8"))
    watcher_workflow = yaml.safe_load((ROOT / ".github" / "workflows" / "watch-upstream.yaml").read_text(encoding="utf-8"))
    ci_engine = next(step for step in ci["jobs"]["pipeline"]["steps"]
                     if step.get("with", {}).get("repository") == "seb5594/hass-workflows")
    watcher_engine = next(step for step in watcher_workflow["jobs"]["check-and-build"]["steps"]
                          if step.get("with", {}).get("repository") == "seb5594/hass-workflows")
    assert ci_engine["with"]["ref"] == watcher_engine["with"]["ref"] == "main"
    assert watcher_engine["with"]["token"] == "${{ secrets.ORCHESTRATION_PAT || github.token }}"
    assert watcher_engine["with"]["persist-credentials"] is False
    assert "./.engine/.actions/project" in str(ci)
    watcher_text = (ROOT / ".github" / "workflows" / "watch-upstream.yaml").read_text(encoding="utf-8")
    assert "schedule:" in watcher_text and "cron:" in watcher_text
    assert "ghcr.io/pocket-id/pocket-id:v3" in watcher_text
    assert "build.yaml" not in watcher_text
    assert "event-name: push" in watcher_text
    assert "ref: refs/heads/${{ github.event.repository.default_branch }}" in watcher_text
    assert 'git push origin "HEAD:${DEFAULT_BRANCH}"' in watcher_text
    assert "release-target-sha:" in watcher_text
    assert "[skip ci]" in watcher_text
    project = json.loads((ROOT / "project.json").read_text(encoding="utf-8"))
    assert project["stage"] == "stable"


def test_daily_semver_uses_berlin_day_and_second_build_suffix():
    today, next_day = dt.date(2026, 12, 7), dt.date(2026, 12, 8)
    first = watcher.compute_next_version("3.0.0-dev.20261207.4", today)
    assert first == "3.0.0-20261207.4"
    assert watcher.compute_next_version("3.0.0-dev.20261207", today) == "3.0.0-20261207"
    assert watcher.compute_next_version(first, today) == "3.0.0-20261207.5"
    assert watcher.compute_next_version("3.0.0-20261207", today) == "3.0.0-20261207.1"
    assert watcher.compute_next_version("3.0.0-20261207.1", next_day) == "3.0.0-20261208"
    utc = dt.datetime(2026, 12, 7, 23, 30, tzinfo=dt.timezone.utc)
    assert watcher.berlin_date(utc) == next_day


def test_daily_semver_tracks_new_upstream_minor_release():
    today = dt.date(2026, 12, 14)
    assert watcher.compute_next_version(
        "3.0.0-20261214", today, upstream_version="v3.1.0"
    ) == "3.1.0-20261214"
    assert watcher.compute_next_version(
        "3.1.0-20261214", today, upstream_version="3.1.0"
    ) == "3.1.0-20261214.1"
    # A non-release fallback label must stay in the configured v3 series.
    assert watcher.compute_next_version(
        "3.0.0-20261214", today, upstream_version="v2.19.2-next"
    ) == "3.0.0-20261214.1"


def test_changelog_summarizes_source_commits_and_replaces_same_version(tmp_path: Path):
    commits = [{"sha": "a" * 40, "html_url": "https://github.com/pocket-id/pocket-id/commit/" + "a" * 40,
                "commit": {"message": "fix: keep existing sessions\n\nDetails", "author": {"name": "A. Dev"}},
                "author": {"login": "adev"}}]
    entry = watcher.format_changelog_entry("3.0.0-20261207", commits, "sha256:" + "f" * 64,
                                           "ghcr.io/pocket-id/pocket-id:next", "v2.19.2-next", "a" * 40)
    path = tmp_path / "CHANGELOG.md"
    path.write_text("# Changelog\n\n## 3.0.0-20261207 (old)\n- Old entry\n\n## older\n", encoding="utf-8")
    watcher.prepend_changelog(path, entry)
    updated = path.read_text(encoding="utf-8")
    assert updated.count("## 3.0.0-20261207") == 1
    assert "fix: keep existing sessions" in updated and "## older" in updated
    assert "@adev" in updated


def test_environment_renderer_covers_upstream_options_and_shell_quoting():
    options = {
        "app_url": "https://id.example.test",
        "trust_proxy": False,
        "log": {"level": "warn", "json_format": True, "database_query_parameters": True,
                "accept_sqlite_warning": True},
        "maxmind": {"license_key": "license", "license_key_file": "", "database_path": "",
                    "download_url": "https://geo.example/db?license=%s", "cloudflare_headers": True},
        "icon_library_url": "https://icons.example.test",
        "custom_env_vars": [
            {"name": "PUID", "value": "1001"},
            {"name": "PGID", "value": "1002"},
            {"name": "UPSTREAM_FUTURE_SETTING", "value": "a'; touch /tmp/never"},
        ],
    }
    env = render_env.build_env_dict(options, "/config/pocket-id", "/config/pocket-id/.encryption_key")
    mapped = {env_name for name, env_name in render_env.OPTION_TO_ENV.items()
              if render_env.get_option(options, name) not in (None, "")}
    assert mapped <= set(env)
    assert env["APP_URL"] == "https://id.example.test"
    assert env["TRUST_PROXY"] == "false"
    assert env["LOG_LEVEL"] == "warn" and env["LOG_JSON"] == "true"
    assert env["LOG_QUERY_ARGS"] == "true"
    assert env["DB_CONNECTION_STRING"] == "/config/pocket-id"
    assert env["GEOLITE_DB_URL"] == "https://geo.example/db?license=%s"
    assert env["PUID"] == "1001" and env["PGID"] == "1002"
    assert env["DISMISS_SQLITE_STORAGE_WARNING"] == "i accept the risks"
    assert env["UPSTREAM_FUTURE_SETTING"] == "a'; touch /tmp/never"
    line = "UPSTREAM_FUTURE_SETTING=" + shlex.quote(env["UPSTREAM_FUTURE_SETTING"])
    assert shlex.split(line) == ["UPSTREAM_FUTURE_SETTING=a'; touch /tmp/never"]


def test_optional_geolite_url_empty_default_is_saveable_and_invalid_urls_fail_closed():
    config = yaml.safe_load((APP / "config.yaml").read_text(encoding="utf-8"))
    options = config["options"]
    assert options["maxmind"]["download_url"] == ""
    assert "GEOLITE_DB_URL" not in render_env.build_env_dict(options, "/config/pocket-id")
    with pytest.raises(ValueError, match="GEOLITE_DB_URL must be an HTTP or HTTPS URL"):
        render_env.build_env_dict({**options, "maxmind": {**options["maxmind"], "download_url": "not a URL"}}, "/config/pocket-id")
    valid = render_env.build_env_dict(
        {**options, "maxmind": {**options["maxmind"], "download_url": "https://geo.example/db?license=%s"}},
        "/config/pocket-id"
    )
    assert valid["GEOLITE_DB_URL"] == "https://geo.example/db?license=%s"


def test_proxy_toggle_and_custom_proxy_cidrs_are_validated():
    base = yaml.safe_load((APP / "config.yaml").read_text(encoding="utf-8"))["options"]
    assert render_env.build_env_dict(base, "/config/pocket-id")["TRUST_PROXY"] == "false"
    enabled = {**base, "trust_proxy": True}
    assert render_env.build_env_dict(enabled, "/config/pocket-id")["TRUST_PROXY"] == "true"
    cidrs = {**enabled, "custom_env_vars": [{"name": "TRUST_PROXY", "value": "10.0.0.0/8,192.168.1.10"}]}
    assert render_env.build_env_dict(cidrs, "/config/pocket-id")["TRUST_PROXY"] == "10.0.0.0/8,192.168.1.10"
    with pytest.raises(ValueError, match="switch to true"):
        render_env.build_env_dict({**base, "custom_env_vars": [{"name": "TRUST_PROXY", "value": "10.0.0.0/8"}]}, "/config/pocket-id")
    with pytest.raises(ValueError, match="invalid IP address"):
        render_env.build_env_dict({**enabled, "custom_env_vars": [{"name": "TRUST_PROXY", "value": "not-an-ip"}]}, "/config/pocket-id")


def test_saved_full_form_options_move_to_groups_and_preserve_custom_values(tmp_path: Path):
    old = {
        "app_url": "https://passkey.seb5594.xyz",
        "log_level": "info",
        "log_json": False,
        "log_query_args": False,
        "accept_sqlite_storage_warning": False,
        "trust_proxy": "10.0.0.0/8",
        "TRUST_PROXY_LIST": "",
        "maxmind_license_key": "!secret maxmind_key",
        "migration_backup": "pocket-id.tar",
        "migration_backup_password": "backup-secret",
        "migration_source_version": "v2.19.3",
        "restore_snapshot": "",
        "encryption_key": "!secret encryption_key",
        "puid": 1001,
        "pgid": 1002,
        "trusted_platform": "CF-Connecting-IP",
        "proxy_protocol": "10.0.0.0/8",
        "allow_downgrade": True,
        "auto_migrate_from_v2": False,
        "custom_env_vars": [{"name": "SITE_COLOR", "value": "blue"}],
    }
    normalized, changed = options_migration.normalize_options(old)
    assert changed
    assert normalized["migration"]["import_backup"] is False
    explicitly_enabled, _ = options_migration.normalize_options(
        {**old, "migration": {"import_backup": True}}
    )
    assert explicitly_enabled["migration"]["import_backup"] is True
    assert normalized["trust_proxy"] is True
    assert normalized["custom_env_vars"] == [
        {"name": "SITE_COLOR", "value": "blue"},
        {"name": "TRUST_PROXY", "value": "10.0.0.0/8"},
        {"name": "ENCRYPTION_KEY", "value": "!secret encryption_key"},
        {"name": "PUID", "value": 1001},
        {"name": "PGID", "value": 1002},
        {"name": "PROXY_PROTOCOL", "value": "10.0.0.0/8"},
        {"name": "TRUSTED_PLATFORM", "value": "CF-Connecting-IP"},
    ]
    assert normalized["log"]["level"] == "info"
    assert normalized["maxmind"]["license_key"] == "!secret maxmind_key"
    assert normalized["migration"]["backup_file"] == "pocket-id.tar"
    assert normalized["migration"]["source_version"] == "v2.19.3"
    assert "allow_downgrade" not in normalized
    env = render_env.build_env_dict(normalized, "/config/pocket-id")
    assert env["TRUST_PROXY"] == "10.0.0.0/8"
    assert env["TRUSTED_PLATFORM"] == "CF-Connecting-IP"
    assert env["PROXY_PROTOCOL"] == "10.0.0.0/8"
    assert env["PUID"] == "1001" and env["PGID"] == "1002"

    options_file = tmp_path / "data" / "options.json"
    options_file.parent.mkdir()
    options_file.write_text(json.dumps(old), encoding="utf-8")
    runtime_file = tmp_path / "run" / "normalized-options.json"
    calls = []
    supervisor_saved = {
        **old,
        "app_url": options_migration.DEFAULT_OPTIONS["app_url"],
        "trust_proxy": False,
        "custom_env_vars": [],
    }

    def fake_api(method, endpoint, payload=None):
        calls.append((method, endpoint, payload))
        if endpoint == "/addons/self/info":
            return {"result": "ok", "data": {"options": supervisor_saved}}
        if method == "POST":
            assert "log_level" not in payload["options"]
            assert payload["options"]["maxmind"]["license_key"] == "!secret maxmind_key"
            return {"result": "ok", "data": {}}
        resolved = copy = dict(normalized)
        resolved["maxmind"] = {**normalized["maxmind"], "license_key": "resolved-key"}
        return {"result": "ok", "data": resolved}

    assert options_migration.migrate_saved_options(options_file, runtime_file, fake_api)
    assert [call[1] for call in calls] == [
        "/addons/self/info", "/addons/self/options", "/addons/self/options/config"
    ]
    assert json.loads(runtime_file.read_text(encoding="utf-8"))["maxmind"]["license_key"] == "resolved-key"
    if os.name != "nt":
        assert runtime_file.stat().st_mode & 0o777 == 0o600


def test_current_grouped_options_skip_supervisor_normalization_api(tmp_path: Path):
    options_file = tmp_path / "options.json"
    current = yaml.safe_load((APP / "config.yaml").read_text(encoding="utf-8"))["options"]
    options_file.write_text(json.dumps(current), encoding="utf-8")

    def api_must_not_be_called(*_args, **_kwargs):
        raise AssertionError("Current options must not need a Supervisor API request")

    assert not options_migration.migrate_saved_options(
        options_file, tmp_path / "run" / "options.json", api_must_not_be_called
    )


@pytest.mark.parametrize("custom,match", [
    ([{"name": "not-valid", "value": "x"}], "Invalid custom"),
    ([{"name": "PORT", "value": "9999"}], "reserved"),
    ([{"name": "NEW_FLAG", "value": "1"}, {"name": "NEW_FLAG", "value": "2"}], "Duplicate"),
])
def test_custom_env_rejects_malformed_reserved_and_duplicate_names(custom, match):
    with pytest.raises(ValueError, match=match):
        render_env.build_env_dict({"custom_env_vars": custom}, "/config/pocket-id")


def test_secret_file_aliases_are_copied_into_private_runtime_dir(tmp_path: Path):
    source = tmp_path / "secret.txt"
    source.write_text("private value\n", encoding="utf-8")
    env = {"TLS_CERT_FILE": str(source), "ENCRYPTION_KEY_FILE": str(source)}
    secret_dir = tmp_path / "runtime-secrets"
    render_env.stage_secret_files(env, secret_dir)
    assert Path(env["TLS_CERT_FILE"]).read_text(encoding="utf-8") == "private value\n"
    assert Path(env["ENCRYPTION_KEY_FILE"]).read_text(encoding="utf-8") == "private value\n"
    assert Path(env["TLS_CERT_FILE"]).parent == secret_dir


def test_secret_alias_conflicts_fail_closed():
    with pytest.raises(ValueError, match="not both"):
        render_env.build_env_dict({"custom_env_vars": [
            {"name": "TLS_CERT", "value": "inline cert"},
            {"name": "TLS_CERT_FILE", "value": "/ssl/cert.pem"},
        ]}, "/config/pocket-id")


def test_encrypted_supervisor_backup_migrates_database_uploads_key_and_keeps_source(tmp_path: Path, capsys):
    db_path, francis_path = tmp_path / "legacy.db", tmp_path / "francis.db"
    db_bytes = make_db(db_path)
    francis_bytes = make_db(francis_path, "francis")
    backup = make_supervisor_backup(tmp_path / "backup", {
        "data/pocket-id.db": db_bytes, "data/francis.db": francis_bytes,
        "data/uploads/avatar.png": b"avatar", "data/secrets/encryption_key": b"legacy-secret",
    }, password="backup-pass")
    digest_before = backup.read_bytes()
    target = tmp_path / "new-app-config" / "pocket-id"
    target.parent.mkdir()
    assert migration.import_backup(backup.parent, target, backup.name, "backup-pass", False) == backup.name
    assert backup.read_bytes() == digest_before
    with closing(sqlite3.connect(target / "pocket-id.db")) as database:
        assert database.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        assert database.execute("SELECT username FROM users WHERE id='u1'").fetchone() == ("sebastian",)
    assert (target / "francis.db").is_file()
    assert (target / "uploads" / "avatar.png").read_bytes() == b"avatar"
    assert (target / ".encryption_key").read_bytes() == b"legacy-secret"
    assert json.loads((target / ".migration-source.json").read_text())["backup"] == backup.name
    migration_log = capsys.readouterr().err
    assert "Opening the Pocket ID add-on archive" in migration_log
    assert "Archive scan complete" in migration_log
    assert "Checking SQLite integrity for pocket-id.db" in migration_log
    assert "Backup data import completed successfully" in migration_log


def test_v2_options_are_read_from_backup_and_secret_reference_is_preserved(tmp_path: Path):
    db_path = tmp_path / "legacy.db"
    backup = make_supervisor_backup(
        tmp_path / "backup",
        {"data/pocket-id.db": make_db(db_path), "data/.encryption_key": b"key"},
        options={
            "log_level": "info",
            "APP_URL": "https://passkey.seb5594.xyz",
            "TRUST_PROXY": True,
            "TRUST_PROXY_LIST": "",
            "MAXMIND_LICENSE_KEY": "resolved-secret-value",
        },
        saved_options={"MAXMIND_LICENSE_KEY": "!secret maxmind_key"},
    )
    target = tmp_path / "new" / "pocket-id"
    target.parent.mkdir()
    result = migration.import_backup(backup.parent, target, backup.name, "", False, return_options=True)
    assert result[0] == backup.name
    assert migration.map_legacy_options(result[1]) == {
        "app_url": "https://passkey.seb5594.xyz",
        "trust_proxy": True,
        "maxmind.license_key": "!secret maxmind_key",
    }
    assert not (target / "options.json").exists()


def test_v2_options_merge_into_supervisor_without_overwriting_custom_v3_values(tmp_path: Path):
    target = tmp_path / "new" / "pocket-id"
    target.mkdir(parents=True)
    runtime_options = tmp_path / "run" / "migrated-options.json"
    calls = []

    def fake_api(method, endpoint, payload=None):
        calls.append((method, endpoint, payload))
        if endpoint == "/addons/self/info":
            return {"result": "ok", "data": {"options": {
                "app_url": "http://localhost:5594", "trust_proxy": False,
                "log": {"level": "info"}, "maxmind": {"license_key": ""}, "custom_env_vars": [
                    {"name": "SITE_COLOR", "value": "blue"}
                ],
            }}}
        if method == "POST":
            return {"result": "ok", "data": {}}
        return {"result": "ok", "data": {
            "app_url": "https://passkey.seb5594.xyz", "trust_proxy": True,
            "log": {"level": "info"}, "maxmind": {"license_key": "resolved-secret-value"},
            "custom_env_vars": [{"name": "SITE_COLOR", "value": "blue"}],
        }}

    applied, kept = migration.apply_legacy_options({
        "log_level": "info", "APP_URL": "https://passkey.seb5594.xyz", "TRUST_PROXY": True,
        "TRUST_PROXY_LIST": "", "MAXMIND_LICENSE_KEY": "!secret maxmind_key",
    }, target, "legacy.tar", runtime_options, fake_api)
    assert set(applied) == {"app_url", "trust_proxy", "maxmind.license_key"}
    assert kept == []
    post = next(call[2]["options"] for call in calls if call[0] == "POST")
    assert post["app_url"] == "https://passkey.seb5594.xyz"
    assert post["trust_proxy"] is True
    assert post["maxmind"]["license_key"] == "!secret maxmind_key"
    assert post["custom_env_vars"] == [{"name": "SITE_COLOR", "value": "blue"}]
    runtime = json.loads(runtime_options.read_text(encoding="utf-8"))
    assert runtime["maxmind"]["license_key"] == "resolved-secret-value"
    if os.name != "nt":
        assert runtime_options.stat().st_mode & 0o777 == 0o600
    marker = (target / ".migration-options-applied.json").read_text(encoding="utf-8")
    assert "resolved-secret-value" not in marker and "maxmind_key" not in marker


def test_v2_options_keep_existing_v3_configuration_and_reject_invalid_proxy_list(tmp_path: Path):
    target = tmp_path / "new" / "pocket-id"
    target.mkdir(parents=True)
    calls = []

    def fake_api(method, endpoint, payload=None):
        calls.append((method, endpoint, payload))
        if endpoint == "/addons/self/info":
            return {"result": "ok", "data": {"options": {
                "app_url": "https://new.example", "trust_proxy": True,
                "log": {"level": "debug"}, "maxmind": {"license_key": "!secret newer_key"},
                "custom_env_vars": [{"name": "TRUST_PROXY", "value": "10.0.0.0/8"}],
            }}}
        return {"result": "ok", "data": {"app_url": "https://new.example"}}

    applied, kept = migration.apply_legacy_options({
        "APP_URL": "https://old.example", "TRUST_PROXY": True,
        "TRUST_PROXY_LIST": "192.168.1.0/24", "log_level": "warn",
        "MAXMIND_LICENSE_KEY": "!secret maxmind_key",
    }, target, "legacy.tar", None, fake_api)
    assert applied == []
    assert set(kept) == {"app_url", "trust_proxy", "log.level", "maxmind.license_key", "custom_env_vars"}
    assert not any(call[0] == "POST" for call in calls)
    with pytest.raises(migration.MigrationError, match="invalid IP address"):
        migration.map_legacy_options({"TRUST_PROXY": True, "TRUST_PROXY_LIST": "not-an-ip"})


def test_v2_settings_can_retry_after_supervisor_api_failure(tmp_path: Path):
    db = tmp_path / "legacy.db"
    backup = make_supervisor_backup(
        tmp_path / "backup", {"data/pocket-id.db": make_db(db), "data/.encryption_key": b"key"},
        options={"APP_URL": "https://passkey.seb5594.xyz", "TRUST_PROXY": True,
                 "TRUST_PROXY_LIST": "", "log_level": "info"},
    )
    target = tmp_path / "new" / "pocket-id"
    target.parent.mkdir()
    migration.import_backup(backup.parent, target, backup.name, "", False)

    def failing_api(method, endpoint, payload=None):
        if method == "POST":
            raise migration.MigrationError("temporary Supervisor failure")
        return {"result": "ok", "data": {"options": {
            "app_url": "http://localhost:5594", "trust_proxy": False,
            "log": {"level": "info"}, "maxmind": {"license_key": ""},
        }}}

    with pytest.raises(migration.MigrationError, match="temporary Supervisor failure"):
        migration.apply_legacy_options(
            migration.read_backup_options(backup.parent, backup.name, ""), target, backup.name,
            tmp_path / "run" / "options.json", failing_api,
        )
    assert not (target / ".migration-options-applied.json").exists()

    saved = {}
    def succeeding_api(method, endpoint, payload=None):
        if endpoint == "/addons/self/info":
            return {"result": "ok", "data": {"options": {
                "app_url": "http://localhost:5594", "trust_proxy": False,
                "log": {"level": "info"}, "maxmind": {"license_key": ""},
            }}}
        if method == "POST":
            saved.update(payload["options"])
        return {"result": "ok", "data": saved or {"app_url": "https://passkey.seb5594.xyz"}}

    options = migration.read_backup_options(backup.parent, backup.name, "")
    migration.apply_legacy_options(options, target, backup.name, tmp_path / "run" / "options.json", succeeding_api)
    assert saved["app_url"] == "https://passkey.seb5594.xyz"
    assert (target / ".migration-options-applied.json").is_file()
    assert (target / "pocket-id.db").is_file()


def test_encrypted_supervisor_backup_wrong_password_does_not_create_target(tmp_path: Path):
    db = tmp_path / "legacy.db"
    backup = make_supervisor_backup(tmp_path / "backup", {"data/pocket-id.db": make_db(db),
                                                          "data/encryption_key": b"key"}, password="right")
    target = tmp_path / "new" / "pocket-id"
    target.parent.mkdir()
    with pytest.raises(migration.MigrationError, match="password"):
        migration.import_backup(backup.parent, target, backup.name, "wrong", False)
    assert not target.exists() and backup.exists()


def test_unencrypted_backup_needs_key_or_explicit_user_key(tmp_path: Path):
    db = tmp_path / "legacy.db"
    backup = make_supervisor_backup(tmp_path / "backup", {"data/pocket-id.db": make_db(db)})
    target = tmp_path / "new" / "pocket-id"
    target.parent.mkdir()
    with pytest.raises(migration.MigrationError, match="encryption key"):
        migration.import_backup(backup.parent, target, backup.name, "", False)
    assert not target.exists()
    assert migration.import_backup(backup.parent, target, backup.name, "", True) == backup.name
    assert (target / "pocket-id.db").exists()


def test_migration_rejects_ambiguous_backup_and_preserves_existing_data(tmp_path: Path):
    db = tmp_path / "legacy.db"
    backup = make_supervisor_backup(tmp_path / "backups", {"data/pocket-id.db": make_db(db),
                                                           "data/.encryption_key": b"key"})
    (backup.parent / "second.tar").write_bytes(backup.read_bytes())
    target = tmp_path / "new" / "pocket-id"
    target.parent.mkdir()
    with pytest.raises(migration.MigrationError, match="More than one"):
        migration.import_backup(backup.parent, target, "", "", False)
    target.mkdir()
    (target / "keep").write_text("do not overwrite")
    with pytest.raises(migration.MigrationError, match="already exists"):
        migration.import_backup(backup.parent, target, backup.name, "", False)
    assert (target / "keep").read_text() == "do not overwrite"


def test_migration_rejects_traversal_and_corrupt_sqlite(tmp_path: Path):
    db = tmp_path / "legacy.db"
    traversal = make_supervisor_backup(tmp_path / "traversal", {
        "data/pocket-id.db": make_db(db), "data/.encryption_key": b"key",
        "data/../../escape.txt": b"bad",
    })
    target = tmp_path / "traversal-target" / "data"
    target.parent.mkdir()
    with pytest.raises(migration.MigrationError, match="Unsafe path"):
        migration.import_backup(traversal.parent, target, traversal.name, "", False)
    assert not (tmp_path / "escape.txt").exists()

    symlink = make_supervisor_backup(tmp_path / "symlink", {
        "data/pocket-id.db": make_db(db), "data/.encryption_key": b"key",
        "data/uploads/outside": ("symlink", "../../outside"),
    })
    symlink_target = tmp_path / "symlink-target" / "data"
    symlink_target.parent.mkdir()
    with pytest.raises(migration.MigrationError, match="link or special file"):
        migration.import_backup(symlink.parent, symlink_target, symlink.name, "", False)
    assert not symlink_target.exists()

    corrupt = make_supervisor_backup(tmp_path / "corrupt", {
        "data/pocket-id.db": b"not a sqlite database", "data/.encryption_key": b"key",
    })
    corrupt_target = tmp_path / "corrupt-target" / "data"
    corrupt_target.parent.mkdir()
    with pytest.raises(migration.MigrationError, match="Could not verify"):
        migration.import_backup(corrupt.parent, corrupt_target, corrupt.name, "", False)
    assert not corrupt_target.exists()


def test_legacy_migration_uses_verified_v2_to_v3_upgrader(tmp_path: Path):
    data = tmp_path / "pocket-id"
    data.mkdir()
    (data / ".migration-source.json").write_text(json.dumps({"source_server_version": "v2.19.3"}))
    with pytest.raises(migration.MigrationError, match="newer than this upstream build"):
        migration.ensure_compatible_upgrade(data, "v2.19.2-next")
    migration.ensure_compatible_upgrade(data, "v2.19.2-next", supports_v2_upgrade=True)
    migration.ensure_compatible_upgrade(data, "v2.19.2-next", "v2.19.3", supports_v2_upgrade=True)
    migration.ensure_compatible_upgrade(data, "v3.0.0-rc.1")
    with pytest.raises(migration.MigrationError, match="newer than this upstream build"):
        migration.ensure_compatible_upgrade(data, "v2.19.2-next")
    (data / ".migration-source.json").write_text(json.dumps({"source_addon_version": "dev"}))
    with pytest.raises(migration.MigrationError, match="does not identify its Pocket ID server version"):
        migration.ensure_compatible_upgrade(data, "v3.0.0-rc.1")
    migration.ensure_compatible_upgrade(data, "v3.0.0-rc.1", source_server_version="v2.19.3")
    with pytest.raises(migration.MigrationError, match="Cannot safely compare"):
        migration.ensure_compatible_upgrade(data, "unknown", source_server_version="v2.19.3")
    with pytest.raises(migration.MigrationError, match="newer than this upstream build"):
        migration.ensure_compatible_upgrade(data, "v2.19.2-next", "v3.0.0", supports_v2_upgrade=True)


def test_migration_preflight_requires_source_version_and_blocks_older_build_before_import():
    with pytest.raises(migration.MigrationError, match="No backup data was imported"):
        migration.ensure_compatible_versions("", "v3.0.0-rc.1")
    migration.ensure_compatible_versions("v2.19.3", "v3.0.0-rc.1")
    with pytest.raises(migration.MigrationError, match="newer than this upstream build"):
        migration.ensure_compatible_versions("v2.19.3", "v2.19.2-next")
    migration.ensure_compatible_versions("v2.19.3", "v2.19.2-next", supports_v2_upgrade=True)
    migration.ensure_compatible_versions("v2.19.3", "v3.0.0-rc.1", supports_v2_upgrade=False)


def test_v2193_supervisor_backup_is_imported_only_for_supported_v3_upgrader(tmp_path: Path, monkeypatch, capsys):
    database = tmp_path / "legacy.db"
    backup = make_supervisor_backup(tmp_path / "backup", {
        "data/pocket-id.db": make_db(database), "data/.encryption_key": b"legacy-key",
    })
    original_backup = backup.read_bytes()
    target = tmp_path / "app" / "pocket-id"
    target.parent.mkdir()
    options = tmp_path / "options.json"
    options.write_text("{}", encoding="utf-8")
    def fake_supervisor_api(method, endpoint, payload=None):
        if endpoint == "/addons/self/info":
            return {"result": "ok", "data": {"options": {}}}
        return {"result": "ok", "data": {}}

    monkeypatch.setattr(migration, "supervisor_api_request", fake_supervisor_api)
    monkeypatch.setattr(migration.sys, "argv", [
        "pocket-id-migrate.py", "--backup-dir", str(backup.parent), "--target", str(target),
        "--selected", backup.name, "--options", str(options), "--source-server-version", "v2.19.3",
        "--upstream-version", "v2.19.2-next", "--supports-v2-upgrade",
    ])

    assert migration.main() == 0
    assert (target / "pocket-id.db").is_file()
    assert (target / ".encryption_key").read_bytes() == b"legacy-key"
    assert json.loads((target / ".migration-source.json").read_text())[
        "source_server_version"
    ] == "v2.19.3"
    assert backup.read_bytes() == original_backup
    assert "will be upgraded by that tool on first startup" in capsys.readouterr().err


def test_v310_schema_handover_is_repaired_atomically_with_snapshot(tmp_path: Path, monkeypatch):
    data_dir = tmp_path / "config" / "pocket-id"
    database_path = make_v310_handover_database(data_dir)
    patch_signing_migration_files(monkeypatch)
    monkeypatch.setattr(
        schema_repair,
        "MIGRATION_FILE",
        APP / "rootfs" / "usr" / "local" / "share" / "pocket-id" / "migrations"
        / "20261114125995_rename_oidc_clients_to_clients.sqlite.sql",
    )
    snapshot_path: list[Path] = []

    def create_snapshot(path: Path):
        snapshot_path.append(snapshot.create_snapshot(path, "schema_repair_test"))

    assert schema_repair.repair_database(data_dir, create_snapshot) is True
    assert len(snapshot_path) == 2 and all(path is not None for path in snapshot_path)
    with closing(sqlite3.connect(database_path)) as db:
        tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        indexes = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='index'")}
        assert schema_repair.NEW_TABLES.issubset(tables)
        assert not schema_repair.OLD_TABLES.intersection(tables)
        assert schema_repair.NEW_INDEXES.issubset(indexes)
        assert not schema_repair.OLD_INDEXES.intersection(indexes)
        assert db.execute(
            "SELECT name, claim_mappings FROM claim_mapping_policies WHERE id='policy-1'"
        ).fetchone() == ("Keep me", b"{}")
        assert db.execute(
            "SELECT id, notes, claim_mapping_policy_id FROM clients WHERE id='client-1'"
        ).fetchone() == ("client-1", "Existing client", "policy-1")
        assert "token_signing_alg" in schema_repair.table_columns(db, "clients")
        assert "access_token_signing_alg" in schema_repair.table_columns(db, "apis")
        assert db.execute(
            "SELECT client_id, api_id FROM clients_allowed_apis"
        ).fetchone() == ("client-1", "api-1")
        assert not list(db.execute("PRAGMA foreign_key_check"))
        assert db.execute("PRAGMA integrity_check").fetchone() == ("ok",)
    with closing(sqlite3.connect(snapshot_path[0] / "pocket-id.db")) as saved:
        saved_tables = {row[0] for row in saved.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        assert "oidc_claim_mapping_policies" in saved_tables
        assert "claim_mapping_policies" not in saved_tables
        assert saved.execute(
            "SELECT name FROM oidc_claim_mapping_policies WHERE id='policy-1'"
        ).fetchone() == ("Keep me",)

    assert schema_repair.repair_database(data_dir, create_snapshot) is False
    assert len(snapshot_path) == 2


def test_v2_upgrade_repairs_client_and_api_signing_columns_with_verified_snapshot(tmp_path: Path, monkeypatch):
    data_dir = tmp_path / "config" / "pocket-id"
    database_path = make_missing_signing_alg_database(data_dir)
    patch_signing_migration_files(monkeypatch)
    snapshot_path: list[Path] = []

    def create_snapshot(path: Path):
        snapshot_path.append(snapshot.create_snapshot(path, "signing_schema_repair_test"))

    assert schema_repair.repair_database(data_dir, create_snapshot) is True
    assert len(snapshot_path) == 1 and snapshot_path[0] is not None
    with closing(sqlite3.connect(database_path)) as db:
        client_columns = schema_repair.table_columns(db, "clients")
        assert "token_signing_alg" in client_columns
        columns = schema_repair.table_columns(db, "apis")
        assert "access_token_signing_alg" in columns
        client_column = next(row for row in db.execute('PRAGMA table_info("clients")')
                             if row[1] == "token_signing_alg")
        assert client_column[3] == 1 and client_column[4] == "''"
        api_column = next(row for row in db.execute('PRAGMA table_info("apis")')
                          if row[1] == "access_token_signing_alg")
        assert api_column[3] == 1 and api_column[4] == "''"
        assert db.execute(
            "SELECT id, name, token_signing_alg FROM clients WHERE id='client-1'"
        ).fetchone() == ("client-1", "Existing client", "")
        assert db.execute(
            "SELECT id, name, audience, access_token_signing_alg FROM apis WHERE id='api-1'"
        ).fetchone() == ("api-1", "Existing API", "https://api.example.test", "")
        assert db.execute(
            "INSERT INTO clients (id, created_at, name, token_signing_alg) "
            "VALUES ('new-client', '2026-12-10', 'New client', 'ES256')"
        ).rowcount == 1
        assert db.execute(
            "INSERT INTO apis (id, created_at, name, audience, access_token_signing_alg) "
            "VALUES ('built-in', '2026-12-10', 'Pocket ID', 'https://id.example.test', 'HS256')"
        ).rowcount == 1
        assert db.execute("PRAGMA integrity_check").fetchone() == ("ok",)
    with closing(sqlite3.connect(snapshot_path[0] / "pocket-id.db")) as saved:
        assert "token_signing_alg" not in schema_repair.table_columns(saved, "clients")
        assert "access_token_signing_alg" not in schema_repair.table_columns(saved, "apis")
        assert saved.execute("SELECT id, name FROM clients WHERE id='client-1'").fetchone() == (
            "client-1", "Existing client"
        )
        assert saved.execute("SELECT id, name FROM apis WHERE id='api-1'").fetchone() == (
            "api-1", "Existing API"
        )

    assert schema_repair.repair_database(data_dir, create_snapshot) is False
    assert len(snapshot_path) == 1


def test_v2_upgrade_repairs_client_column_after_previous_api_only_repair(tmp_path: Path, monkeypatch):
    data_dir = tmp_path / "config" / "pocket-id"
    database_path = make_missing_signing_alg_database(data_dir, api_signing_alg=True)
    patch_signing_migration_files(monkeypatch)
    snapshot_path: list[Path] = []

    def create_snapshot(path: Path):
        snapshot_path.append(snapshot.create_snapshot(path, "partial_signing_repair_test"))

    assert schema_repair.repair_database(data_dir, create_snapshot) is True
    assert len(snapshot_path) == 1 and snapshot_path[0] is not None
    with closing(sqlite3.connect(database_path)) as db:
        assert "token_signing_alg" in schema_repair.table_columns(db, "clients")
        assert "access_token_signing_alg" in schema_repair.table_columns(db, "apis")
    with closing(sqlite3.connect(snapshot_path[0] / "pocket-id.db")) as saved:
        assert "token_signing_alg" not in schema_repair.table_columns(saved, "clients")
        assert "access_token_signing_alg" in schema_repair.table_columns(saved, "apis")


def test_client_signing_migration_is_repaired_independently_of_api_migration(tmp_path: Path, monkeypatch):
    data_dir = tmp_path / "config" / "pocket-id"
    database_path = make_missing_signing_alg_database(data_dir, version=20261114125998)
    patch_signing_migration_files(monkeypatch)
    snapshots = []

    assert schema_repair.repair_database(
        data_dir, lambda path: snapshots.append(snapshot.create_snapshot(path, "client_only_signing_test"))
    ) is True
    assert len(snapshots) == 1
    with closing(sqlite3.connect(database_path)) as db:
        assert "token_signing_alg" in schema_repair.table_columns(db, "clients")
        assert "access_token_signing_alg" not in schema_repair.table_columns(db, "apis")


def test_signing_schema_repair_leaves_unapplied_or_unknown_layouts_untouched(tmp_path: Path, monkeypatch):
    patch_signing_migration_files(monkeypatch)
    data_dir = tmp_path / "config" / "pocket-id"
    database_path = make_missing_signing_alg_database(data_dir, version=20261114125996)
    before = database_path.read_bytes()
    snapshots = []

    assert schema_repair.repair_database(data_dir, lambda path: snapshots.append(path)) is False
    assert snapshots == []
    assert database_path.read_bytes() == before

    with closing(sqlite3.connect(database_path)) as db:
        db.execute("UPDATE goose_db_version SET version_id = 20261114125998 WHERE id = 2")
        db.execute("ALTER TABLE clients DROP COLUMN name")
        db.commit()
    before = database_path.read_bytes()
    with pytest.raises(schema_repair.SchemaRepairError, match="clients table does not match the known v2-upgrade layout"):
        schema_repair.repair_database(data_dir, lambda path: snapshots.append(path))
    assert snapshots == []
    assert database_path.read_bytes() == before


def test_signing_schema_repair_requires_snapshot_before_any_column_change(tmp_path: Path, monkeypatch):
    data_dir = tmp_path / "config" / "pocket-id"
    database_path = make_missing_signing_alg_database(data_dir)
    patch_signing_migration_files(monkeypatch)
    before = database_path.read_bytes()

    def fail_snapshot(_path: Path):
        raise RuntimeError("snapshot failed")

    with pytest.raises(RuntimeError, match="snapshot failed"):
        schema_repair.repair_database(data_dir, fail_snapshot)
    assert database_path.read_bytes() == before
    with closing(sqlite3.connect(database_path)) as db:
        assert "token_signing_alg" not in schema_repair.table_columns(db, "clients")
        assert "access_token_signing_alg" not in schema_repair.table_columns(db, "apis")


def test_schema_repair_refuses_unknown_layout_without_snapshot_or_changes(tmp_path: Path, monkeypatch):
    data_dir = tmp_path / "config" / "pocket-id"
    database_path = make_v310_handover_database(data_dir)
    monkeypatch.setattr(
        schema_repair,
        "MIGRATION_FILE",
        APP / "rootfs" / "usr" / "local" / "share" / "pocket-id" / "migrations"
        / "20261114125995_rename_oidc_clients_to_clients.sqlite.sql",
    )
    with closing(sqlite3.connect(database_path)) as db:
        db.execute("DROP TABLE oidc_custom_scopes")
        db.commit()
    before = database_path.read_bytes()
    snapshots = []

    with pytest.raises(schema_repair.SchemaRepairError, match="does not match the known"):
        schema_repair.repair_database(data_dir, lambda path: snapshots.append(path))

    assert snapshots == []
    assert database_path.read_bytes() == before


def test_schema_repair_requires_snapshot_to_succeed_before_database_change(tmp_path: Path, monkeypatch):
    data_dir = tmp_path / "config" / "pocket-id"
    database_path = make_v310_handover_database(data_dir)
    monkeypatch.setattr(
        schema_repair,
        "MIGRATION_FILE",
        APP / "rootfs" / "usr" / "local" / "share" / "pocket-id" / "migrations"
        / "20261114125995_rename_oidc_clients_to_clients.sqlite.sql",
    )
    before = database_path.read_bytes()

    def fail_snapshot(_path: Path):
        raise RuntimeError("snapshot failed")

    with pytest.raises(RuntimeError, match="snapshot failed"):
        schema_repair.repair_database(data_dir, fail_snapshot)

    assert database_path.read_bytes() == before
    with closing(sqlite3.connect(database_path)) as db:
        assert "claim_mapping_policies" not in schema_repair.object_names(db, "table")


def test_schema_repair_rolls_back_partial_sql_when_upstream_migration_fails(tmp_path: Path, monkeypatch):
    data_dir = tmp_path / "config" / "pocket-id"
    database_path = make_v310_handover_database(data_dir)
    failed_migration = tmp_path / "failing-migration.sql"
    failed_migration.write_text(
        "ALTER TABLE oidc_clients RENAME TO clients;\nDROP INDEX missing_upstream_index;\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(schema_repair, "MIGRATION_FILE", failed_migration)
    snapshots = []

    with pytest.raises(schema_repair.SchemaRepairError, match="Could not apply"):
        schema_repair.repair_database(data_dir, lambda path: snapshots.append(path))

    assert snapshots == [data_dir]
    with closing(sqlite3.connect(database_path)) as db:
        tables = schema_repair.object_names(db, "table")
        assert "oidc_clients" in tables and "clients" not in tables
        assert "oidc_claim_mapping_policies" in tables and "claim_mapping_policies" not in tables
        assert db.execute(
            "SELECT name FROM oidc_claim_mapping_policies WHERE id='policy-1'"
        ).fetchone() == ("Keep me",)


@pytest.mark.parametrize(
    ("source_version", "upstream_version", "error"),
    [
        ("", "v3.0.0-rc.1", "No backup data was imported"),
        ("v2.19.3", "v2.19.2-next", "newer than this upstream build"),
    ],
)
def test_migration_cli_preflights_version_before_extracting_backup(
    tmp_path: Path, monkeypatch, source_version: str, upstream_version: str, error: str
):
    backup = make_supervisor_backup(tmp_path / "backup", {"data/pocket-id.db": b"not extracted"})
    backup_before = backup.read_bytes()
    target = tmp_path / "app" / "pocket-id"
    target.parent.mkdir()
    options = tmp_path / "options.json"
    options.write_text("{}", encoding="utf-8")
    monkeypatch.setattr(migration.sys, "argv", [
        "pocket-id-migrate.py", "--backup-dir", str(backup.parent), "--target", str(target),
        "--selected", backup.name, "--options", str(options), "--source-server-version", source_version,
        "--upstream-version", upstream_version,
    ])

    with pytest.raises(migration.MigrationError, match=error):
        migration.main()
    assert not target.exists()
    assert backup.read_bytes() == backup_before


def test_snapshot_is_online_verified_retained_and_restore_is_atomic(tmp_path: Path):
    data = tmp_path / "config" / "pocket-id"
    data.mkdir(parents=True)
    make_db(data / "pocket-id.db", "before")
    (data / "uploads").mkdir()
    (data / "uploads" / "avatar.png").write_bytes(b"before-avatar")
    (data / ".encryption_key").write_text("secret")
    (data / ".last_running_version").write_text("old-version")
    first = snapshot.create_snapshot(data, "before_upgrade")
    assert first and (first / "pocket-id.db").exists()
    with closing(sqlite3.connect(data / "pocket-id.db")) as db:
        db.execute("UPDATE users SET username='after' WHERE id='u1'")
        db.commit()
    (data / "uploads" / "avatar.png").write_bytes(b"after-avatar")
    marker = tmp_path / "config" / ".restore-applied"
    quarantine = restore.restore_snapshot(data, first.name, marker)
    assert quarantine and (quarantine / "pocket-id.db").exists()
    with closing(sqlite3.connect(data / "pocket-id.db")) as db:
        assert db.execute("SELECT username FROM users").fetchone() == ("before",)
    assert (data / "uploads" / "avatar.png").read_bytes() == b"before-avatar"
    assert marker.read_text().strip() == first.name
    assert restore.restore_snapshot(data, first.name, marker) is None
    for index in range(12):
        snapshot.create_snapshot(data, f"rotation_{index}")
    visible = [path for path in (data / ".snapshots").iterdir() if path.is_dir() and not path.name.startswith(".")]
    assert len(visible) == 10


def test_snapshot_and_restore_refuse_corrupt_or_unsafe_inputs(tmp_path: Path):
    data = tmp_path / "config" / "pocket-id"
    data.mkdir(parents=True)
    (data / "pocket-id.db").write_bytes(b"broken")
    with pytest.raises(RuntimeError, match="SQLite database"):
        snapshot.create_snapshot(data, "bad")
    (data / "pocket-id.db").unlink()
    with pytest.raises(ValueError, match="snapshot folder"):
        restore.restore_snapshot(data, "../outside", tmp_path / "marker")


def test_footer_patch_is_idempotent_and_fails_closed_when_upstream_layout_changes(tmp_path: Path):
    patcher, footer = APP / "frontend-patches" / "patch-footer.cjs", APP / "frontend-patches" / "BrandFooter.svelte"
    layout, component = tmp_path / "layout.svelte", tmp_path / "lib" / "BrandFooter.svelte"
    layout.write_text("<script>\n\timport { Toaster } from '@pocket-id/ui/sonner';\n</script>\n{@render children()}\n", encoding="utf-8")
    subprocess.run(["node", str(patcher), str(layout), str(footer), str(component)], check=True)
    subprocess.run(["node", str(patcher), str(layout), str(footer), str(component)], check=True)
    content = layout.read_text(encoding="utf-8")
    assert content.count("import BrandFooter") == 1 and content.count("<BrandFooter />") == 1 and component.is_file()
    assert "☕ Support my work 🍺" in component.read_text(encoding="utf-8")
    layout.write_text("<script>changed</script>\n{@render children()}\n", encoding="utf-8")
    failed = subprocess.run(["node", str(patcher), str(layout), str(footer), str(component)],
                            check=False, capture_output=True, text=True)
    assert failed.returncode != 0


def test_optional_footer_fallback_injects_complete_script_once():
    html = b"<html><body></body></html>"
    result = proxy.inject_footer_into_html(html)
    assert result.count(b'id="seb5594-ha-footer-script"') == 1
    assert b"function mountFooter() {" in result
    assert b"observer.observe(document.documentElement" in result
    assert b"</script>" in result
    assert proxy.inject_footer_into_html(result) == result


def test_ingress_frontend_base_patch_is_idempotent_and_fails_closed(tmp_path: Path):
    patcher = APP / "frontend-patches" / "patch-ingress-base.cjs"
    config = tmp_path / "vite.config.ts"
    config.write_text("plugins: [\n\tsveltekit({\n\t\tadapter: adapter(),\n\t})\n]\n", encoding="utf-8")
    subprocess.run(["node", str(patcher), str(config)], check=True)
    subprocess.run(["node", str(patcher), str(config)], check=True)
    patched = config.read_text(encoding="utf-8")
    assert patched.count("paths: { base: '/__HA_INGRESS_PATH__' },") == 1
    assert "\n\t\tpaths: { base:" in patched
    config.write_text("plugins: [sveltekit()]\n", encoding="utf-8")
    failed = subprocess.run(["node", str(patcher), str(config)], check=False,
                            capture_output=True, text=True)
    assert failed.returncode != 0


def test_ingress_frontend_auth_redirects_stay_inside_the_configured_base(tmp_path: Path):
    patcher = APP / "frontend-patches" / "patch-ingress-routes.cjs"
    home_route = tmp_path / "+page.ts"
    redirect_util = tmp_path / "redirection-util.ts"
    home_route.write_text(
        "import { redirect } from '@sveltejs/kit';\n"
        "import type { PageLoad } from './$types';\n"
        "export const load: PageLoad = async () => {\n"
        "\treturn redirect(302, '/login');\n"
        "};\n",
        encoding="utf-8",
    )
    redirect_util.write_text(
        "import type { AppConfig } from '#lib/types/application-configuration.type.ts';\n"
        "export function getAuthRedirectPath(url, hash, user, appConfig) {\n"
        "\treturn `/login?redirect=${encodeURIComponent(redirect)}`;\n"
        "\treturn '/settings';\n"
        "\treturn '/settings';\n"
        "\treturn '/settings/account';\n"
        "}\n",
        encoding="utf-8",
    )

    command = ["node", str(patcher), str(home_route), str(redirect_util)]
    subprocess.run(command, check=True)
    subprocess.run(command, check=True)

    home_content = home_route.read_text(encoding="utf-8")
    redirect_content = redirect_util.read_text(encoding="utf-8")
    assert "import { resolve } from '$app/paths';" in home_content
    assert "redirect(302, resolve('/login'))" in home_content
    assert "import { resolve } from '$app/paths';" in redirect_content
    assert "`${resolve('/login')}?redirect=${encodeURIComponent(redirect)}`" in redirect_content
    assert redirect_content.count("return resolve('/settings');") == 2
    assert "return resolve('/settings/account');" in redirect_content
    assert "return '/settings';" not in redirect_content

    home_route.write_text(
        "import { redirect } from '@sveltejs/kit';\n"
        "export const load = () => redirect(303, '/welcome');\n",
        encoding="utf-8",
    )
    before = home_route.read_text(encoding="utf-8")
    failed = subprocess.run(command, check=False, capture_output=True, text=True)
    assert failed.returncode != 0
    assert home_route.read_text(encoding="utf-8") == before

    javascript, changed = proxy.rewrite_ingress_payload(
        b"const loginPath = '/__HA_INGRESS_PATH__/login';",
        "application/javascript; charset=utf-8",
        "/api/hassio_ingress/test-token",
    )
    assert changed
    assert javascript == b"const loginPath = '/api/hassio_ingress/test-token/login';"


def test_ingress_rewrite_helpers_validate_prefix_and_rebase_static_urls():
    prefix = "/api/hassio_ingress/test-token_123"
    assert proxy.normalize_ingress_prefix(prefix + "/") == prefix
    with pytest.raises(ValueError, match="Invalid X-Ingress-Path"):
        proxy.normalize_ingress_prefix("//evil.example/path")
    assert proxy.get_ingress_prefix({"X-Forwarded-Prefix": prefix}) == prefix
    assert proxy.get_ingress_prefix({"X-Ingress-Path": prefix}) == prefix
    with pytest.raises(ValueError, match="Conflicting"):
        proxy.get_ingress_prefix(
            {"X-Forwarded-Prefix": prefix, "X-Ingress-Path": prefix + "-other"}
        )
    assert proxy.prefix_root_path("/settings", prefix) == prefix + "/settings"
    assert proxy.prefix_root_path(prefix + "/settings", prefix) == prefix + "/settings"
    assert proxy.prefix_root_path("//other.example/path", prefix) == "//other.example/path"
    assert proxy.rewrite_location_header("/login?from=home", prefix) == prefix + "/login?from=home"
    assert proxy.rewrite_location_header(
        "/__HA_INGRESS_PATH__/login", prefix
    ) == prefix + "/login"
    assert proxy.rewrite_location_header("/__HA_INGRESS_PATH__/login", "") == "/login"
    assert proxy.rewrite_location_header(
        "/__HA_INGRESS_PATH__/login?redirect=%2F__HA_INGRESS_PATH__%2Fsettings",
        prefix,
    ) == prefix + "/login?redirect=%2Fapi%2Fhassio_ingress%2Ftest-token_123%2Fsettings"
    assert proxy.rewrite_location_header("https://id.example/login", prefix) == "https://id.example/login"
    assert proxy.rewrite_set_cookie("sid=value; Path=/; HttpOnly", prefix) == f"sid=value; Path={prefix}/; HttpOnly"
    assert proxy.allow_ingress_framing("default-src 'self'; frame-ancestors 'none';") == \
        "default-src 'self'; frame-ancestors 'self';"
    assert proxy.allow_ingress_framing(
        "frame-ancestors https://dashboard.example.com;"
    ) == "frame-ancestors https://dashboard.example.com 'self';"
    assert proxy.allow_ingress_framing(
        "frame-ancestors https://dashboard.example.com 'self';"
    ) == "frame-ancestors https://dashboard.example.com 'self';"

    html = b'<html><head></head><body><link rel="icon" href="/api/favicon"><script src="/__HA_INGRESS_PATH__/_app/main.js"></script></body></html>'
    rewritten, changed = proxy.rewrite_ingress_payload(html, "text/html; charset=utf-8", prefix)
    output = rewritten.decode()
    assert changed
    assert f'<base href="{prefix}/">' in output
    assert f'<script src="{prefix}/ha-ingress-compat.js"></script>' in output
    assert f'href="{prefix}/api/favicon"' in output
    assert f'src="{prefix}/_app/main.js"' in output

    css, changed = proxy.rewrite_ingress_payload(b".logo{background:url('/img/logo.svg')}", "text/css", prefix)
    assert changed and css.decode() == f".logo{{background:url('{prefix}/img/logo.svg')}}"
    manifest, changed = proxy.rewrite_ingress_payload(
        b'{"start_url":"/","scope":"/","icons":[{"src":"/img/icon.png"}]}',
        "application/manifest+json", prefix,
    )
    assert changed and json.loads(manifest) == {
        "start_url": prefix + "/", "scope": prefix + "/", "icons": [{"src": prefix + "/img/icon.png"}]
    }
    direct, changed = proxy.rewrite_ingress_payload(html, "text/html", "")
    assert changed and b"/__HA_INGRESS_PATH__" not in direct and b"ha-ingress-compat.js" not in direct


def test_ingress_proxy_serves_rebased_page_compat_script_redirects_and_scoped_cookies(monkeypatch):
    class UpstreamHandler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            return

        def do_GET(self):
            self.server.forwarded_prefix_headers = (
                self.headers.get("X-Forwarded-Prefix"), self.headers.get("X-Ingress-Path")
            )
            if self.path == "/redirect":
                self.send_response(302)
                self.send_header("Location", "/login")
                self.send_header("Set-Cookie", "sid=value; Path=/; HttpOnly")
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            body = b'<html><head></head><body><script src="/__HA_INGRESS_PATH__/_app/app.js"></script></body></html>'
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Security-Policy", "default-src 'self'; frame-ancestors 'none';")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    upstream = ThreadingHTTPServer(("127.0.0.1", 0), UpstreamHandler)
    ingress = ThreadingHTTPServer(("127.0.0.1", 0), proxy.ProxyHandler)
    monkeypatch.setattr(proxy.ProxyHandler, "upstream_port", upstream.server_port)
    monkeypatch.setattr(proxy.ProxyHandler, "inject_footer", False)
    threads = [threading.Thread(target=server.serve_forever, daemon=True) for server in (upstream, ingress)]
    for thread in threads:
        thread.start()

    def request(path, headers=None):
        connection = http.client.HTTPConnection("127.0.0.1", ingress.server_port, timeout=5)
        connection.request("GET", path, headers=headers or {})
        response = connection.getresponse()
        result = response.status, response.getheaders(), response.read()
        connection.close()
        return result

    try:
        prefix = "/api/hassio_ingress/test-token"
        status, headers, body = request("/", {"X-Forwarded-Prefix": prefix})
        output = body.decode()
        response_headers = {name.lower(): value for name, value in headers}
        assert status == 200 and f'<base href="{prefix}/">' in output
        assert "seb5594-ha-footer-script" not in output
        assert f'src="{prefix}/_app/app.js"' in output
        assert upstream.forwarded_prefix_headers == (None, None)
        assert response_headers["vary"] == "X-Forwarded-Prefix, X-Ingress-Path"
        assert response_headers["cache-control"] == "no-store"
        assert "frame-ancestors 'self'" in response_headers["content-security-policy"]

        status, headers, _ = request("/")
        response_headers = {name.lower(): value for name, value in headers}
        assert status == 200 and "frame-ancestors 'none'" in response_headers["content-security-policy"]

        status, _, body = request("/ha-ingress-compat.js", {"X-Forwarded-Prefix": prefix})
        assert status == 200 and f'const prefix = "{prefix}";' in body.decode()

        status, headers, _ = request("/redirect", {"X-Forwarded-Prefix": prefix})
        response_headers = {name.lower(): value for name, value in headers}
        assert status == 302 and response_headers["location"] == prefix + "/login"
        assert response_headers["set-cookie"] == f"sid=value; Path={prefix}/; HttpOnly"
    finally:
        for server in (ingress, upstream):
            server.shutdown()
            server.server_close()
        for thread in threads:
            thread.join(timeout=5)


def test_rootless_bootstrap_and_service_order_are_explicit_and_fail_safe():
    bootstrap = (SCRIPTS / "pocket-id-bootstrap.sh").read_text(encoding="utf-8")
    service = (APP / "rootfs" / "etc" / "s6-overlay" / "s6-rc.d" / "pocket-id" / "run").read_text(encoding="utf-8")
    proxy = (APP / "rootfs" / "etc" / "s6-overlay" / "s6-rc.d" / "pocket-id-proxy" / "run").read_text(encoding="utf-8")
    dollar = chr(36)
    assert 'DATA_DIR="' + dollar + '{CONFIG_DIR}/pocket-id"' in bootstrap
    assert "PUID and PGID must be non-root numeric IDs" in bootstrap
    assert "pocket-id-migrate.py" in bootstrap and "pocket-id-snapshot.py" in bootstrap
    assert "pocket-id-schema-repair.py" in bootstrap
    assert "migration.import_backup" in bootstrap
    assert "Bootstrap failed during" in bootstrap
    assert "large upload directories may take a while" in bootstrap
    assert "--upstream-version" in bootstrap
    assert "upstream-v2-upgrade-supported" in bootstrap
    assert "--supports-v2-upgrade" in bootstrap
    assert 'chown "${PUID}:${PGID}" "${RUN_DIR}"' in bootstrap
    assert 'chown -R "${PUID}:${PGID}" "${DATA_DIR}" "${SECRET_DIR}" "${RUN_DIR}/cache"' in bootstrap
    assert 'chmod 0750 "${DATA_DIR}" "${RUN_DIR}"' in bootstrap
    assert 'chmod 0700 "${SECRET_DIR}" "${RUN_DIR}/cache"' in bootstrap
    assert 'su-exec "${PUID}:${PGID}" test -r "${secret_file}"' in bootstrap
    assert 'su-exec "${PUID}:${PGID}" test -w "${RUN_DIR}/cache"' in bootstrap
    assert "bashio::app.version" in bootstrap
    assert '! -e "${DATA_DIR}"' in bootstrap
    assert bootstrap.index("pocket-id-migrate.py") < bootstrap.index('mkdir -p "' + dollar + '{DATA_DIR}"')
    assert bootstrap.index("pocket-id-snapshot.py") < bootstrap.index("printf")
    assert bootstrap.index("pocket-id-snapshot.py") < bootstrap.index("pocket-id-schema-repair.py")
    assert "exec su-exec" in service
    assert 'if [[ "${PUID}" -eq 0 ]]' not in service
    assert 'INJECT_ENABLED="false"' in proxy
    shell_scripts = [
        path for path in (APP / "rootfs").rglob("*")
        if path.is_file() and (path.name in {"run", "finish"} or path.suffix == ".sh")
    ]
    for script in shell_scripts:
        script_source = script.read_text(encoding="utf-8").encode("utf-8")
        subprocess.run(["bash", "-n"], input=script_source, check=True)
    assert "find /app_configs" not in bootstrap and "find /addon_configs" not in bootstrap


def test_s6_service_metadata_is_lf_only_and_uses_current_user_bundle_layout():
    s6_root = APP / "rootfs" / "etc" / "s6-overlay"
    expected_services = {"pocket-id", "pocket-id-proxy"}
    bundle_contents = s6_root / "user-bundles.d" / "user" / "contents.d"
    assert {path.name for path in bundle_contents.iterdir()} == expected_services
    assert not (s6_root / "s6-rc.d" / "user" / "contents.d").exists()
    assert (s6_root / "s6-rc.d" / "pocket-id" / "type").read_bytes() == b"longrun\n"
    assert (s6_root / "s6-rc.d" / "pocket-id-proxy" / "type").read_bytes() == b"longrun\n"
    assert (s6_root / "s6-rc.d" / "pocket-id" / "dependencies.d" / "base").is_file()
    for path in s6_root.rglob("*"):
        if path.is_file():
            assert b"\r" not in path.read_bytes(), f"CRLF found in s6 metadata: {path}"


def test_upstream_tag_selection_prefers_verified_v3_then_uses_next(monkeypatch):
    v3 = {"image": "ghcr.io/pocket-id/pocket-id:v3", "major": "3", "version": "v3.0.0-rc.1"}
    next_image = {"image": "ghcr.io/pocket-id/pocket-id:next", "major": "2", "version": "v2.19.2-next"}
    calls = []

    def fetch(image):
        calls.append(image)
        return v3 if image.endswith(":v3") else next_image

    monkeypatch.setattr(watcher, "fetch_image_info", fetch)
    assert watcher.select_upstream_image("ghcr.io/pocket-id/pocket-id:v3") == v3
    assert calls == ["ghcr.io/pocket-id/pocket-id:v3"]
    monkeypatch.setattr(watcher, "fetch_image_info", lambda image: next_image)
    assert watcher.select_upstream_image("ghcr.io/pocket-id/pocket-id:v3") == next_image


def test_upstream_update_pins_image_and_retries_failed_release_without_version_drift(tmp_path: Path, monkeypatch):
    config_path = tmp_path / "pocket-id" / "config.yaml"
    config_path.parent.mkdir()
    config_path.write_text("name: Pocket ID (v3.0.0)\nslug: pocket-id\nversion: 3.0.0-20261207\nstage: stable\n", encoding="utf-8")
    dockerfile = config_path.parent / "Dockerfile"
    dockerfile.write_text(
        "ARG BUILD_VERSION=3.0.0-20261206\n"
        "ARG UPSTREAM_TAG=next\n",
        encoding="utf-8",
    )
    changelog_path = config_path.parent / "CHANGELOG.md"
    changelog_path.write_text("# Changelog\n", encoding="utf-8")
    state_path = tmp_path / ".github" / "upstream_state.json"
    sha, digest = "a" * 40, "sha256:" + "b" * 64
    info = {"image": "ghcr.io/pocket-id/pocket-id:v3", "digest": digest,
            "version": "v3.0.0", "revision": sha, "major": "3", "source_tag": "v3.0.0"}
    releases = iter([False, False, False, True])
    monkeypatch.setattr(watcher, "release_exists", lambda *args: next(releases))
    monkeypatch.setattr(watcher, "upstream_commits", lambda *args: [{
        "sha": sha, "commit": {"message": "fix: upstream change", "author": {"name": "Dev"}},
        "author": {"login": "dev"},
    }])
    first = watcher.prepare_update(config_path, changelog_path, state_path, info,
                                   "pocket-id/pocket-id", "seb5594/Home-Assistant-Pocket-ID-App",
                                   today=dt.date(2026, 12, 7))
    assert first == {"changed": "true", "needs_build": "true", "new_version": "3.0.0-20261207"}
    assert yaml.safe_load(config_path.read_text())["version"] == first["new_version"]
    assert f"ARG BUILD_VERSION={first['new_version']}" in dockerfile.read_text()
    assert "ARG UPSTREAM_TAG=v3.0.0" in dockerfile.read_text()
    assert "UPSTREAM_REF" not in dockerfile.read_text()
    assert "UPSTREAM_IMAGE_DIGEST" not in dockerfile.read_text()
    assert "fix: upstream change" in changelog_path.read_text()
    dockerfile.write_text(
        dockerfile.read_text()
        .replace(f"ARG BUILD_VERSION={first['new_version']}", "ARG BUILD_VERSION=3.0.0-20261206")
        .replace("ARG UPSTREAM_TAG=v3.0.0", "ARG UPSTREAM_TAG=stale"),
        encoding="utf-8",
    )
    retry = watcher.prepare_update(config_path, changelog_path, state_path, info,
                                   "pocket-id/pocket-id", "seb5594/Home-Assistant-Pocket-ID-App")
    assert retry == {"changed": "true", "needs_build": "true", "new_version": first["new_version"]}
    assert f"ARG BUILD_VERSION={first['new_version']}" in dockerfile.read_text()
    assert "ARG UPSTREAM_TAG=v3.0.0" in dockerfile.read_text()
    retry = watcher.prepare_update(config_path, changelog_path, state_path, info,
                                   "pocket-id/pocket-id", "seb5594/Home-Assistant-Pocket-ID-App")
    assert retry == {"changed": "false", "needs_build": "true", "new_version": first["new_version"]}
    released = watcher.prepare_update(config_path, changelog_path, state_path,
                                      {**info, "revision": "c" * 40, "digest": "sha256:" + "d" * 64},
                                      "pocket-id/pocket-id", "seb5594/Home-Assistant-Pocket-ID-App",
                                      today=dt.date(2026, 12, 7))
    assert released["new_version"] == "3.0.0-20261207.1"


def test_upstream_update_repairs_stale_same_digest_version_after_minor_release(tmp_path: Path, monkeypatch):
    config_path = tmp_path / "pocket-id" / "config.yaml"
    config_path.parent.mkdir()
    config_path.write_text(
        "name: Pocket ID (v3.1.0)\nslug: pocket-id\nversion: 3.0.0-20261214\nstage: stable\n",
        encoding="utf-8",
    )
    dockerfile = config_path.parent / "Dockerfile"
    dockerfile.write_text(
        "ARG BUILD_VERSION=3.0.0-20261214\nARG UPSTREAM_TAG=v3.1.0\n",
        encoding="utf-8",
    )
    changelog_path = config_path.parent / "CHANGELOG.md"
    changelog_path.write_text("# Changelog\n", encoding="utf-8")
    state_path = tmp_path / ".github" / "upstream_state.json"
    revision, digest = "a" * 40, "sha256:" + "b" * 64
    state_path.parent.mkdir()
    state_path.write_text(json.dumps({
        "last_commit_sha": revision,
        "last_image_digest": digest,
        "last_version": "3.0.0-20261214",
    }), encoding="utf-8")
    info = {"image": "ghcr.io/pocket-id/pocket-id:v3", "digest": digest,
            "version": "v3.1.0", "revision": revision, "major": "3", "source_tag": "v3.1.0"}
    monkeypatch.setattr(watcher, "release_exists", lambda *args: True)
    monkeypatch.setattr(watcher, "upstream_commits", lambda *args: [])
    result = watcher.prepare_update(
        config_path, changelog_path, state_path, info,
        "pocket-id/pocket-id", "seb5594/Home-Assistant-Pocket-ID-App",
        today=dt.date(2026, 12, 14),
    )
    assert result["new_version"] == "3.1.0-20261214"
    assert yaml.safe_load(config_path.read_text())["version"] == "3.1.0-20261214"
    assert "ARG BUILD_VERSION=3.1.0-20261214" in dockerfile.read_text()
