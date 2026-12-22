#!/usr/bin/env python3
import os
from ctypes import CDLL
from ctypes.util import find_library

CDLL(find_library("gtk4-layer-shell") or "libgtk4-layer-shell.so.0")

import gi
gi.require_version("Gtk", "4.0")
gi.require_version("Gtk4LayerShell", "1.0")
gi.require_version("WebKit", "6.0")

from gi.repository import Gtk, Gtk4LayerShell as LayerShell, WebKit


def on_activate(app):
    win = Gtk.ApplicationWindow(application=app)
    win.set_default_size(380, 620)

    LayerShell.init_for_window(win)
    LayerShell.set_layer(win, LayerShell.Layer.BOTTOM)
    LayerShell.set_keyboard_mode(win, LayerShell.KeyboardMode.ON_DEMAND)
    LayerShell.set_anchor(win, LayerShell.Edge.TOP, True)
    LayerShell.set_anchor(win, LayerShell.Edge.RIGHT, True)
    LayerShell.set_margin(win, LayerShell.Edge.TOP, 48)
    LayerShell.set_margin(win, LayerShell.Edge.RIGHT, 20)

    data_dir = os.path.expanduser("~/.local/share/todoist-widget/data")
    cache_dir = os.path.expanduser("~/.cache/todoist-widget")
    os.makedirs(data_dir, exist_ok=True)
    os.makedirs(cache_dir, exist_ok=True)

    session = WebKit.NetworkSession.new(data_dir, cache_dir)
    session.get_cookie_manager().set_persistent_storage(
        os.path.join(data_dir, "cookies.sqlite"),
        WebKit.CookiePersistentStorage.SQLITE,
    )

    webview = WebKit.WebView(network_session=session)
    webview.load_uri("https://app.todoist.com/app/today")

    win.set_child(webview)
    win.present()


if __name__ == "__main__":
    app = Gtk.Application(application_id="dev.local.todoist-desktop-widget")
    app.connect("activate", on_activate)
    app.run(None)
