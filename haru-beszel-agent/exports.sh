#!/usr/bin/env bash

BIN_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_DIR="${APP_DATA_DIR:-${BIN_DIR}}"
DATA_DIR="${EXPORTS_APP_DATA_DIR:-${APP_DIR}/data}"

mkdir -p "${DATA_DIR}"
