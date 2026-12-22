#!/usr/bin/env bash
set -euo pipefail

BIN_DIR="$HOME/.local/bin"
NIRI_CONFIG="$HOME/.config/niri/config.kdl"
WIDGET_BIN="$BIN_DIR/todoist-desktop-widget.py"
WATCHER_BIN="$BIN_DIR/todoist-widget-watcher.sh"

pkill -9 -f "$WATCHER_BIN" 2>/dev/null || true
pkill -9 -f "$WIDGET_BIN" 2>/dev/null || true

rm -f "$WIDGET_BIN" "$WATCHER_BIN"

if [[ -f "$NIRI_CONFIG" ]]; then
  sed -i "\|$WATCHER_BIN|d" "$NIRI_CONFIG"
  sed -i '/\/\/ todoist-widget-dms start/,/\/\/ todoist-widget-dms end/d' "$NIRI_CONFIG"
fi

echo "Uninstalled widget and removed Niri autostart and window rule."
echo "Note: Your saved login session remains in ~/.local/share/todoist-widget (delete manually if desired)."
