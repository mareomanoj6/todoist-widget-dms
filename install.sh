#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BIN_DIR="$HOME/.local/bin"
NIRI_CONFIG="$HOME/.config/niri/config.kdl"
WIDGET_BIN="$BIN_DIR/todoist-desktop-widget.py"
WATCHER_BIN="$BIN_DIR/todoist-widget-watcher.sh"

echo "[1/4] Installing dependencies..."
sudo apt update
sudo apt install -y python3-gi libgtk4-layer-shell0 gir1.2-gtk4layershell-1.0 gir1.2-webkit-6.0 jq

echo "[2/4] Installing scripts to $BIN_DIR..."
mkdir -p "$BIN_DIR" "$(dirname "$NIRI_CONFIG")"
install -m 755 "$SCRIPT_DIR/todoist-desktop-widget.py" "$WIDGET_BIN"
install -m 755 "$SCRIPT_DIR/todoist-widget-watcher.sh" "$WATCHER_BIN"

echo "[3/4] Configuring Niri autostart and window rule ($NIRI_CONFIG)..."
touch "$NIRI_CONFIG"
if ! grep -Fq "$WATCHER_BIN" "$NIRI_CONFIG"; then
  printf '\nspawn-at-startup "%s"\n' "$WATCHER_BIN" >> "$NIRI_CONFIG"
fi

if ! grep -Fq "dev\.local\.todoist-desktop-widget" "$NIRI_CONFIG"; then
  cat <<'EOF_RULE' >> "$NIRI_CONFIG"

// todoist-widget-dms start
window-rule {
    match app-id=r#"^dev\.local\.todoist-desktop-widget$"#
    open-focused false
}
// todoist-widget-dms end
EOF_RULE
fi

echo "[4/4] Starting watcher..."
pkill -9 -f "$WATCHER_BIN" 2>/dev/null || true
pkill -9 -f "$WIDGET_BIN" 2>/dev/null || true
sleep 0.3
nohup "$WATCHER_BIN" >/dev/null 2>&1 &

echo "Installed. Sign in to Todoist once in the top-right widget—your session will persist."
