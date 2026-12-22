#!/usr/bin/env python3
import os
from ctypes import CDLL
from ctypes.util import find_library

CDLL(find_library("gtk4-layer-shell") or "libgtk4-layer-shell.so.0")

import gi
gi.require_version("Gdk", "4.0")
gi.require_version("Gtk", "4.0")
gi.require_version("Gtk4LayerShell", "1.0")
gi.require_version("WebKit", "6.0")

from gi.repository import Gdk, Gtk, Gtk4LayerShell as LayerShell, WebKit

GTK_CSS = """
window.todoist-widget {
    background-color: transparent;
}
.widget-frame {
    border-radius: 16px;
    border: 1px solid rgba(255, 255, 255, 0.12);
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


def on_activate(app):
    css_provider = Gtk.CssProvider()
    css_provider.load_from_string(GTK_CSS)
    Gtk.StyleContext.add_provider_for_display(
        Gdk.Display.get_default(),
        css_provider,
        Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
    )

    win = Gtk.ApplicationWindow(application=app)
    win.add_css_class("todoist-widget")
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

    frame = Gtk.Box()
    frame.add_css_class("widget-frame")
    frame.set_overflow(Gtk.Overflow.HIDDEN)
    frame.append(webview)

    win.set_child(frame)
    win.present()


if __name__ == "__main__":
    app = Gtk.Application(application_id="dev.local.todoist-desktop-widget")
    app.connect("activate", on_activate)
    app.run(None)
