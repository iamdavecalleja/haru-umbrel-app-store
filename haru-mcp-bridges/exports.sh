#!/usr/bin/env bash

BIN_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_DIR="${APP_DATA_DIR:-${BIN_DIR}}"
DATA_DIR="${EXPORTS_APP_DATA_DIR:-${APP_DIR}/data}"

mkdir -p "${DATA_DIR}/yuvomi" "${DATA_DIR}/rakazo" "${DATA_DIR}/papra"
chown -R 1000:1000 "${DATA_DIR}" 2>/dev/null || true
