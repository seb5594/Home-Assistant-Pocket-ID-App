#!/command/with-contenv bashio
# shellcheck shell=bash
set -Eeuo pipefail

DATA_DIR="${1:-/config/pocket-id}"
REASON="${2:-manual}"
exec python3 /usr/local/bin/pocket-id-snapshot.py --data-dir "${DATA_DIR}" --reason "${REASON}"
