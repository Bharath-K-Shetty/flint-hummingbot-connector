#!/usr/bin/env bash
# Link this connector into a Hummingbot installation as connector/exchange/flint.
# Usage: scripts/install_into_hummingbot.sh [path/to/python]   (default: python in PATH)
set -euo pipefail
PY="${1:-python}"
HB_DIR="$("$PY" -c 'import hummingbot, os; print(os.path.dirname(hummingbot.__file__))')"
SRC="$(cd "$(dirname "$0")/.." && pwd)/connector/flint"
DEST="$HB_DIR/connector/exchange/flint"
if [ -e "$DEST" ] && [ ! -L "$DEST" ]; then
  echo "$DEST exists and is not a symlink; refusing to overwrite." >&2; exit 1
fi
ln -sfn "$SRC" "$DEST"
echo "Linked $DEST -> $SRC"
"$PY" -c "from hummingbot.client.settings import AllConnectorSettings as A; s=A.get_connector_settings(); print('Hummingbot sees:', [n for n in s if n.startswith('flint')])" 2>/dev/null
