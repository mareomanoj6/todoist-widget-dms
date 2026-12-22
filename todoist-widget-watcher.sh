#!/usr/bin/env bash
WIDGET_BIN="$HOME/.local/bin/todoist-desktop-widget.py"

is_todoist_open() {
  niri msg --json windows | jq -e '
    .[] | select(
      ((.app_id // "") | ascii_downcase | contains("todoist")) or
      ((.title  // "") | ascii_downcase | contains("todoist"))
    )
  ' >/dev/null 2>&1
}

sync_widget() {
  if is_todoist_open; then
    pkill -f "$WIDGET_BIN" 2>/dev/null || true
  else
    if ! pgrep -f "$WIDGET_BIN" >/dev/null 2>&1; then
      "$WIDGET_BIN" >/dev/null 2>&1 &
    fi
  fi
}

sync_widget

niri msg --json event-stream | while IFS= read -r event; do
  if [[ "$event" == *"WindowOpenedOrChanged"* \vert{}\vert{} "$event" == *"WindowClosed"* ]]; then
    sync_widget
  fi
done
