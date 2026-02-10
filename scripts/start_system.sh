#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

STATIC_DIR="frontend/toc-web/dist"
if [[ ! -d "$STATIC_DIR" ]]; then
  STATIC_DIR="frontend/app"
fi

python3 backend/api_server.py --host 127.0.0.1 --port 8080 --data-dir data --static-dir "$STATIC_DIR"
