#!/usr/bin/env bash
WIDGET_BIN="$HOME/.local/bin/todoist-desktop-widget.py"
SIZE_FILE="$HOME/.local/share/todoist-widget/size.json"
WIDGET_APP_ID="dev.local.todoist-desktop-widget"

CURRENT_MODE="none"
DISMISSED_TILED=0

is_real_todoist_open() {
  niri msg --json windows 2>/dev/null | jq -e --arg self "$WIDGET_APP_ID" '
    .[] | select(
      ((.app_id // "") != $self) and (
        ((.app_id // "") | ascii_downcase | contains("todoist")) or
        ((.title  // "") | ascii_downcase | contains("todoist"))
      )
    )
  ' >/dev/null 2>&1
}

is_widget_covered() {
  local ws_json win_json out_json widget_w
  ws_json=$(niri msg --json workspaces 2>/dev/null) || return 1
  win_json=$(niri msg --json windows 2>/dev/null) || return 1
  out_json=$(niri msg --json outputs 2>/dev/null) || out_json="{}"

  widget_w=380
  if [[ -f "$SIZE_FILE" ]]; then
    widget_w=$(jq -r '.width // 380' "$SIZE_FILE" 2>/dev/null || echo 380)
  fi

  jq -ne \
    --argjson ws "$ws_json" \
    --argjson wins "$win_json" \
    --argjson outs "$out_json" \
    --argjson ww "$widget_w" \
    --arg self "$WIDGET_APP_ID" '
      ($ws | map(select(.is_focused)) | .[0]) as $fws |
      if $fws == null then false else
        ($outs[$fws.output].logical.width // 1920) as $sw |
        [
          $wins[] | select(
            .workspace_id == $fws.id and
            (.is_floating | not) and
            ((.app_id // "") != $self)
          )
        ] as $others |
        ($others | length) as $cnt |
        ($others | map(.layout.tile_size[0] // 0) | add // 0) as $used_w |
        ($cnt >= 2) or ($used_w > ($sw - $ww - 24))
      end
    ' >/dev/null 2>&1
}

stop_widget() {
  pkill -f "$WIDGET_BIN" 2>/dev/null || true
  for _ in {1..10}; do
    pgrep -f "$WIDGET_BIN" >/dev/null 2>&1 || break
    sleep 0.05
  done
}

sync_widget() {
  if is_real_todoist_open; then
    stop_widget
    CURRENT_MODE="none"
    DISMISSED_TILED=0
    return
  fi

  local running=0
  if pgrep -f "$WIDGET_BIN" >/dev/null 2>&1; then
    running=1
  fi

  if [[ "$CURRENT_MODE" == "tiled" && "$running" -eq 0 ]]; then
    DISMISSED_TILED=1
    CURRENT_MODE="none"
  fi

  local target_mode="widget"
  if is_widget_covered; then
    if [[ "$DISMISSED_TILED" -eq 0 ]]; then
      target_mode="tiled"
    else
      target_mode="widget"
    fi
  else
    DISMISSED_TILED=0
    target_mode="widget"
  fi

  if [[ "$target_mode" != "$CURRENT_MODE" || "$running" -eq 0 ]]; then
    stop_widget
    "$WIDGET_BIN" --mode "$target_mode" >/dev/null 2>&1 &
    CURRENT_MODE="$target_mode"
  fi
}

sync_widget

niri msg --json event-stream | while IFS= read -r event; do
  if [[ "$event" == *"WindowOpenedOrChanged"* || "$event" == *"WindowClosed"* || "$event" == *"WorkspaceActivated"* || "$event" == *"WindowLayoutsChanged"* ]]; then
    sync_widget
  fi
done
