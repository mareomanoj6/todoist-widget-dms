#!/usr/bin/env bash
set -euo pipefail

BIN_DIR="$HOME/.local/bin"
NIRI_CONFIG="$HOME/.config/niri/config.kdl"
WIDGET_BIN="$BIN_DIR/todoist-desktop-widget.py"
WATCHER_BIN="$BIN_DIR/todoist-widget-watcher.sh"

pkill -f "$WATCHER_BIN" 2>/dev/null || true
pkill -f "$WIDGET_BIN" 2>/dev/null || true

rm -f "$WIDGET_BIN" "$WATCHER_BIN"

if [[ -f "$NIRI_CONFIG" ]]; then
  sed -i "\|$WATCHER_BIN\vert{}d" "$NIRI_CONFIG"
fi

echo "Uninstalled widget and removed Niri autostart entry."
echo "Note: Your saved login session remains in ~/.local/share/todoist-widget (delete manually if desired)."
