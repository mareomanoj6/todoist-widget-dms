#!/usr/bin/env bash
WIDGET_BIN="$HOME/.local/bin/todoist-desktop-widget.py"
STATE_DIR="$HOME/.local/share/todoist-widget"
SIZE_FILE="$STATE_DIR/size.json"
DISMISSED_FILE="$STATE_DIR/dismissed_tiled"
PID_FILE="${XDG_RUNTIME_DIR:-/tmp}/todoist-widget.pid"
WIDGET_APP_ID="dev.local.todoist-desktop-widget"

LAST_SENT_MODE=""

get_daemon_pid() {
  if [[ -f "$PID_FILE" ]]; then
    local pid
    pid=$(<"$PID_FILE")
    if [[ -n "$pid" ]] && kill -0 "$pid" 2>/dev/null; then
      echo "$pid"
      return 0
    fi
  fi
  return 1
}

ensure_daemon() {
  local mode="$1"
  local pid
  if pid=$(get_daemon_pid); then
    echo "$pid"
    return 0
  fi

  "$WIDGET_BIN" --mode "$mode" >/dev/null 2>&1 &
  LAST_SENT_MODE="$mode"
  for _ in {1..30}; do
    if pid=$(get_daemon_pid); then
      echo "$pid"
      return 0
    fi
    sleep 0.05
  done
  return 1
}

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

sync_widget() {
  local target_mode="widget"

  if is_real_todoist_open; then
    rm -f "$DISMISSED_FILE"
    target_mode="hidden"
  elif is_widget_covered; then
    if [[ -f "$DISMISSED_FILE" ]]; then
      target_mode="widget"
    else
      target_mode="tiled"
    fi
  else
    rm -f "$DISMISSED_FILE"
    target_mode="widget"
  fi

  local pid
  if ! pid=$(get_daemon_pid); then
    ensure_daemon "$target_mode" >/dev/null || true
    return
  fi

  if [[ "$target_mode" != "$LAST_SENT_MODE" ]]; then
    case "$target_mode" in
      widget) kill -USR1 "$pid" 2>/dev/null || true ;;
      tiled)  kill -USR2 "$pid" 2>/dev/null || true ;;
      hidden) kill -HUP  "$pid" 2>/dev/null || true ;;
    esac
    LAST_SENT_MODE="$target_mode"
  fi
}

rm -f "$DISMISSED_FILE"
sync_widget

niri msg --json event-stream | while IFS= read -r event; do
  if [[ "$event" == *"WindowOpenedOrChanged"* || "$event" == *"WindowClosed"* || "$event" == *"WorkspaceActivated"* || "$event" == *"WindowLayoutsChanged"* ]]; then
    sync_widget
  fi
done
