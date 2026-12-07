#!/command/with-contenv bashio
# shellcheck shell=bash
set -Eeuo pipefail

CONFIG_DIR="/config"
DATA_DIR="${CONFIG_DIR}/pocket-id"
RUN_DIR="/run/pocket-id"
ENV_FILE="${RUN_DIR}/pocket-id.env"
SECRET_DIR="${RUN_DIR}/secrets"
mkdir -p "${RUN_DIR}" "${CONFIG_DIR}"
if [[ -L "${CONFIG_DIR}" || -L "${DATA_DIR}" ]]; then
    bashio::log.fatal "Pocket ID data path must not be a symlink: ${DATA_DIR}"
    exit 1
fi

PUID="$(bashio::config 'puid' '1000')"
PGID="$(bashio::config 'pgid' '1000')"
for value in "${PUID}" "${PGID}"; do
    if [[ ! "${value}" =~ ^[1-9][0-9]{0,4}$ ]] || (( value > 65535 )); then
        bashio::log.fatal "PUID and PGID must be non-root numeric IDs between 1 and 65535."
        exit 1
    fi
done

# Restore explicitly before migration so this path can never merge data sets.
RESTORE_SNAPSHOT="$(bashio::config 'restore_snapshot' '')"
if [[ -n "${RESTORE_SNAPSHOT}" ]]; then
    python3 /usr/local/bin/pocket-id-restore.py \
        --data-dir "${DATA_DIR}" \
        --selection "${RESTORE_SNAPSHOT}" \
        --marker "${CONFIG_DIR}/.pocket-id-restore-applied"
fi

# Import only on first installation. The mapped /backup is read-only and the importer stages,
# decrypts, validates and atomically installs data without touching the source archive.
if [[ ! -e "${DATA_DIR}" ]] && [[ "$(bashio::config 'auto_migrate_from_v2' 'true')" == "true" ]]; then
    MIGRATION_BACKUP_PASSWORD="$(bashio::config 'migration_backup_password' '')"
    export MIGRATION_BACKUP_PASSWORD
    python3 /usr/local/bin/pocket-id-migrate.py \
        --backup-dir /backup \
        --target "${DATA_DIR}" \
        --selected "$(bashio::config 'migration_backup' '')" \
        --options /data/options.json
    unset MIGRATION_BACKUP_PASSWORD
fi

# The old add-on's reported server version is recorded in migration metadata. Do not start a
# possibly older upstream binary against a newer database unless the operator explicitly opts in.
if [[ -f "${DATA_DIR}/.migration-source.json" ]]; then
    UPSTREAM_VERSION="$(cat /app/upstream-version)"
    ALLOW_DOWNGRADE="$(bashio::config 'allow_downgrade' 'false')"
    COMPATIBILITY_ARGS=()
    [[ "${ALLOW_DOWNGRADE}" == "true" ]] && COMPATIBILITY_ARGS+=(--allow-downgrade)
    python3 /usr/local/bin/pocket-id-migrate.py \
        --check-compatibility \
        --target "${DATA_DIR}" \
        --upstream-version "${UPSTREAM_VERSION}" \
        "${COMPATIBILITY_ARGS[@]}"
fi

mkdir -p "${DATA_DIR}" "${DATA_DIR}/uploads" "${DATA_DIR}/.snapshots" "${RUN_DIR}"

# Pocket ID expects DB_CONNECTION_STRING to name a directory containing pocket-id.db and
# francis.db. Cache content is disposable and stays in /run.
PERSISTED_KEY_FILE="${DATA_DIR}/.encryption_key"
CONFIGURED_KEY="$(bashio::config 'encryption_key' '')"
CONFIGURED_KEY_FILE="$(bashio::config 'encryption_key_file' '')"
if [[ -z "${CONFIGURED_KEY}" && -z "${CONFIGURED_KEY_FILE}" ]]; then
    if [[ ! -s "${PERSISTED_KEY_FILE}" ]]; then
        umask 077
        openssl rand -base64 32 | tr -d '\n' > "${PERSISTED_KEY_FILE}"
        [[ -s "${PERSISTED_KEY_FILE}" ]] || { bashio::log.fatal "Could not create persistent encryption key."; exit 1; }
    fi
    chmod 0600 "${PERSISTED_KEY_FILE}"
fi

# A snapshot is mandatory before a database-changing upgrade. If the check or write fails,
# do not start Pocket ID against a database that has no verified recovery point.
CURRENT_VERSION="$(bashio::addon.version 2>/dev/null || echo '3.0.0-dev.local')"
VERSION_MARKER="${DATA_DIR}/.last_running_version"
PREVIOUS_VERSION=""
if [[ -s "${VERSION_MARKER}" ]]; then
    PREVIOUS_VERSION="$(cat "${VERSION_MARKER}")"
fi
if [[ -n "${PREVIOUS_VERSION}" && "${PREVIOUS_VERSION}" != "${CURRENT_VERSION}" ]]; then
    if [[ -f "${DATA_DIR}/pocket-id.db" || -f "${DATA_DIR}/francis.db" ]]; then
        bashio::log.info "Creating verified snapshot before upgrade ${PREVIOUS_VERSION} -> ${CURRENT_VERSION}."
        python3 /usr/local/bin/pocket-id-snapshot.py --data-dir "${DATA_DIR}" --reason "upgrade_${PREVIOUS_VERSION}_to_${CURRENT_VERSION}"
    fi
elif [[ -z "${PREVIOUS_VERSION}" && ( -f "${DATA_DIR}/pocket-id.db" || -f "${DATA_DIR}/francis.db" ) ]]; then
    python3 /usr/local/bin/pocket-id-snapshot.py --data-dir "${DATA_DIR}" --reason "initial_${CURRENT_VERSION}"
fi

if [[ -L "${SECRET_DIR}" ]]; then
    bashio::log.fatal "Runtime secret directory must not be a symlink."
    exit 1
fi
rm -rf "${SECRET_DIR}"
python3 /usr/local/bin/render_env.py \
    --options /data/options.json \
    --data-dir "${DATA_DIR}" \
    --resolved-key-file "${PERSISTED_KEY_FILE}" \
    --secret-dir "${SECRET_DIR}" \
    --output "${ENV_FILE}"
chmod 0600 "${ENV_FILE}"

GROUP_NAME="$(getent group "${PGID}" | cut -d: -f1 || true)"
if [[ -z "${GROUP_NAME}" ]]; then
    GROUP_NAME="pocketid-${PGID}"
    addgroup -g "${PGID}" "${GROUP_NAME}" >/dev/null
fi
if ! getent passwd "${PUID}" >/dev/null 2>&1; then
    adduser -D -H -u "${PUID}" -G "${GROUP_NAME}" -s /sbin/nologin pocketid >/dev/null
fi

if find "${DATA_DIR}" -type l -print -quit | grep -q .; then
    bashio::log.fatal "Pocket ID data contains a symlink; refusing recursive ownership changes."
    exit 1
fi
chown -R "${PUID}:${PGID}" "${DATA_DIR}" "${SECRET_DIR}"
chmod 0750 "${DATA_DIR}"
find "${SECRET_DIR}" -type f -exec chmod 0400 {} \;
printf '%s' "${CURRENT_VERSION}" > "${VERSION_MARKER}"
chmod 0640 "${VERSION_MARKER}"
bashio::log.info "Pocket ID data prepared at ${DATA_DIR}; runtime user is ${PUID}:${PGID}."
