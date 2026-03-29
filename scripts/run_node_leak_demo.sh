#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT_DIR="${1:-$ROOT_DIR/examples/outputs/node_leak_demo_bundle}"
INSPECT_PORT="${INSPECT_PORT:-9229}"
INTERVAL_SEC="${INTERVAL_SEC:-5}"
INSPECT_HTTP_URL="http://127.0.0.1:${INSPECT_PORT}"

mkdir -p "$OUT_DIR"

echo "[demo] starting leaky Node target on port ${INSPECT_PORT}"
node --inspect="${INSPECT_PORT}" "$ROOT_DIR/examples/node_leaks/leaky_server.js" >"$OUT_DIR/node_target.log" 2>&1 &
NODE_PID=$!

cleanup() {
  if kill -0 "$NODE_PID" >/dev/null 2>&1; then
    echo "[demo] stopping Node target pid=${NODE_PID}"
    kill "$NODE_PID" >/dev/null 2>&1 || true
    wait "$NODE_PID" >/dev/null 2>&1 || true
  fi
}
trap cleanup EXIT

sleep 2
echo "[demo] capturing three snapshots and building investigation bundle"
"$ROOT_DIR/.venv/bin/gcip" capture-three-snapshots \
  --inspect-http-url "$INSPECT_HTTP_URL" \
  --inspect-target-hint "leaky_server" \
  --interval-sec "$INTERVAL_SEC" \
  --output-dir "$OUT_DIR"

echo "[demo] done. Bundle directory: $OUT_DIR"
