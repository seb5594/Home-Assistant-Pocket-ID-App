#!/usr/bin/env python3
"""Safely repair the exact Pocket ID v3.10 -> v3.11 SQLite schema handover."""

import argparse
from contextlib import closing
import json
import sqlite3
import subprocess
import sys
from pathlib import Path


BASELINE_VERSION = 20261114130000
MIGRATION_FILE = Path("/usr/local/share/pocket-id/migrations/20261114125995_rename_oidc_clients_to_clients.sqlite.sql")
OLD_TABLES = {
    "oidc_clients",
    "oidc_clients_allowed_user_groups",
    "oidc_clients_allowed_apis",
    "oidc_clients_allowed_api_permissions",
    "user_authorized_oidc_clients",
    "oidc_claim_mapping_policies",
    "oidc_custom_scopes",
}
OLD_TO_NEW_TABLES = {
    "oidc_clients": "clients",
    "oidc_clients_allowed_user_groups": "clients_allowed_user_groups",
    "oidc_clients_allowed_apis": "clients_allowed_apis",
    "oidc_clients_allowed_api_permissions": "clients_allowed_api_permissions",
    "user_authorized_oidc_clients": "user_authorized_clients",
    "oidc_claim_mapping_policies": "claim_mapping_policies",
    "oidc_custom_scopes": "custom_scopes",
}
NEW_TABLES = {
    "clients",
    "clients_allowed_user_groups",
    "clients_allowed_apis",
    "clients_allowed_api_permissions",
    "user_authorized_clients",
    "claim_mapping_policies",
    "custom_scopes",
}
OLD_INDEXES = {"idx_oidc_clients_allowed_apis_api_id", "idx_oidc_claim_mapping_policies_default"}
NEW_INDEXES = {"idx_clients_allowed_apis_api_id", "idx_claim_mapping_policies_default"}
RENAME_COLUMNS = {
    "clients_allowed_user_groups": ("oidc_client_id", "client_id"),
    "clients_allowed_apis": ("oidc_client_id", "client_id"),
    "clients_allowed_api_permissions": ("oidc_client_id", "client_id"),
    "scim_service_providers": ("oidc_client_id", "client_id"),
}


class SchemaRepairError(RuntimeError):
    """The database does not match the known repairable layout."""


def log(message: str) -> None:
    print(f"[schema-repair] {message}", file=sys.stderr, flush=True)


def object_names(db: sqlite3.Connection, object_type: str) -> set[str]:
    return {row[0] for row in db.execute(
        "SELECT name FROM sqlite_master WHERE type = ? AND name NOT LIKE 'sqlite_%'", (object_type,)
    )}


def table_columns(db: sqlite3.Connection, table: str) -> set[str]:
    quoted = '"' + table.replace('"', '""') + '"'
    return {row[1] for row in db.execute(f"PRAGMA table_info({quoted})")}


def applied_versions(db: sqlite3.Connection) -> set[int]:
    columns = table_columns(db, "goose_db_version")
    if not {"version_id", "is_applied"}.issubset(columns):
        return set()
    return {int(row[0]) for row in db.execute(
        "SELECT version_id FROM goose_db_version WHERE is_applied = 1"
    )}


def migration_source_is_v2(data_dir: Path) -> bool:
    marker = data_dir / ".migration-source.json"
    if not marker.is_file() or marker.is_symlink():
        return False
    try:
        source = json.loads(marker.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    if not isinstance(source, dict):
        return False
    version = str(source.get("source_server_version", "")).strip().lower()
    return version.startswith("v2.")


def repair_candidate(db: sqlite3.Connection, data_dir: Path) -> bool:
    tables = object_names(db, "table")
    if "claim_mapping_policies" in tables:
        log("Required claim_mapping_policies table is present; no compatibility repair is needed.")
        return False

    # Do not infer this legacy state from a missing table alone. It must be an app-imported
    # v2 database handed to goose at exactly the v3.10 baseline, with the full old layout.
    if not migration_source_is_v2(data_dir):
        return False
    if "goose_db_version" not in tables:
        return False
    versions = applied_versions(db)
    indexes = object_names(db, "index")
    old_tables_present = OLD_TABLES.issubset(tables)
    new_tables_present = NEW_TABLES.intersection(tables)
    old_indexes_present = OLD_INDEXES.issubset(indexes)
    new_indexes_present = NEW_INDEXES.intersection(indexes)
    expected_versions = {0, BASELINE_VERSION}
    old_column_tables = {
        "oidc_clients_allowed_user_groups",
        "oidc_clients_allowed_apis",
        "oidc_clients_allowed_api_permissions",
    }
    rename_columns_present = (
        "scim_service_providers" in tables
        and "oidc_client_id" in table_columns(db, "scim_service_providers")
        and all("oidc_client_id" in table_columns(db, table) for table in old_column_tables)
    )

    if (
        versions == expected_versions
        and old_tables_present
        and not new_tables_present
        and old_indexes_present
        and not new_indexes_present
        and rename_columns_present
    ):
        return True

    raise SchemaRepairError(
        "Imported Pocket ID v2 data has a v3 migration marker but does not match the known "
        "v3.10 schema that can be repaired automatically. No database changes were made. "
        "The existing data and snapshots were kept; inspect the app log before restoring anything."
    )


def statements_from_sql(text: str) -> list[str]:
    statements: list[str] = []
    pending = ""
    for line in text.splitlines():
        if line.lstrip().startswith("--"):
            continue
        pending += line + "\n"
        if sqlite3.complete_statement(pending):
            statement = pending.strip()
            if statement:
                statements.append(statement)
            pending = ""
    if pending.strip():
        raise SchemaRepairError("The bundled compatibility migration is incomplete")
    return statements


def verify_repaired_schema(db: sqlite3.Connection, expected_counts: dict[str, int]) -> None:
    tables = object_names(db, "table")
    indexes = object_names(db, "index")
    if not NEW_TABLES.issubset(tables) or OLD_TABLES.intersection(tables):
        raise SchemaRepairError("Post-migration table verification failed")
    if not NEW_INDEXES.issubset(indexes) or OLD_INDEXES.intersection(indexes):
        raise SchemaRepairError("Post-migration index verification failed")
    for table, (old, new) in RENAME_COLUMNS.items():
        columns = table_columns(db, table)
        if old in columns or new not in columns:
            raise SchemaRepairError(f"Post-migration column verification failed for {table}")
    for table, expected in expected_counts.items():
        actual = db.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]
        if actual != expected:
            raise SchemaRepairError(f"Row count changed unexpectedly in {table}")
    fk_errors = list(db.execute("PRAGMA foreign_key_check"))
    if fk_errors:
        raise SchemaRepairError("Foreign-key verification failed after the compatibility migration")
    integrity = db.execute("PRAGMA integrity_check").fetchone()
    if not integrity or integrity[0] != "ok":
        raise SchemaRepairError("SQLite integrity verification failed after the compatibility migration")


def snapshot_before_repair(data_dir: Path) -> None:
    script = Path(__file__).with_name("pocket-id-snapshot.py")
    subprocess.run(
        [sys.executable, str(script), "--data-dir", str(data_dir), "--reason", "schema_repair_v310_to_v311"],
        check=True,
    )


def repair_database(data_dir: Path, create_snapshot=snapshot_before_repair) -> bool:
    database_path = data_dir / "pocket-id.db"
    if not database_path.is_file() or database_path.is_symlink():
        return False
    try:
        with closing(sqlite3.connect(database_path, timeout=30)) as db:
            db.execute("PRAGMA busy_timeout=30000")
            if not repair_candidate(db, data_dir):
                return False
            before_fk_errors = list(db.execute("PRAGMA foreign_key_check"))
            if before_fk_errors:
                raise SchemaRepairError(
                    "SQLite already reports foreign-key errors; refusing to alter the database"
                )
            expected_counts = {
                OLD_TO_NEW_TABLES[table]: int(db.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0])
                for table in OLD_TABLES
            }
            statements = statements_from_sql(MIGRATION_FILE.read_text(encoding="utf-8"))
            create_snapshot(data_dir)
            log("Created a verified pre-repair snapshot; applying the official v3.11 OIDC table rename.")
            db.execute("PRAGMA foreign_keys = OFF")
            db.execute("BEGIN IMMEDIATE")
            try:
                for statement in statements:
                    db.execute(statement)
                verify_repaired_schema(db, expected_counts)
                db.commit()
            except Exception:
                db.rollback()
                raise
            finally:
                db.execute("PRAGMA foreign_keys = ON")
            log("Compatibility migration completed and SQLite integrity checks passed.")
            return True
    except (OSError, sqlite3.Error) as error:
        raise SchemaRepairError(f"Could not apply the verified compatibility migration: {error}") from error


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default="/config/pocket-id")
    args = parser.parse_args()
    try:
        repair_database(Path(args.data_dir))
        return 0
    except (SchemaRepairError, OSError, ValueError, subprocess.CalledProcessError) as error:
        log(f"ERROR: {error}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
