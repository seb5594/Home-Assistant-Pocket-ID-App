#!/command/with-contenv bashio
# ==============================================================================
# Fail-Safe Snapshot Tool (SQLite Online-Backup + Uploads + Encryption Key)
# Hält maximal die letzten 10 Snapshots vor und rotiert ältere automatisch.
# ==============================================================================
set -euo pipefail

DATA_DIR="${1:-/config}"
REASON="${2:-manual}"
TIMESTAMP="$(date +%Y%m%d_%H%M%S)"
SNAP_ROOT="${DATA_DIR}/.snapshots"
SNAP_DIR="${SNAP_ROOT}/${TIMESTAMP}_${REASON}"

mkdir -p "${SNAP_DIR}"

if [[ -f "${DATA_DIR}/pocket-id.db" ]]; then
    if command -v sqlite3 >/dev/null 2>&1; then
        sqlite3 "${DATA_DIR}/pocket-id.db" ".backup '${SNAP_DIR}/pocket-id.db'"
        INTEGRITY="$(sqlite3 "${SNAP_DIR}/pocket-id.db" "PRAGMA integrity_check;" 2>/dev/null || echo "failed")"
        if [[ "${INTEGRITY}" != "ok" ]]; then
            bashio::log.error "Snapshot-Integritätsprüfung fehlgeschlagen! Entferne defekten Snapshot."
            rm -rf "${SNAP_DIR}"
            exit 1
        fi
    else
        cp -a "${DATA_DIR}/pocket-id.db" "${SNAP_DIR}/pocket-id.db"
    fi
fi

if [[ -d "${DATA_DIR}/uploads" ]]; then
    cp -a "${DATA_DIR}/uploads" "${SNAP_DIR}/uploads"
fi

if [[ -f "${DATA_DIR}/.encryption_key" ]]; then
    cp -a "${DATA_DIR}/.encryption_key" "${SNAP_DIR}/.encryption_key"
fi

# Rotation: Nur die neuesten 10 Snapshots behalten
mapfile -t ALL_SNAPS < <(find "${SNAP_ROOT}" -mindepth 1 -maxdepth 1 -type d | sort)
TOTAL="${#ALL_SNAPS[@]}"
if [[ "${TOTAL}" -gt 10 ]]; then
    REMOVE_COUNT=$((TOTAL - 10))
    for ((i = 0; i < REMOVE_COUNT; i++)); do
        rm -rf "${ALL_SNAPS[$i]}"
    done
fi

bashio::log.info "Fail-Safe Snapshot erfolgreich erstellt: ${SNAP_DIR}"
