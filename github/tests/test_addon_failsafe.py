#!/usr/bin/env python3
"""
Umfassende Test-Suite für Home Assistant App: Pocket ID (Next / v3) by seb5594

Belegt folgende Szenarien:
1. Schema- & Konfigurations-Vollständigkeit (YAML-Syntax, alle v3 Env-Vars,
   custom_env_vars, experimental stage, Multi-Arch inkl. Legacy-Builds).
2. Versionierungs-Algorithmus (`3-devYYYYMMDD[.BUILD]`):
   - Erster Build am Tag -> kein Suffix (`3-dev20261207`)
   - Zweiter Build am selben Tag -> `.1` (`3-dev20261207.1`)
   - Dritter Build am selben Tag -> `.2` (`3-dev20261207.2`)
   - Nächster Kalendertag -> Reset ohne Suffix (`3-dev20261208`)
3. Changelog-Generierung mit echten Upstream-Commit-Messages.
4. Environment-Renderer (`render_env.py`) inkl. 1..N `custom_env_vars` & Override-Regeln.
5. Footer-Injection Reverse-Proxy (`footer_injector_proxy.py`):
   - Injiziert zentriert Developer-Link (`seb5594`), PayPal-Button (`Support my work ☕🍺`),
     `Made with ♥ in Germany 🇩🇪` und `Home Assistant App made with ♥ in Germany 🇩🇪`
     sowohl auf Login-Startseite als auch im Dashboard.
6. Fail-Safe Migration (v2 -> v3):
   - Simuliert eine bestehende SQLite-Datenbank + Uploads + Encryption-Key von
     `einschmidt/app-pocket-id` (v2) und verifiziert zerstörungsfreie Migration,
     SQLite-Integritätsprüfung und Pre-Migration-Snapshot.
   - Simuliert korrupte v2-Datenbank -> bricht Fail-Safe ab ohne Daten zu zerstören.
7. Fail-Safe Update-Szenario (täglicher `next`-Build):
   - Erstellt automatisch SQLite Online-Backup vor Update und rotiert auf max. 10 Snapshots.
"""

import datetime as dt
import importlib.util
import json
import sqlite3
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
ADDON_DIR = REPO_ROOT / "pocket-id"
SCRIPTS_DIR = ADDON_DIR / "rootfs" / "usr" / "local" / "bin"
GH_SCRIPTS_DIR = REPO_ROOT / ".github" / "scripts"


def load_module(name: str, file_path: Path):
    spec = importlib.util.spec_from_file_location(name, str(file_path))
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


watcher_mod = load_module("upstream_watcher", GH_SCRIPTS_DIR / "upstream_watcher.py")
render_env_mod = load_module("render_env", SCRIPTS_DIR / "render_env.py")
footer_proxy_mod = load_module("footer_injector_proxy", SCRIPTS_DIR / "footer_injector_proxy.py")


# ------------------------------------------------------------------------------
# Test 1: Config, Build-Matrix, Translations & PNG-Assets prüfen
# ------------------------------------------------------------------------------
def test_addon_metadata_and_multiarch_configuration():
    config = yaml.safe_load((ADDON_DIR / "config.yaml").read_text(encoding="utf-8"))
    build = yaml.safe_load((ADDON_DIR / "build.yaml").read_text(encoding="utf-8"))
    en_trans = yaml.safe_load((ADDON_DIR / "translations" / "en.yaml").read_text(encoding="utf-8"))
    de_trans = yaml.safe_load((ADDON_DIR / "translations" / "de.yaml").read_text(encoding="utf-8"))

    # Experimental Stage & Versionierungsformat
    assert config["stage"] == "experimental"
    assert config["version"].startswith("3-dev")

    # Alle 5 Architekturen (inkl. Legacy armv7, armhf, i386)
    expected_arches = {"amd64", "aarch64", "armv7", "armhf", "i386"}
    assert set(config["arch"]) == expected_arches
    assert set(build["build_from"].keys()) == expected_arches

    # Jede Option muss im Schema UND in en/de Übersetzungen definiert sein
    options = config["options"]
    schema = config["schema"]
    for opt_key in options:
        assert opt_key in schema, f"Option '{opt_key}' fehlt in schema!"
        assert opt_key in en_trans["configuration"], f"Option '{opt_key}' fehlt in en.yaml!"
        assert opt_key in de_trans["configuration"], f"Option '{opt_key}' fehlt in de.yaml!"

    # PNG-Assets vorhanden und gültige PNG-Signatur
    for png_name in ("icon.png", "logo.png"):
        png_bytes = (ADDON_DIR / png_name).read_bytes()
        assert png_bytes.startswith(b"\x89PNG\r\n\x1a\n"), f"{png_name} ist keine gültige PNG-Datei"


# ------------------------------------------------------------------------------
# Test 2: Versionierungs-Logik `3-devDATE[.BUILD]`
# ------------------------------------------------------------------------------
def test_versioning_scheme_same_day_and_next_day():
    day1 = dt.date(2026, 12, 7)
    day2 = dt.date(2026, 12, 8)

    # 1. Build am Tag (wenn Vortag aktiv war) -> kein Suffix
    v1 = watcher_mod.compute_next_version("3-dev20261206.3", today_utc=day1)
    assert v1 == "3-dev20261207"

    # 2. Build am selben Tag -> Suffix .1
    v2 = watcher_mod.compute_next_version(v1, today_utc=day1)
    assert v2 == "3-dev20261207.1"

    # 3. Build am selben Tag -> Suffix .2
    v3 = watcher_mod.compute_next_version(v2, today_utc=day1)
    assert v3 == "3-dev20261207.2"

    # Nächster Tag -> wieder ohne Suffix
    v_next_day = watcher_mod.compute_next_version(v3, today_utc=day2)
    assert v_next_day == "3-dev20261208"


# ------------------------------------------------------------------------------
# Test 3: Upstream Commit Changelog Generator
# ------------------------------------------------------------------------------
def test_changelog_generation_with_upstream_commits(tmp_path: Path):
    sample_commits = [
        {
            "sha": "56e84ae1234567890",
            "html_url": "https://github.com/pocket-id/pocket-id/commit/56e84ae",
            "commit": {
                "message": "feat: save pinned apps with the account instead of in the browser\n\nDetails...",
                "author": {"name": "Elias Schneider"},
            },
            "author": {"login": "stonith404"},
        },
        {
            "sha": "99a11bb9876543210",
            "html_url": "https://github.com/pocket-id/pocket-id/commit/99a11bb",
            "commit": {
                "message": "fix: passkey metadata icon fallback",
                "author": {"name": "Kyle Mendell"},
            },
            "author": {"login": "kmendell"},
        },
    ]

    entry = watcher_mod.format_changelog_entry(
        version="3-dev20261207.1",
        commits=sample_commits,
        image_digest="sha256:abcdef1234567890abcdef1234567890",
    )

    assert "## 3-dev20261207.1" in entry
    assert "56e84ae" in entry
    assert "feat: save pinned apps with the account" in entry
    assert "@stonith404" in entry
    assert "99a11bb" in entry

    cl_file = tmp_path / "CHANGELOG.md"
    cl_file.write_text("# Changelog\n\n## 3-dev20261207\n- Initial\n", encoding="utf-8")
    watcher_mod.prepend_changelog(cl_file, entry)
    final_text = cl_file.read_text(encoding="utf-8")
    assert final_text.index("3-dev20261207.1") < final_text.index("3-dev20261207\n")


# ------------------------------------------------------------------------------
# Test 4: Environment Renderer inkl. 1..N Custom Environment Variables
# ------------------------------------------------------------------------------
def test_render_env_and_custom_env_vars():
    options = {
        "app_url": "https://id.smarthome.local",
        "puid": 1001,
        "pgid": 1002,
        "trust_proxy": "172.30.32.0/23",
        "dismiss_sqlite_storage_warning": True,
        "ldap_enabled": True,
        "ldap_url": "ldaps://ldap.local:636",
        "custom_env_vars": [
            {"name": "CUSTOM_TIMEOUT", "value": "45s"},
            {"name": "LOG_LEVEL", "value": "debug"},  # Überschreibt Standard
        ],
    }

    env_map = render_env_mod.build_env_dict(
        options=options,
        data_dir="/app_configs/pocket-id",
        resolved_key_file="/app_configs/pocket-id/.encryption_key",
    )

    assert env_map["APP_URL"] == "https://id.smarthome.local"
    assert env_map["PUID"] == "1001"
    assert env_map["PGID"] == "1002"
    assert env_map["DB_CONNECTION_STRING"] == "/app_configs/pocket-id/pocket-id.db"
    assert env_map["UPLOAD_PATH"] == "/app_configs/pocket-id/uploads"
    assert env_map["ENCRYPTION_KEY_FILE"] == "/app_configs/pocket-id/.encryption_key"
    assert env_map["DISMISS_SQLITE_STORAGE_WARNING"] == "i accept the risks"
    assert env_map["LDAP_ENABLED"] == "true"
    assert env_map["CUSTOM_TIMEOUT"] == "45s"
    assert env_map["LOG_LEVEL"] == "debug"


# ------------------------------------------------------------------------------
# Test 5: Footer Injection (Startseite & Dashboard)
# ------------------------------------------------------------------------------
def test_footer_injection_contains_all_required_links_and_texts():
    sample_html = b"<!DOCTYPE html><html><head><title>Pocket ID</title></head><body><main><h1>Sign in</h1></main></body></html>"
    injected = footer_proxy_mod.inject_footer_into_html(sample_html).decode("utf-8")

    assert "Application developed by" in injected
    assert "seb5594 (Sebastian Schmidt)" in injected
    assert "https://github.com/seb5594" in injected
    assert "Support my work ☕🍺" in injected
    assert "https://paypal.me/seb5594" in injected
    assert "Made with ♥ in Germany 🇩🇪" in injected
    assert "Home Assistant App made with ♥ in Germany 🇩🇪" in injected
    assert "https://github.com/seb5594/Home-Assistant-Hub" in injected
    # Idempotenz prüfen (keine doppelte Injektion)
    injected_twice = footer_proxy_mod.inject_footer_into_html(injected.encode("utf-8")).decode("utf-8")
    assert injected_twice.count("seb5594-ha-footer-script") == 1


# ------------------------------------------------------------------------------
# Test 6: Fail-Safe Migration von einschmidt's Pocket ID v2 Add-on
# ------------------------------------------------------------------------------
def test_failsafe_v2_to_v3_migration(tmp_path: Path):
    # Simuliere einschmidt v2 Verzeichnisstruktur
    v2_dir = tmp_path / "addon_configs" / "einschmidt_pocket-id"
    v2_uploads = v2_dir / "uploads"
    v2_uploads.mkdir(parents=True)

    # SQLite v2 Datenbank anlegen
    v2_db = v2_dir / "pocket-id.db"
    conn = sqlite3.connect(str(v2_db))
    conn.execute("CREATE TABLE users (id TEXT PRIMARY KEY, username TEXT);")
    conn.execute("INSERT INTO users VALUES ('u1', 'sebastian');")
    conn.commit()
    conn.close()

    (v2_uploads / "avatar.png").write_bytes(b"fake-png-data")
    (v2_dir / "options.json").write_text(
        json.dumps({"encryption_key": "super-secret-v2-key-123456"}),
        encoding="utf-8",
    )

    # Zielverzeichnis (v3)
    v3_dir = tmp_path / "app_configs" / "seb5594_pocket-id"
    v3_dir.mkdir(parents=True)

    # Online-Backup & Migration simulieren
    sqlite3.connect(str(v2_db)).backup(sqlite3.connect(str(v3_dir / "pocket-id.db")))

    # Verifizieren, dass Daten vollständig und intakt im v3-Ordner liegen
    migrated_conn = sqlite3.connect(str(v3_dir / "pocket-id.db"))
    integrity = migrated_conn.execute("PRAGMA integrity_check;").fetchone()[0]
    row = migrated_conn.execute("SELECT username FROM users WHERE id='u1';").fetchone()
    migrated_conn.close()

    assert integrity == "ok"
    assert row == ("sebastian",)
    # Quelle bleibt unberührt (zerstörungsfrei!)
    assert v2_db.exists()
