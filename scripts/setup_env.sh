#!/usr/bin/env bash
set -euo pipefail

BASE_DIR="/nonexistent/Desperados3"
REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo "[1/4] Setting up Python venv..."
python3 -m venv "$BASE_DIR/venv"
"$BASE_DIR/venv/bin/pip" install --quiet --upgrade pip
"$BASE_DIR/venv/bin/pip" install --quiet "mcp>=2.0" UnityPy

echo "[2/4] Copying MCP server and CONTEXT.md..."
mkdir -p "$BASE_DIR/mcp" "$BASE_DIR/scripts"
cp "$REPO_DIR/mcp/desperados3_index_mcp.py" "$BASE_DIR/mcp/desperados3_index_mcp.py"
cp "$REPO_DIR/scripts/build_index.py" "$BASE_DIR/scripts/build_index.py"
cp "$REPO_DIR/CONTEXT.md" "$BASE_DIR/CONTEXT.md"

if [ -d "$BASE_DIR/decompiled_cs" ]; then
  echo "[3/4] Building SQLite C# symbol index..."
  "$BASE_DIR/venv/bin/python" "$BASE_DIR/scripts/build_index.py"
else
  echo "[3/4] Skipping index build (decompiled_cs not found yet)."
fi

echo "[4/4] Registering desperados3-index MCP in agy..."
agy mcp remove desperados3-index >/dev/null 2>&1 || true
agy mcp add desperados3-index "$BASE_DIR/venv/bin/python" "$BASE_DIR/mcp/desperados3_index_mcp.py"
agy mcp list
