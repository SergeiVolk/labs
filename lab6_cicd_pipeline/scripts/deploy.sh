#!/usr/bin/env bash
# Учебный «деплой»: имитация выкладки каталога public/ в целевой каталог с логом.
# Использование: scripts/deploy.sh [целевой_каталог]   (по умолчанию ./deploy_target)
set -euo pipefail

SRC="public"
DEST="${1:-deploy_target}"

[ -f "$SRC/index.html" ] || { echo "[deploy] ERROR: $SRC/index.html not found — run scripts/build_docs.py first" >&2; exit 1; }

echo "[deploy] $(date -u +%FT%TZ) start: $SRC -> $DEST"
rm -rf "$DEST" && mkdir -p "$DEST"
cp -r "$SRC"/. "$DEST"/
echo "[deploy] files:"; (cd "$DEST" && find . -type f | sort)
echo "[deploy] done"
