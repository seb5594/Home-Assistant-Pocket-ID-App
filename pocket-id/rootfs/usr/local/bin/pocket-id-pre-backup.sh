#!/command/with-contenv bashio
set -euo pipefail
DATA_DIR="/config"
[[ -d /app/data ]] && DATA_DIR="$(readlink -f /app/data)"
/usr/local/bin/pocket-id-snapshot.sh "${DATA_DIR}" "ha_pre_backup"
