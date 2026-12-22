# todoist-widget-dms

A native Wayland desktop widget for **Ubuntu + Niri + DankMaterialShell (DMS)** that pins your live Todoist **Today** view (`app.todoist.com/app/today`) onto the desktop background layer (`WlrLayer.Bottom`).

## Features

- **No API key required** — embeds the real Todoist web app via WebKitGTK with persistent cookies and full interactivity (check off tasks, quick-add, real-time sync).
- **Minimal native styling** — rounded corners, dark initial WebView background (no white flash), and injected CSS that hides Todoist's left sidebar and top bar so only your Today task list is shown.
- **Mouse-resizable with persistence** — drag the left edge, bottom edge, or bottom-left corner to resize; dimensions are saved to `~/.local/share/todoist-widget/size.json` and restored across restarts.
- **Niri gap alignment** — automatically reads your `gaps` setting from `~/.config/niri/dms/layout.kdl` or `~/.config/niri/config.kdl` so the widget's top and right edges sit flush with your tiled windows.
- **Instant auto-tiling without focus stealing** — when covered by two or more windows or a maximized/wide window, the watcher signals the running daemon (`SIGUSR1`/`SIGUSR2`/`SIGHUP`) to reparent the same live `WebView` into a normal tiled Niri window—so switching between desktop widget and tiled window is instantaneous with no page reloads. A Niri `window-rule` (`open-focused false`) keeps focus on your current app, and closing the covering window or tiled widget snaps it back to the desktop.
- **Auto-hide on Todoist app** — listens to `niri msg --json event-stream`, hiding the widget whenever the Todoist desktop app is open and restoring it instantly when closed.

## Requirements

- Ubuntu / Debian-based system running **Niri** (25.01+ for `open-focused false`) and **DMS**
- `python3-gi`, `libgtk4-layer-shell0`, `gir1.2-gtk4layershell-1.0`, `gir1.2-webkit-6.0`, `jq` (installed automatically by `install.sh`)

## Installation

~~~bash
git clone https://github.com/mareomanoj6/todoist-widget-dms.git
cd todoist-widget-dms
./install.sh
~~~

`install.sh` installs dependencies, copies the scripts to `~/.local/bin`, adds the `spawn-at-startup` entry and `open-focused false` window rule to `~/.config/niri/config.kdl`, and launches the watcher.

Sign in to Todoist once when the widget appears in the top-right corner. Your session is stored locally in `~/.local/share/todoist-widget/data/cookies.sqlite`.

> **Tip:** If you normally sign in via Google or Apple and WebKit blocks the OAuth popup, add a password in Todoist (**Settings → Manage account → Sign In & Security → Add password**) and sign in with email and password inside the widget.

## Customization

Edit `todoist-desktop-widget.py` and re-run `./install.sh` to adjust:

- **Default size & limits:** `DEFAULT_W`, `DEFAULT_H`, `MIN_W`, `MIN_H`, `MAX_W`, `MAX_H`
- **Fallback gap:** `DEFAULT_GAP` (used only if `gaps` is not found in your Niri config)
- **Theme / corners:** `GTK_CSS`, `TODOIST_CSS`, and `bg.parse("#1f1f1f")`
- **Start view:** Change `https://app.todoist.com/app/today` to any Todoist view (e.g., `/app/inbox` or `/app/upcoming`)

To reset saved widget dimensions, delete `~/.local/share/todoist-widget/size.json`.

## Uninstall

~~~bash
./uninstall.sh
~~~

This stops the watcher/widget, removes the scripts from `~/.local/bin`, and cleans up the `spawn-at-startup` line and `window-rule` block from `~/.config/niri/config.kdl`.

## License

MIT
