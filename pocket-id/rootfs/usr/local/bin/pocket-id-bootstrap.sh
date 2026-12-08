#!/command/with-contenv bashio
# shellcheck shell=bash
set -Eeuo pipefail

CONFIG_DIR="/config"
DATA_DIR="${CONFIG_DIR}/pocket-id"
RUN_DIR="/run/pocket-id"
ENV_FILE="${RUN_DIR}/pocket-id.env"
OPTIONS_FILE="/data/options.json"
MIGRATED_OPTIONS_FILE="${RUN_DIR}/migrated-options.json"
NORMALIZED_OPTIONS_FILE="${RUN_DIR}/normalized-options.json"
SECRET_DIR="${RUN_DIR}/secrets"
BOOTSTRAP_STEP="Preparing directories"
bootstrap_error() {
    local status=$?
    trap - ERR
    bashio::log.error "Bootstrap failed during ${BOOTSTRAP_STEP} (exit code ${status}); see the preceding log entry for details."
    exit "${status}"
}
trap bootstrap_error ERR
mkdir -p "${RUN_DIR}" "${CONFIG_DIR}"
if [[ -L "${CONFIG_DIR}" || -L "${DATA_DIR}" || -L "${RUN_DIR}" ]]; then
    bashio::log.fatal "Pocket ID data or runtime path must not be a symlink."
    exit 1
fi

# Remove obsolete saved options before starting. The Supervisor otherwise keeps warning
# about fields removed from the form; custom values are transferred to custom_env_vars.
BOOTSTRAP_STEP="Normalizing app options"
bashio::log.info "Checking and normalizing saved app options."
python3 /usr/local/bin/pocket-id-options.py \
    --options "${OPTIONS_FILE}" \
    --runtime-options "${NORMALIZED_OPTIONS_FILE}"
if [[ -s "${NORMALIZED_OPTIONS_FILE}" ]]; then
    OPTIONS_FILE="${NORMALIZED_OPTIONS_FILE}"
fi

# The upstream image currently labels its v3 source with a stale v2 .version value. Permit a
# v2 database only when the exact source contains the official upgrader and its architecture
# has a pinned upstream upgrade-tool checksum. Other builds keep the strict version comparison.
MIGRATION_COMPATIBILITY_ARGS=()
if [[ -f /app/upstream-v2-upgrade-supported ]] \
    && [[ "$(cat /app/upstream-v2-upgrade-supported)" == "true" ]]; then
    MIGRATION_COMPATIBILITY_ARGS+=(--supports-v2-upgrade)
fi

# Restore explicitly before migration so this path can never merge data sets.
RESTORE_SNAPSHOT="$(bashio::config 'migration.restore_snapshot' '')"
if [[ -n "${RESTORE_SNAPSHOT}" ]]; then
    BOOTSTRAP_STEP="Restoring selected snapshot"
    bashio::log.info "Restoring selected Pocket ID snapshot before startup."
    python3 /usr/local/bin/pocket-id-restore.py \
        --data-dir "${DATA_DIR}" \
        --selection "${RESTORE_SNAPSHOT}" \
        --marker "${CONFIG_DIR}/.pocket-id-restore-applied"
fi

# Import only on the first start when explicitly enabled. Once the app creates its data folder,
# later starts never attempt a legacy import over that folder.
if [[ "$(bashio::config 'migration.import_backup' 'true')" == "true" && ! -e "${DATA_DIR}" ]]; then
    BOOTSTRAP_STEP="Importing legacy Pocket ID backup"
    bashio::log.info "Checking the selected legacy Pocket ID backup before first startup."
    MIGRATION_BACKUP_PASSWORD="$(bashio::config 'migration.backup_password' '')"
    export MIGRATION_BACKUP_PASSWORD
    python3 /usr/local/bin/pocket-id-migrate.py \
        --backup-dir /backup \
        --target "${DATA_DIR}" \
        --selected "$(bashio::config 'migration.backup_file' '')" \
        --options "${OPTIONS_FILE}" \
        --source-server-version "$(bashio::config 'migration.source_version' '')" \
        --upstream-version "$(cat /app/upstream-version)" \
        "${MIGRATION_COMPATIBILITY_ARGS[@]}" \
        --runtime-options "${MIGRATED_OPTIONS_FILE}"
    unset MIGRATION_BACKUP_PASSWORD
    bashio::log.info "Legacy backup import step completed."
elif [[ "$(bashio::config 'migration.import_backup' 'true')" != "true" && ! -e "${DATA_DIR}" ]]; then
    bashio::log.info "Legacy backup migration is disabled; preparing a fresh Pocket ID installation."
elif [[ -e "${DATA_DIR}" ]]; then
    bashio::log.info "Existing Pocket ID app data found; legacy backup import will not overwrite it."
fi

# If data import completed but Supervisor could not persist the options on that start,
# retry the idempotent settings step from the original read-only backup before startup.
if [[ -f "${DATA_DIR}/.migration-source.json" && ! -f "${DATA_DIR}/.migration-options-applied.json" ]]; then
    BOOTSTRAP_STEP="Recovering legacy app settings"
    bashio::log.info "Retrying the idempotent legacy settings migration from the original backup."
    MIGRATION_BACKUP_PASSWORD="$(bashio::config 'migration.backup_password' '')"
    export MIGRATION_BACKUP_PASSWORD
    python3 /usr/local/bin/pocket-id-migrate.py \
        --backup-dir /backup \
        --target "${DATA_DIR}" \
        --options "${OPTIONS_FILE}" \
        --runtime-options "${MIGRATED_OPTIONS_FILE}" \
        --migrate-options-only
    unset MIGRATION_BACKUP_PASSWORD
fi
if [[ -s "${MIGRATED_OPTIONS_FILE}" ]]; then
    OPTIONS_FILE="${MIGRATED_OPTIONS_FILE}"
fi

# Never start an older or unverifiable Pocket ID server against migrated database data.
if [[ -f "${DATA_DIR}/.migration-source.json" ]]; then
    BOOTSTRAP_STEP="Checking migrated database compatibility"
    bashio::log.info "Checking whether the bundled Pocket ID server can safely open the migrated database."
    UPSTREAM_VERSION="$(cat /app/upstream-version)"
    python3 /usr/local/bin/pocket-id-migrate.py \
        --check-compatibility \
        --target "${DATA_DIR}" \
        --upstream-version "${UPSTREAM_VERSION}" \
        "${MIGRATION_COMPATIBILITY_ARGS[@]}" \
        --source-server-version "$(bashio::config 'migration.source_version' '')"
fi

mkdir -p "${DATA_DIR}" "${DATA_DIR}/uploads" "${DATA_DIR}/.snapshots" "${RUN_DIR}" "${RUN_DIR}/cache"

# Pocket ID expects DB_CONNECTION_STRING to name a directory containing pocket-id.db and
# francis.db. Cache content is disposable and stays in /run.
custom_env_value() {
    jq -r --arg name "$1" '[.custom_env_vars[]? | select(.name == $name) | .value][0] // empty' "${OPTIONS_FILE}"
}
PUID="$(custom_env_value PUID)"
PGID="$(custom_env_value PGID)"
PUID="${PUID:-1000}"
PGID="${PGID:-1000}"
for value in "${PUID}" "${PGID}"; do
    if [[ ! "${value}" =~ ^[1-9][0-9]{0,4}$ ]] || (( value > 65535 )); then
        bashio::log.fatal "PUID and PGID must be non-root numeric IDs between 1 and 65535."
        exit 1
    fi
done

PERSISTED_KEY_FILE="${DATA_DIR}/.encryption_key"
CONFIGURED_KEY="$(custom_env_value ENCRYPTION_KEY)"
CONFIGURED_KEY_FILE="$(custom_env_value ENCRYPTION_KEY_FILE)"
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
CURRENT_VERSION="$(bashio::app.version 2>/dev/null || bashio::addon.version 2>/dev/null || echo '3.0.0-dev.local')"
VERSION_MARKER="${DATA_DIR}/.last_running_version"
PREVIOUS_VERSION=""
if [[ -s "${VERSION_MARKER}" ]]; then
    PREVIOUS_VERSION="$(cat "${VERSION_MARKER}")"
fi
if [[ -n "${PREVIOUS_VERSION}" && "${PREVIOUS_VERSION}" != "${CURRENT_VERSION}" ]]; then
    if [[ -f "${DATA_DIR}/pocket-id.db" || -f "${DATA_DIR}/francis.db" ]]; then
        BOOTSTRAP_STEP="Creating pre-upgrade snapshot"
        bashio::log.info "Creating verified snapshot before upgrade ${PREVIOUS_VERSION} -> ${CURRENT_VERSION}."
        python3 /usr/local/bin/pocket-id-snapshot.py --data-dir "${DATA_DIR}" --reason "upgrade_${PREVIOUS_VERSION}_to_${CURRENT_VERSION}"
    fi
elif [[ -z "${PREVIOUS_VERSION}" && ( -f "${DATA_DIR}/pocket-id.db" || -f "${DATA_DIR}/francis.db" ) ]]; then
    BOOTSTRAP_STEP="Creating initial snapshot"
    python3 /usr/local/bin/pocket-id-snapshot.py --data-dir "${DATA_DIR}" --reason "initial_${CURRENT_VERSION}"
fi

# Pocket ID upgrade tool v3.10 marked its old OIDC table layout as the v3 baseline.
# That made the later rename migration (v3.11) appear already applied. Repair only
# this exact, verified SQLite layout, and snapshot it before changing the schema.
BOOTSTRAP_STEP="Checking Pocket ID v3 schema compatibility"
python3 /usr/local/bin/pocket-id-schema-repair.py --data-dir "${DATA_DIR}"

if [[ -L "${SECRET_DIR}" ]]; then
    bashio::log.fatal "Runtime secret directory must not be a symlink."
    exit 1
fi
rm -rf "${SECRET_DIR}"
python3 /usr/local/bin/render_env.py \
    --options "${OPTIONS_FILE}" \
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
BOOTSTRAP_STEP="Setting ownership and permissions"
bashio::log.info "Setting app data and runtime ownership; large upload directories may take a while."
chown -R "${PUID}:${PGID}" "${DATA_DIR}" "${SECRET_DIR}" "${RUN_DIR}/cache"
chown "${PUID}:${PGID}" "${RUN_DIR}"
chmod 0750 "${DATA_DIR}" "${RUN_DIR}"
chmod 0700 "${SECRET_DIR}" "${RUN_DIR}/cache"
find "${SECRET_DIR}" -type f -exec chmod 0400 {} \;
BOOTSTRAP_STEP="Checking rootless runtime access"
bashio::log.info "Checking that uid=${PUID}, gid=${PGID} can read staged secrets and write runtime cache."
for secret_file in "${SECRET_DIR}"/*; do
    [[ -f "${secret_file}" ]] || continue
    if ! su-exec "${PUID}:${PGID}" test -r "${secret_file}"; then
        bashio::log.fatal "Runtime user ${PUID}:${PGID} cannot read staged secret ${secret_file}."
        exit 1
    fi
done
if ! su-exec "${PUID}:${PGID}" test -w "${RUN_DIR}/cache"; then
    bashio::log.fatal "Runtime user ${PUID}:${PGID} cannot write the Pocket ID cache directory."
    exit 1
fi
printf '%s' "${CURRENT_VERSION}" > "${VERSION_MARKER}"
chmod 0640 "${VERSION_MARKER}"
BOOTSTRAP_STEP="Preparing Pocket ID environment"
bashio::log.info "Pocket ID data prepared at ${DATA_DIR}; runtime user is ${PUID}:${PGID}."
