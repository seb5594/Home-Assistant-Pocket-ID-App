#!/command/with-contenv bashio
# shellcheck shell=bash
set -euo pipefail
DATA_DIR="/config/pocket-id"
exec /usr/local/bin/pocket-id-snapshot.sh "${DATA_DIR}" "ha_pre_backup"
