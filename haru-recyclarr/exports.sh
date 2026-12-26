#!/usr/bin/env bash

# Ensure data and config directories exist and seed v9 required secrets/settings.
BIN_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_DIR="${APP_DATA_DIR:-${BIN_DIR}}"
DATA_DIR="${EXPORTS_APP_DATA_DIR:-${APP_DIR}/data}"
CONFIG_DIR="${DATA_DIR}/config"
SECRETS_FILE="${DATA_DIR}/secrets.env"
SETTINGS_FILE="${CONFIG_DIR}/settings.yml"

mkdir -p "${CONFIG_DIR}"

if [ -f "${SECRETS_FILE}" ]; then
  set -a
  . "${SECRETS_FILE}"
  set +a
fi

if [ -z "${APP_RECYCLARR_API_KEY:-}" ]; then
  if command -v openssl >/dev/null 2>&1; then
    APP_RECYCLARR_API_KEY="$(openssl rand -hex 32)"
  else
    APP_RECYCLARR_API_KEY="$(head -c 32 /dev/urandom | od -An -tx1 | tr -d ' \n')"
  fi
  (
    umask 077
    printf 'APP_RECYCLARR_API_KEY=%s\n' "${APP_RECYCLARR_API_KEY}" >> "${SECRETS_FILE}"
  )
  chmod 600 "${SECRETS_FILE}" 2>/dev/null || true
fi

export APP_RECYCLARR_API_KEY

if [ ! -f "${SETTINGS_FILE}" ]; then
  cat > "${SETTINGS_FILE}" <<'EOF'
server:
  port: 7982
  bind_address: 0.0.0.0

schedule:
  enabled: true
  cron: "0 3 * * *"
EOF
fi

chmod 644 "${SETTINGS_FILE}" 2>/dev/null || true
chown -R 1000:1000 "${CONFIG_DIR}" 2>/dev/null || true
