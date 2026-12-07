"""Fail-safe migration, update, rootless runtime, and branding scenarios."""

import datetime as dt
from contextlib import closing
import importlib.util
import io
import json
import os
import shlex
import sqlite3
import subprocess
import tarfile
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


def make_db(path: Path, username: str = "sebastian") -> bytes:
    with closing(sqlite3.connect(path)) as database:
        database.execute("DROP TABLE IF EXISTS users")
        database.execute("CREATE TABLE users (id TEXT PRIMARY KEY, username TEXT)")
        database.execute("INSERT INTO users VALUES ('u1', ?)", (username,))
        database.commit()
    return path.read_bytes()


def tar_add_bytes(archive: tarfile.TarFile, name: str, payload: bytes, kind=tarfile.REGTYPE):
    member = tarfile.TarInfo(name)
    member.size = len(payload)
    member.type = kind
    archive.addfile(member, io.BytesIO(payload) if kind == tarfile.REGTYPE else None)


def make_supervisor_backup(tmp_path: Path, files: dict[str, bytes] | None = None,
                           password: str | None = None, slug: str = "pocket-id") -> Path:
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
    build = yaml.safe_load((APP / "build.yaml").read_text(encoding="utf-8"))
    expected = {"amd64", "aarch64", "armv7", "armhf", "i386"}
    assert config["stage"] == "experimental"
    assert config["version"] == "3.0.0-dev.20261207.2"
    assert config["image"] == "ghcr.io/seb5594/hass-pocket-id-app"
    assert config["options"]["auto_migrate_from_v2"] is True
    assert set(config["arch"]) == expected
    assert set(build["build_from"]) == expected
    assert set(config["options"]) == set(config["schema"])
    for language in ("en", "de"):
        translations = yaml.safe_load((APP / "translations" / f"{language}.yaml").read_text(encoding="utf-8"))
        assert set(config["options"]) == set(translations["configuration"])
        assert all(entry["name"].startswith("[") for entry in translations["configuration"].values())
        assert "1..N" not in translations["configuration"]["custom_env_vars"]["name"]
    assert config["schema"]["geolite_db_url"] == "str?"
    for filename in ("logo.png", "icon.png"):
        data = (APP / filename).read_bytes()
        assert data.startswith(b"\x89PNG\r\n\x1a\n")
        assert data[16:24] == (512).to_bytes(4, "big") * 2
    dockerfile = (APP / "Dockerfile").read_text(encoding="utf-8")
    assert "ghcr.io/seb5594/home-assistant-base:3.24" in dockerfile
    assert "TARGETARCH" in dockerfile and "TARGETVARIANT" in dockerfile
    assert "UPSTREAM_IMAGE_DIGEST" in dockerfile
    assert "distroless" not in dockerfile.lower()
    assert not (ROOT / "github").exists()


def test_managed_ci_and_daily_watcher_are_wired_to_hass_workflows():
    ci = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    watcher_workflow = (ROOT / ".github" / "workflows" / "watch-upstream.yaml").read_text(encoding="utf-8")
    assert "./.engine/.actions/project" in ci
    assert "schedule:" in watcher_workflow and "cron:" in watcher_workflow
    assert "ghcr.io/pocket-id/pocket-id:v3" in watcher_workflow
    assert "event-name: push" in watcher_workflow and "ref: refs/heads/main" in watcher_workflow
    assert "release-target-sha:" in watcher_workflow
    assert "[skip ci]" in watcher_workflow
    assert "git push origin HEAD:main" in watcher_workflow
    project = json.loads((ROOT / "project.json").read_text(encoding="utf-8"))
    assert project["experimental_branch"] == "main"


def test_daily_semver_uses_berlin_day_and_second_build_suffix():
    today, next_day = dt.date(2026, 12, 7), dt.date(2026, 12, 8)
    first = watcher.compute_next_version("3.0.0-dev.20261206.4", today)
    assert first == "3.0.0-dev.20261207"
    assert watcher.compute_next_version(first, today) == "3.0.0-dev.20261207.1"
    assert watcher.compute_next_version("3.0.0-dev.20261207.1", today) == "3.0.0-dev.20261207.2"
    assert watcher.compute_next_version("3.0.0-dev.20261207.2", next_day) == "3.0.0-dev.20261208"
    utc = dt.datetime(2026, 12, 7, 23, 30, tzinfo=dt.timezone.utc)
    assert watcher.berlin_date(utc) == next_day


def test_changelog_summarizes_source_commits_and_replaces_same_version(tmp_path: Path):
    commits = [{"sha": "a" * 40, "html_url": "https://github.com/pocket-id/pocket-id/commit/" + "a" * 40,
                "commit": {"message": "fix: keep existing sessions\n\nDetails", "author": {"name": "A. Dev"}},
                "author": {"login": "adev"}}]
    entry = watcher.format_changelog_entry("3.0.0-dev.20261207", commits, "sha256:" + "f" * 64,
                                           "ghcr.io/pocket-id/pocket-id:next", "v2.19.2-next", "a" * 40)
    path = tmp_path / "CHANGELOG.md"
    path.write_text("# Changelog\n\n## 3.0.0-dev.20261207 (old)\n- Old entry\n\n## older\n", encoding="utf-8")
    watcher.prepend_changelog(path, entry)
    updated = path.read_text(encoding="utf-8")
    assert updated.count("## 3.0.0-dev.20261207") == 1
    assert "fix: keep existing sessions" in updated and "## older" in updated
    assert "@adev" in updated


def test_environment_renderer_covers_upstream_options_and_shell_quoting():
    config = yaml.safe_load((APP / "config.yaml").read_text(encoding="utf-8"))
    options = {name: "value" for name in render_env.OPTION_TO_ENV}
    options["geolite_db_url"] = "https://geo.example/db?license=%s"
    for alias in render_env.FILE_SECRET_ALIASES:
        options.pop(alias.lower(), None)
    options.update({"puid": 1001, "pgid": 1002, "analytics_disabled": False,
                    "accept_sqlite_storage_warning": True,
                    "custom_env_vars": [{"name": "UPSTREAM_FUTURE_SETTING", "value": "a'; touch /tmp/never"}]})
    env = render_env.build_env_dict(options, "/config/pocket-id", "/config/pocket-id/.encryption_key")
    mapped = {env_name for name, env_name in render_env.OPTION_TO_ENV.items() if name in options}
    assert mapped <= set(env)
    assert env["DB_CONNECTION_STRING"] == "value"
    assert env["PUID"] == "1001" and env["PGID"] == "1002"
    assert env["ANALYTICS_DISABLED"] == "false"
    assert env["DISMISS_SQLITE_STORAGE_WARNING"] == "i accept the risks"
    assert env["UPSTREAM_FUTURE_SETTING"] == "a'; touch /tmp/never"
    line = "UPSTREAM_FUTURE_SETTING=" + shlex.quote(env["UPSTREAM_FUTURE_SETTING"])
    assert shlex.split(line) == ["UPSTREAM_FUTURE_SETTING=a'; touch /tmp/never"]


def test_optional_geolite_url_empty_default_is_saveable_and_invalid_urls_fail_closed():
    config = yaml.safe_load((APP / "config.yaml").read_text(encoding="utf-8"))
    options = config["options"]
    assert options["geolite_db_url"] == ""
    assert "GEOLITE_DB_URL" not in render_env.build_env_dict(options, "/config/pocket-id")
    with pytest.raises(ValueError, match="GEOLITE_DB_URL must be an HTTP or HTTPS URL"):
        render_env.build_env_dict({**options, "geolite_db_url": "not a URL"}, "/config/pocket-id")
    valid = render_env.build_env_dict(
        {**options, "geolite_db_url": "https://geo.example/db?license=%s"}, "/config/pocket-id"
    )
    assert valid["GEOLITE_DB_URL"] == "https://geo.example/db?license=%s"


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
        render_env.build_env_dict({"tls_cert": "inline cert", "tls_cert_file": "/ssl/cert.pem"}, "/config/pocket-id")


def test_encrypted_supervisor_backup_migrates_database_uploads_key_and_keeps_source(tmp_path: Path):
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


def test_legacy_migration_blocks_older_upstream_and_allows_explicit_override(tmp_path: Path):
    data = tmp_path / "pocket-id"
    data.mkdir()
    (data / ".migration-source.json").write_text(json.dumps({"source_addon_version": "v2.19.3"}))
    with pytest.raises(migration.MigrationError, match="newer than this upstream build"):
        migration.ensure_compatible_upgrade(data, "v2.19.2-next")
    migration.ensure_compatible_upgrade(data, "v3.0.0-rc.1")
    migration.ensure_compatible_upgrade(data, "v2.19.2-next", allow_downgrade=True)
    with pytest.raises(migration.MigrationError, match="Cannot safely compare"):
        migration.ensure_compatible_upgrade(data, "unknown")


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
    assert "Support my work ☕🍺" in component.read_text(encoding="utf-8")
    layout.write_text("<script>changed</script>\n{@render children()}\n", encoding="utf-8")
    failed = subprocess.run(["node", str(patcher), str(layout), str(footer), str(component)],
                            check=False, capture_output=True, text=True)
    assert failed.returncode != 0


def test_rootless_bootstrap_and_service_order_are_explicit_and_fail_safe():
    bootstrap = (SCRIPTS / "pocket-id-bootstrap.sh").read_text(encoding="utf-8")
    service = (APP / "rootfs" / "etc" / "s6-overlay" / "s6-rc.d" / "pocket-id" / "run").read_text(encoding="utf-8")
    proxy = (APP / "rootfs" / "etc" / "s6-overlay" / "s6-rc.d" / "pocket-id-proxy" / "run").read_text(encoding="utf-8")
    dollar = chr(36)
    assert 'DATA_DIR="' + dollar + '{CONFIG_DIR}/pocket-id"' in bootstrap
    assert "PUID and PGID must be non-root numeric IDs" in bootstrap
    assert "pocket-id-migrate.py" in bootstrap and "pocket-id-snapshot.py" in bootstrap
    assert bootstrap.index("pocket-id-migrate.py") < bootstrap.index('mkdir -p "' + dollar + '{DATA_DIR}"')
    assert bootstrap.index("pocket-id-snapshot.py") < bootstrap.index("printf")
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
    config_path.write_text("name: Pocket ID\nslug: pocket-id\nversion: 3.0.0-dev.20261207\nstage: experimental\n", encoding="utf-8")
    build_path = config_path.parent / "build.yaml"
    build_path.write_text("build_from:\n  amd64: example/base:3.24\nargs:\n  UPSTREAM_TAG: next\n", encoding="utf-8")
    dockerfile = config_path.parent / "Dockerfile"
    dockerfile.write_text("ARG UPSTREAM_TAG=next\nARG UPSTREAM_REF=main\nARG UPSTREAM_VERSION=unknown\nARG UPSTREAM_IMAGE_DIGEST=unknown\n", encoding="utf-8")
    changelog_path = config_path.parent / "CHANGELOG.md"
    changelog_path.write_text("# Changelog\n", encoding="utf-8")
    state_path = tmp_path / ".github" / "upstream_state.json"
    sha, digest = "a" * 40, "sha256:" + "b" * 64
    info = {"image": "ghcr.io/pocket-id/pocket-id:next", "digest": digest,
            "version": "v2.19.2-next", "revision": sha, "major": "2"}
    releases = iter([False, False, True])
    monkeypatch.setattr(watcher, "release_exists", lambda *args: next(releases))
    monkeypatch.setattr(watcher, "upstream_commits", lambda *args: [{
        "sha": sha, "commit": {"message": "fix: upstream change", "author": {"name": "Dev"}},
        "author": {"login": "dev"},
    }])
    first = watcher.prepare_update(config_path, build_path, changelog_path, state_path, info,
                                   "pocket-id/pocket-id", "seb5594/Home-Assistant-Pocket-ID-App",
                                   today=dt.date(2026, 12, 7))
    assert first == {"changed": "true", "needs_build": "true", "new_version": "3.0.0-dev.20261207"}
    assert yaml.safe_load(config_path.read_text())["version"] == first["new_version"]
    assert yaml.safe_load(build_path.read_text())["args"]["UPSTREAM_REF"] == sha
    assert f"ARG UPSTREAM_REF={sha}" in dockerfile.read_text()
    assert "fix: upstream change" in changelog_path.read_text()
    retry = watcher.prepare_update(config_path, build_path, changelog_path, state_path, info,
                                   "pocket-id/pocket-id", "seb5594/Home-Assistant-Pocket-ID-App")
    assert retry == {"changed": "false", "needs_build": "true", "new_version": first["new_version"]}
    released = watcher.prepare_update(config_path, build_path, changelog_path, state_path,
                                      {**info, "revision": "c" * 40, "digest": "sha256:" + "d" * 64},
                                      "pocket-id/pocket-id", "seb5594/Home-Assistant-Pocket-ID-App",
                                      today=dt.date(2026, 12, 7))
    assert released["new_version"] == "3.0.0-dev.20261207.1"
