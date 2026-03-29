#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT_DIR="${1:-$ROOT_DIR/examples/outputs/evaluation}"

mkdir -p "$OUT_DIR"
"$ROOT_DIR/.venv/bin/gcip" evaluate-reduction --output-dir "$OUT_DIR"
echo "[evaluation] wrote metrics/report to $OUT_DIR"
