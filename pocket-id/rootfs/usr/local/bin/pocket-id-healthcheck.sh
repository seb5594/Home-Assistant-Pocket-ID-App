#!/bin/sh
set -eu

ENV_FILE=/run/pocket-id/pocket-id.env
if [ -r "$ENV_FILE" ]; then
    # This file is generated from validated add-on options and is mode 0600.
    set -a
    # shellcheck disable=SC1090
    . "$ENV_FILE"
    set +a
fi

if [ -n "${UNIX_SOCKET:-}" ]; then
    curl --fail --silent --show-error --max-time 4 --unix-socket "$UNIX_SOCKET" http://localhost/healthz >/dev/null
else
    curl --fail --silent --show-error --max-time 4 "http://127.0.0.1:${PORT:-1411}/healthz" >/dev/null
fi
exec curl --fail --silent --show-error --max-time 4 http://127.0.0.1:5594/healthz >/dev/null
