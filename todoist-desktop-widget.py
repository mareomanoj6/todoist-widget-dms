#!/usr/bin/env python3
import argparse
import json
import os
import re
from ctypes import CDLL
from ctypes.util import find_library

CDLL(find_library("gtk4-layer-shell") or "libgtk4-layer-shell.so.0")

import gi
gi.require_version("Gdk", "4.0")
gi.require_version("Gio", "2.0")
gi.require_version("Gtk", "4.0")
gi.require_version("Gtk4LayerShell", "1.0")
gi.require_version("WebKit", "6.0")

from gi.repository import Gdk, Gio, Gtk, Gtk4LayerShell as LayerShell, WebKit

MIN_W, MIN_H = 280, 300
MAX_W, MAX_H = 1400, 1200
DEFAULT_W, DEFAULT_H = 380, 620
DEFAULT_GAP = 4

GTK_CSS = """
window.todoist-widget {
    background-color: transparent;
}
.widget-frame {
    border-radius: 16px;
    border: 1px solid rgba(255, 255, 255, 0.12);
    background-color: #1f1f1f;
}
window.todoist-tiled {
    background-color: #1f1f1f;
}
"""

TODOIST_CSS = """
[data-testid="app-sidebar-container"],
[data-testid="sidebar-resizer"],
[data-testid="app-header"],
#left_menu,
#top_bar,
button[aria-label*="sidebar" i] {
    display: none !important;
}

#main_content,
main {
    width: 100% !important;
    max-width: 100% !important;
    margin-left: 0 !important;
}
"""


def detect_niri_gap(default=DEFAULT_GAP):
    candidates = [
        os.path.expanduser("~/.config/niri/dms/layout.kdl"),
        os.path.expanduser("~/.config/niri/config.kdl"),
    ]
    for path in candidates:
        try:
            with open(path, "r", encoding="utf-8") as f:
                for line in f:
                    match = re.match(r"^\s*gaps\s+(\d+)", line)
                    if match:
                        return int(match.group(1))
        except OSError:
            continue
    return default


def load_size(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        w = max(MIN_W, min(MAX_W, int(data.get("width", DEFAULT_W))))
        h = max(MIN_H, min(MAX_H, int(data.get("height", DEFAULT_H))))
        return w, h
    except Exception:
        return DEFAULT_W, DEFAULT_H


def save_size(path, w, h):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"width": int(w), "height": int(h)}, f)
    except Exception:
        pass


def make_resize_handle(win, state, size_file, resize_x, resize_y, cursor_name, width_req, height_req, halign, valign):
    handle = Gtk.Box()
    handle.set_size_request(width_req, height_req)
    handle.set_halign(halign)
    handle.set_valign(valign)
    handle.set_cursor(Gdk.Cursor.new_from_name(cursor_name, None))

    drag = Gtk.GestureDrag.new()
    drag.set_button(1)

    def on_drag_update(_gesture, offset_x, offset_y):
        cur_w = win.get_width() or state["w"]
        cur_h = win.get_height() or state["h"]
        new_w = max(MIN_W, min(MAX_W, cur_w - int(offset_x))) if resize_x else cur_w
        new_h = max(MIN_H, min(MAX_H, cur_h + int(offset_y))) if resize_y else cur_h
        if new_w != cur_w or new_h != cur_h:
            state["w"], state["h"] = new_w, new_h
            win.set_default_size(new_w, new_h)

    def on_drag_end(_gesture, _offset_x, _offset_y):
        save_size(size_file, state["w"], state["h"])

    drag.connect("drag-update", on_drag_update)
    drag.connect("drag-end", on_drag_end)
    handle.add_controller(drag)
    return handle


def build_webview():
    data_dir = os.path.expanduser("~/.local/share/todoist-widget/data")
    cache_dir = os.path.expanduser("~/.cache/todoist-widget")
    os.makedirs(data_dir, exist_ok=True)
    os.makedirs(cache_dir, exist_ok=True)

    session = WebKit.NetworkSession.new(data_dir, cache_dir)
    session.get_cookie_manager().set_persistent_storage(
        os.path.join(data_dir, "cookies.sqlite"),
        WebKit.CookiePersistentStorage.SQLITE,
    )

    ucm = WebKit.UserContentManager()
    ucm.add_style_sheet(
        WebKit.UserStyleSheet.new(
            TODOIST_CSS,
            WebKit.UserContentInjectedFrames.ALL_FRAMES,
            WebKit.UserStyleLevel.USER,
            None,
            None,
        )
    )

    webview = WebKit.WebView(network_session=session, user_content_manager=ucm)
    webview.set_hexpand(True)
    webview.set_vexpand(True)
    webview.load_uri("https://app.todoist.com/app/today")
    return webview


def on_activate(app, mode):
    css_provider = Gtk.CssProvider()
    css_provider.load_from_string(GTK_CSS)
    Gtk.StyleContext.add_provider_for_display(
        Gdk.Display.get_default(),
        css_provider,
        Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
    )

    size_file = os.path.expanduser("~/.local/share/todoist-widget/size.json")
    init_w, init_h = load_size(size_file)
    webview = build_webview()

    win = Gtk.ApplicationWindow(application=app)
    win.set_title("Todoist Widget")

    if mode == "tiled":
        win.add_css_class("todoist-tiled")
        win.set_default_size(init_w, init_h)
        win.set_child(webview)
        win.present()
        return

    state = {"w": init_w, "h": init_h}
    gap = detect_niri_gap()

    win.add_css_class("todoist-widget")
    win.set_default_size(init_w, init_h)

    LayerShell.init_for_window(win)
    LayerShell.set_layer(win, LayerShell.Layer.BOTTOM)
    LayerShell.set_keyboard_mode(win, LayerShell.KeyboardMode.ON_DEMAND)
    LayerShell.set_anchor(win, LayerShell.Edge.TOP, True)
    LayerShell.set_anchor(win, LayerShell.Edge.RIGHT, True)
    LayerShell.set_margin(win, LayerShell.Edge.TOP, gap)
    LayerShell.set_margin(win, LayerShell.Edge.RIGHT, gap)

    overlay = Gtk.Overlay()
    overlay.set_child(webview)

    left_handle = make_resize_handle(
        win, state, size_file, True, False, "ew-resize", 8, -1, Gtk.Align.START, Gtk.Align.FILL
    )
    bottom_handle = make_resize_handle(
        win, state, size_file, False, True, "ns-resize", -1, 8, Gtk.Align.FILL, Gtk.Align.END
    )
    corner_handle = make_resize_handle(
        win, state, size_file, True, True, "nesw-resize", 16, 16, Gtk.Align.START, Gtk.Align.END
    )

    overlay.add_overlay(left_handle)
    overlay.add_overlay(bottom_handle)
    overlay.add_overlay(corner_handle)

    frame = Gtk.Box()
    frame.add_css_class("widget-frame")
    frame.set_overflow(Gtk.Overflow.HIDDEN)
    frame.append(overlay)

    win.set_child(frame)
    win.present()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["widget", "tiled"], default="widget")
    args = parser.parse_args()

    app = Gtk.Application(
        application_id="dev.local.todoist-desktop-widget",
        flags=Gio.ApplicationFlags.NON_UNIQUE,
    )
    app.connect("activate", lambda a: on_activate(a, args.mode))
    app.run(None)
