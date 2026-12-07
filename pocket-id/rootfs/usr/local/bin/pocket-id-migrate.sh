#!/command/with-contenv bashio
# ==============================================================================
# Fail-Safe Migration von einschmidt's Pocket ID v2 Add-on zu seb5594 Pocket ID v3
#
# Sucht nach bekannten Speicherorten von einschmidt/app-pocket-id:
# - /addon_configs/*pocket-id* / /app_configs/*pocket-id*
# - /share/pocket-id*
# - /data (falls vorheriges Add-on unter gleichem Slug installiert war)
# Kopiert Datenbank (SQLite Online-Backup / Kopie), Uploads, Keys & GeoLite2
# zerstörungsfrei (Quelle bleibt als Backup erhalten!).
# ==============================================================================
set -euo pipefail

TARGET_DIR="${1:?Target directory required}"
CURRENT_SLUG="${2:-pocket-id}"
MIGRATION_DONE_FLAG="${TARGET_DIR}/.migrated_from_v2"

if [[ -f "${MIGRATION_DONE_FLAG}" ]]; then
    bashio::log.debug "Migration bereits abgeschlossen (${MIGRATION_DONE_FLAG} existiert)."
    exit 0
fi

# Wenn im Zielverzeichnis bereits eine nicht-leere Datenbank existiert, keine Überschreibung!
if [[ -f "${TARGET_DIR}/pocket-id.db" ]] && [[ -s "${TARGET_DIR}/pocket-id.db" ]]; then
    bashio::log.info "Bestehende Pocket ID Datenbank in ${TARGET_DIR} gefunden. Überspringe v2-Migration."
    date -Iseconds > "${MIGRATION_DONE_FLAG}"
    exit 0
fi

bashio::log.info "Prüfe auf bestehende Pocket ID v2 Daten (z.B. einschmidt/app-pocket-id)..."

CANDIDATE_DIRS=()

# Bekannte Verzeichnisse unter /addon_configs, /app_configs und /share durchsuchen
for base in /app_configs /addon_configs /share; do
    if [[ -d "${base}" ]]; then
        while IFS= read -r -d '' dir; do
            # Eigenes Zielverzeichnis ausschließen
            if [[ "$(readlink -f "${dir}")" != "$(readlink -f "${TARGET_DIR}")" ]]; then
                CANDIDATE_DIRS+=("${dir}")
            fi
        done < <(find "${base}" -maxdepth 2 -iname "*pocket*id*" -type d -print0 2>/dev/null || true)
    fi
done

# Zusätzliche Legacy-Unterpfade prüfen (/data/data oder /data/pocket-id.db)
for legacy_path in /data/data /data; do
    if [[ -d "${legacy_path}" ]] && [[ "$(readlink -f "${legacy_path}")" != "$(readlink -f "${TARGET_DIR}")" ]]; then
        CANDIDATE_DIRS+=("${legacy_path}")
    fi
done

SOURCE_DIR=""
for cand in "${CANDIDATE_DIRS[@]}"; do
    if [[ -f "${cand}/pocket-id.db" ]] && [[ -s "${cand}/pocket-id.db" ]]; then
        SOURCE_DIR="${cand}"
        break
    elif [[ -f "${cand}/data/pocket-id.db" ]] && [[ -s "${cand}/data/pocket-id.db" ]]; then
        SOURCE_DIR="${cand}/data"
        break
    fi
done

if [[ -z "${SOURCE_DIR}" ]]; then
    bashio::log.info "Keine frühere Pocket ID v2 Datenbank gefunden. Starte frische v3-Installation."
    exit 0
fi

bashio::log.warning "=================================================================="
bashio::log.warning " Pocket ID v2 Installation erkannt in: ${SOURCE_DIR}"
bashio::log.warning " Starte zerstörungsfreie Fail-Safe Migration nach: ${TARGET_DIR}"
bashio::log.warning "=================================================================="

# 1. Integritätsprüfung der Quell-SQLite-Datenbank
if command -v sqlite3 >/dev/null 2>&1; then
    INTEGRITY="$(sqlite3 "${SOURCE_DIR}/pocket-id.db" "PRAGMA integrity_check;" 2>/dev/null || echo "failed")"
    if [[ "${INTEGRITY}" != "ok" ]]; then
        bashio::log.error "Quell-Datenbank ${SOURCE_DIR}/pocket-id.db hat Integrity-Check nicht bestanden (${INTEGRITY})!"
        bashio::log.error "Migration wird aus Sicherheitsgründen abgebrochen, um Datenverlust zu verhindern."
        exit 1
    fi
    # Konsistentes SQLite Online-Backup erstellen (berücksichtigt auch WAL-Dateien!)
    sqlite3 "${SOURCE_DIR}/pocket-id.db" ".backup '${TARGET_DIR}/pocket-id.db'"
else
    cp -a "${SOURCE_DIR}/pocket-id.db" "${TARGET_DIR}/pocket-id.db"
    [[ -f "${SOURCE_DIR}/pocket-id.db-wal" ]] && cp -a "${SOURCE_DIR}/pocket-id.db-wal" "${TARGET_DIR}/pocket-id.db-wal"
    [[ -f "${SOURCE_DIR}/pocket-id.db-shm" ]] && cp -a "${SOURCE_DIR}/pocket-id.db-shm" "${TARGET_DIR}/pocket-id.db-shm"
fi

# 2. Uploads (Profilbilder, Client-Logos, Custom Logos) migrieren
if [[ -d "${SOURCE_DIR}/uploads" ]]; then
    mkdir -p "${TARGET_DIR}/uploads"
    cp -a "${SOURCE_DIR}/uploads/." "${TARGET_DIR}/uploads/"
    bashio::log.info "Uploads erfolgreich migriert."
fi

# 3. GeoLite2 Datenbank & Keys mitnehmen, falls vorhanden
for extra_file in GeoLite2-City.mmdb .encryption_key encryption_key; do
    if [[ -f "${SOURCE_DIR}/${extra_file}" ]]; then
        cp -a "${SOURCE_DIR}/${extra_file}" "${TARGET_DIR}/${extra_file}"
    fi
done

# 4. Falls einschmidt's v2 options.json in der Nähe liegt und noch kein Encryption-Key gesetzt ist,
#    versuchen wir den bisherigen encryption_key automatisch auszulesen!
PARENT_DIR="$(dirname "${SOURCE_DIR}")"
for opt_file in "${SOURCE_DIR}/options.json" "${PARENT_DIR}/options.json"; do
    if [[ -f "${opt_file}" && ! -f "${TARGET_DIR}/.encryption_key" ]]; then
        LEGACY_KEY="$(jq -r '.encryption_key // empty' "${opt_file}" 2>/dev/null || true)"
        if [[ -n "${LEGACY_KEY}" && "${LEGACY_KEY}" != "null" ]]; then
            printf '%s' "${LEGACY_KEY}" > "${TARGET_DIR}/.encryption_key"
            chmod 0600 "${TARGET_DIR}/.encryption_key"
            bashio::log.info "Legacy encryption_key aus ${opt_file} erfolgreich übernommen!"
            break
        fi
    fi
done

# 5. Sicherheits-Snapshot der migrierten Daten anlegen
/usr/local/bin/pocket-id-snapshot.sh "${TARGET_DIR}" "migrated_from_v2"

{
    echo "migrated_at=$(date -Iseconds)"
    echo "source_dir=${SOURCE_DIR}"
    echo "target_dir=${TARGET_DIR}"
} > "${MIGRATION_DONE_FLAG}"

bashio::log.info "Migration von v2 auf Pocket ID v3 erfolgreich abgeschlossen!"
