#!/command/with-contenv bashio
# ==============================================================================
# Fail-Safe Bootstrap, Pfad-Erkennung, v2->v3 Migration & Pre-Upgrade Snapshot
# ==============================================================================
set -euo pipefail

mkdir -p /run/pocket-id

# 1. Add-on Slug & Konfigurationspfad dynamisch auflösen
#    Neuere HA Supervisor Versionen nutzen /app_configs/<SLUG>,
#    ältere nutzen /addon_configs/<SLUG> oder /config (mapped addon_config).
ADDON_SLUG="$(bashio::addon.slug 2>/dev/null || echo 'pocket-id')"
SHORT_SLUG="${ADDON_SLUG#*_}"

resolve_data_dir() {
    # Wenn Supervisor /config direkt als addon_config mountet (Standard bei map: addon_config)
    if [[ -d "/config" ]] && mountpoint -q "/config" 2>/dev/null; then
        echo "/config"
        return 0
    fi
    # Neuere Supervisor-Struktur: /app_configs/<slug>
    if [[ -d "/app_configs/${ADDON_SLUG}" ]]; then
        echo "/app_configs/${ADDON_SLUG}"
        return 0
    fi
    if [[ -d "/app_configs/${SHORT_SLUG}" ]]; then
        echo "/app_configs/${SHORT_SLUG}"
        return 0
    fi
    # Klassische Supervisor-Struktur: /addon_configs/<slug>
    if [[ -d "/addon_configs/${ADDON_SLUG}" ]]; then
        echo "/addon_configs/${ADDON_SLUG}"
        return 0
    fi
    if [[ -d "/addon_configs/${SHORT_SLUG}" ]]; then
        echo "/addon_configs/${SHORT_SLUG}"
        return 0
    fi
    # Fallback auf /config oder /data
    if [[ -d "/config" ]]; then
        echo "/config"
        return 0
    fi
    echo "/data"
}

DATA_DIR="$(resolve_data_dir)"
mkdir -p "${DATA_DIR}" "${DATA_DIR}/uploads" "${DATA_DIR}/.snapshots"

bashio::log.info "Aufgelöstes Konfigurations- & Datenverzeichnis: ${DATA_DIR} (Slug: ${ADDON_SLUG})"

# Symlink /app/data -> ${DATA_DIR}, damit alle relativen Pfade (data/pocket-id.db, data/uploads)
# nahtlos im persistenten Add-on Konfigurationsordner landen!
if [[ -L /app/data ]]; then
    rm -f /app/data
elif [[ -d /app/data ]]; then
    rm -rf /app/data
fi
ln -s "${DATA_DIR}" /app/data

# 2. Dynamische Migration von einschmidt's Pocket ID v2 Add-on (oder anderen v2-Installationen)
AUTO_MIGRATE="$(bashio::config 'auto_migrate_from_v2' 'true')"
if [[ "${AUTO_MIGRATE}" == "true" ]]; then
    /usr/local/bin/pocket-id-migrate.sh "${DATA_DIR}" "${ADDON_SLUG}"
fi

# 3. Fail-Safe Pre-Upgrade Snapshot bei Versionswechsel (z.B. täglicher next-Build)
CURRENT_VERSION="$(bashio::addon.version 2>/dev/null || echo '3-dev-local')"
VERSION_MARKER="${DATA_DIR}/.last_running_version"
PREV_VERSION=""
if [[ -f "${VERSION_MARKER}" ]]; then
    PREV_VERSION="$(cat "${VERSION_MARKER}" 2>/dev/null || true)"
fi

if [[ -n "${PREV_VERSION}" && "${PREV_VERSION}" != "${CURRENT_VERSION}" ]]; then
    bashio::log.info "Versionswechsel erkannt (${PREV_VERSION} -> ${CURRENT_VERSION}). Erstelle Fail-Safe Snapshot..."
    /usr/local/bin/pocket-id-snapshot.sh "${DATA_DIR}" "upgrade_${PREV_VERSION}_to_${CURRENT_VERSION}"
elif [[ ! -f "${VERSION_MARKER}" && -f "${DATA_DIR}/pocket-id.db" ]]; then
    bashio::log.info "Bestehende Datenbank ohne Versionsmarker erkannt. Erstelle Sicherheits-Snapshot..."
    /usr/local/bin/pocket-id-snapshot.sh "${DATA_DIR}" "initial_${CURRENT_VERSION}"
fi

# 4. Encryption Key Fail-Safe sicherstellen (niemals ohne Key starten!)
ENCRYPTION_KEY_VAL="$(bashio::config 'encryption_key' '')"
ENCRYPTION_KEY_FILE_VAL="$(bashio::config 'encryption_key_file' '')"
PERSISTED_KEY_FILE="${DATA_DIR}/.encryption_key"

if [[ -z "${ENCRYPTION_KEY_VAL}" && -z "${ENCRYPTION_KEY_FILE_VAL}" ]]; then
    if [[ -f "${PERSISTED_KEY_FILE}" && -s "${PERSISTED_KEY_FILE}" ]]; then
        bashio::log.info "Verwende automatisch generierten Encryption-Key aus ${PERSISTED_KEY_FILE}."
        ENCRYPTION_KEY_FILE_VAL="${PERSISTED_KEY_FILE}"
    else
        bashio::log.warning "Kein encryption_key konfiguriert! Generiere kryptographisch sicheren 32-Byte Schlüssel..."
        GENERATED_KEY="$(openssl rand -base64 32 | tr -d '\n')"
        printf '%s' "${GENERATED_KEY}" > "${PERSISTED_KEY_FILE}"
        chmod 0600 "${PERSISTED_KEY_FILE}"
        ENCRYPTION_KEY_FILE_VAL="${PERSISTED_KEY_FILE}"
        bashio::log.info "Neuer Encryption-Key sicher gespeichert unter ${PERSISTED_KEY_FILE}."
    fi
fi

# 5. Alle Optionen + Custom Env Vars nach /run/pocket-id/pocket-id.env exportieren
python3 /usr/local/bin/render_env.py \
    --options "/data/options.json" \
    --data-dir "${DATA_DIR}" \
    --resolved-key-file "${ENCRYPTION_KEY_FILE_VAL}" \
    --output "/run/pocket-id/pocket-id.env"

chmod 0600 /run/pocket-id/pocket-id.env

# 6. Rootless Benutzer & Gruppen (PUID / PGID) konfigurieren & Permissions setzen
PUID="$(bashio::config 'puid' '1000')"
PGID="$(bashio::config 'pgid' '1000')"

if [[ "${PUID}" -ne 0 ]]; then
    if ! getent group "${PGID}" >/dev/null 2>&1; then
        addgroup -g "${PGID}" pocketid >/dev/null 2>&1 || groupadd -g "${PGID}" pocketid
    fi
    GROUP_NAME="$(getent group "${PGID}" | cut -d: -f1)"

    if ! getent passwd "${PUID}" >/dev/null 2>&1; then
        adduser -D -H -u "${PUID}" -G "${GROUP_NAME}" -s /sbin/nologin pocketid >/dev/null 2>&1 || \
            useradd -M -u "${PUID}" -g "${PGID}" -s /sbin/nologin pocketid
    fi

    bashio::log.info "Setze Dateiberechtigungen auf ${PUID}:${PGID} für ${DATA_DIR}..."
    chown -R "${PUID}:${PGID}" "${DATA_DIR}" /run/pocket-id /var/log/pocket-id
    chmod 0750 "${DATA_DIR}"
    [[ -f "${PERSISTED_KEY_FILE}" ]] && chown "${PUID}:${PGID}" "${PERSISTED_KEY_FILE}" && chmod 0600 "${PERSISTED_KEY_FILE}"
fi

# Versionsmarker aktualisieren
printf '%s' "${CURRENT_VERSION}" > "${VERSION_MARKER}"
