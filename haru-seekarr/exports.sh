#!/usr/bin/env bash

BIN_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_DIR="${APP_DATA_DIR:-${BIN_DIR}}"
DATA_DIR="${EXPORTS_APP_DATA_DIR:-${APP_DIR}/data}"
CONFIG_DIR="${DATA_DIR}/config"

mkdir -p "${CONFIG_DIR}/data"
chown -R 1000:1000 "${CONFIG_DIR}" 2>/dev/null || true
