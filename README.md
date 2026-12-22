# todoist-widget-dms

A native Wayland desktop widget for **Ubuntu + Niri + DankMaterialShell (DMS)** that pins your live Todoist **Today** view (`app.todoist.com/app/today`) onto the desktop background layer (`WlrLayer.Bottom`).

- **No API key required** — embeds the real Todoist web interface with persistent cookies.
- **Full interactivity** — check off tasks, quick-add, and sync in real time.
- **Auto-hide on app focus** — listens to `niri msg --json event-stream`, closing the widget when the Todoist desktop app opens and restoring it when Todoist closes.

## Requirements

- Ubuntu / Debian-based system running **Niri** (Wayland) and **DMS**
- `python3-gi`, `libgtk4-layer-shell0`, `gir1.2-gtk4layershell-1.0`, `gir1.2-webkit-6.0`, `jq` (installed automatically by `install.sh`)

## Installation

~~~bash
git clone https://github.com/mareomanoj6/todoist-widget-dms.git
cd todoist-widget-dms
./install.sh
~~~

Sign in to Todoist once when the widget appears in the top-right corner. Your session is stored locally in `~/.local/share/todoist-widget/data/cookies.sqlite`.

> **Tip:** If you normally log in via Google or Apple and WebKit blocks the OAuth popup, add a password in Todoist (**Settings → Manage account → Sign In & Security → Add password**) and sign in with email and password inside the widget.

## Customization

Edit `todoist-desktop-widget.py` and re-run `./install.sh` to adjust:

- **Size:** `win.set_default_size(380, 620)`
- **Position / margins:** `LayerShell.set_anchor(...)` and `LayerShell.set_margin(...)`
- **Start view:** Change `https://app.todoist.com/app/today` to any Todoist view (e.g., `/app/inbox` or `/app/upcoming`)

## Uninstall

~~~bash
./uninstall.sh
~~~

## License

MIT
