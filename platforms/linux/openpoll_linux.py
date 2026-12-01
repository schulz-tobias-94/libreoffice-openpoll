"""Experimental LibreOffice OpenPoll companion for Linux/X11."""
import json
import math
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import threading
import uuid
from urllib.parse import urlsplit

from x11_visibility import PresentationVisibility

ROOT = Path(__file__).resolve().parents[2]
MONITOR = ROOT / "platforms" / "windows" / "uno_monitor.py"


def valid_url(url):
    """Match the shared UNO monitor's DirectPoll result URL policy."""
    if not isinstance(url, str):
        return False
    try:
        p = urlsplit(url)
        return (p.scheme == "https" and p.netloc.lower() == "directpoll.com"
                and p.path == "/r" and bool(p.query)
                and not any(c.isspace() for c in url))
    except ValueError:
        return False


def overlay_geometry(state, screen):
    """Map UNO slide coordinates to an X11 monitor, with letterboxing."""
    sx, sy, sw, sh = screen
    pw, ph = (state[k] for k in ("PageWidth", "PageHeight"))
    x, y, w, h = (state[k] for k in ("X", "Y", "Width", "Height"))
    if not all(isinstance(v, (int, float)) and math.isfinite(v)
               for v in (sx, sy, sw, sh, pw, ph, x, y, w, h)):
        raise ValueError("Invalid slide geometry")
    if min(sw, sh, pw, ph, w, h) <= 0:
        raise ValueError("Non-positive dimensions")
    scale = min(sw / pw, sh / ph)
    left = sx + (sw - pw * scale) / 2
    top = sy + (sh - ph * scale) / 2
    # Clip to the actual slide rather than obscure adjacent screen areas.
    x1, y1 = max(0, x), max(0, y)
    x2, y2 = min(pw, x + w), min(ph, y + h)
    if x2 <= x1 or y2 <= y1:
        raise ValueError("Poll lies outside slide")
    return (round(left + x1 * scale), round(top + y1 * scale),
            max(1, round((x2 - x1) * scale)),
            max(1, round((y2 - y1) * scale)))


def office_running():
    """Avoid attaching to an existing LibreOffice session by accident."""
    for proc in Path("/proc").iterdir():
        if not proc.name.isdecimal():
            continue
        try:
            if (proc.stat().st_uid == os.getuid()
                    and (proc / "comm").read_text().strip() in
                    ("soffice", "soffice.bin")):
                return True
        except OSError:
            continue
    return False


class Overlay:
    def __init__(self, Gtk, Gdk, GLib, WebKit2, display, visibility):
        self.Gdk, self.GLib, self.WebKit2 = Gdk, GLib, WebKit2
        self.display = display
        self.visibility = visibility
        self.current_url = None
        self.last_geometry = None
        self.last_status = None
        self.state = {}
        # X11 unmanaged popup: a managed ABOVE window is below a focused
        # fullscreen slideshow on some window managers (e.g. Openbox).
        self.window = Gtk.Window(type=Gtk.WindowType.POPUP)
        self.window.set_title("OpenPoll Linux")
        self.window.set_decorated(False)
        self.window.set_keep_above(True)
        self.window.set_accept_focus(False)
        self.window.set_focus_on_map(False)
        self.window.set_skip_taskbar_hint(True)
        self.window.set_skip_pager_hint(True)

        self.webview = WebKit2.WebView.new_with_context(
            WebKit2.WebContext.new_ephemeral())
        self.window.add(self.webview)
        self.webview.connect("decide-policy", self.navigation)
        self.webview.connect("permission-request", self.deny_permission)
        self.webview.get_context().connect(
            "download-started", lambda context, download: download.cancel())

    def navigation(self, view, decision, kind):
        types = self.WebKit2.PolicyDecisionType
        if kind == types.NEW_WINDOW_ACTION:
            decision.ignore()
            return True
        if kind == types.NAVIGATION_ACTION:
            uri = decision.get_navigation_action().get_request().get_uri()
            if not valid_url(uri):
                decision.ignore()
                return True
        return False

    @staticmethod
    def deny_permission(view, request):
        request.deny()
        return True

    def hide(self):
        self.window.hide()
        self.last_geometry = None

    def update(self, state):
        self.state = state
        status = state.get("Error") or state.get("SessionStatus")
        if status != self.last_status:
            if status:
                print("UNO:", status, flush=True)
            self.last_status = status
        url = state.get("Url")
        if (state.get("Slide", 0) <= 0 or not valid_url(url)
                or not self.visibility.active()):
            self.hide()
            return False
        # First prototype is explicitly single-display. Do not guess the
        # mapping of Impress display IDs to GDK monitor IDs yet.
        if self.display.get_n_monitors() != 1:
            self.hide()
            return False
        screen = self.display.get_primary_monitor() or self.display.get_monitor(0)
        if screen is None:
            self.hide()
            return False
        rect = screen.get_geometry()
        try:
            geometry = overlay_geometry(
                state, (rect.x, rect.y, rect.width, rect.height))
        except (KeyError, ValueError, TypeError, OverflowError):
            self.hide()
            return False
        if url != self.current_url:
            self.webview.load_uri(url)
            self.current_url = url
        if geometry != self.last_geometry:
            x, y, w, h = geometry
            self.window.move(x, y)
            self.window.resize(w, h)
            self.window.show_all()
            self.window.move(x, y)
            # Retain the delayed raise used in the successful prototype.
            self.GLib.timeout_add(250, self.raise_if_visible)
            self.last_geometry = geometry
            print("Overlay:", geometry, flush=True)
        return False

    def raise_if_visible(self):
        if self.window.get_visible():
            if not self.visibility.active():
                self.hide()
            elif self.window.get_window() is not None:
                self.window.get_window().raise_()
                self.Gdk.flush()
        return False


def stop_monitor(monitor):
    """Signal EOF; terminate only our own helper if it fails to exit."""
    if monitor is None:
        return
    try:
        monitor.stdin.close()
    except OSError:
        pass
    try:
        monitor.wait(timeout=5)
    except subprocess.TimeoutExpired:
        monitor.terminate()
        try:
            monitor.wait(timeout=2)
        except subprocess.TimeoutExpired:
            monitor.kill()
            monitor.wait()
    finally:
        monitor.stdout.close()


def main():
    if not os.environ.get("DISPLAY"):
        print("OpenPoll requires an X11 display.", file=sys.stderr)
        return 1
    if os.environ.get("XDG_SESSION_TYPE", "").lower() == "wayland":
        print("Native Wayland sessions are not supported yet. Use X11.",
              file=sys.stderr)
        return 1
    if not MONITOR.is_file() or shutil.which("libreoffice") is None:
        print("LibreOffice or the shared UNO helper is missing.", file=sys.stderr)
        return 1
    if office_running():
        print("Save your documents and close all LibreOffice windows first.",
              file=sys.stderr)
        return 1

    # Only affect this process and its children, never system configuration.
    os.environ["GDK_BACKEND"] = "x11"
    try:
        import uno  # Verify the system Python can import UNO.
        import gi
        gi.require_version("Gtk", "3.0")
        gi.require_version("WebKit2", "4.1")
        from gi.repository import Gtk, Gdk, GLib, WebKit2
    except (ImportError, ValueError) as exc:
        print("Missing Ubuntu dependencies:", exc, file=sys.stderr)
        return 1
    if not Gtk.init_check()[0]:
        print("Could not initialize GTK on this X11 display.", file=sys.stderr)
        return 1
    display = Gdk.Display.get_default()
    if display is None or display.get_n_monitors() != 1:
        print("This prototype requires a single X11 monitor.", file=sys.stderr)
        return 1

    try:
        visibility = PresentationVisibility()
    except (ImportError, OSError, RuntimeError) as exc:
        print("Cannot initialize X11 visibility checks:", exc, file=sys.stderr)
        return 1
    overlay = Overlay(Gtk, Gdk, GLib, WebKit2, display, visibility)
    pipe = "OpenPoll_" + uuid.uuid4().hex
    office_env = dict(os.environ, SAL_USE_VCLPLUGIN="gen")
    monitor = None
    stopping = threading.Event()

    def quit_app(*args):
        stopping.set()
        overlay.hide()
        if Gtk.main_level():
            Gtk.main_quit()
        return False

    def read_monitor():
        try:
            for line in monitor.stdout:
                if stopping.is_set():
                    break
                try:
                    state = json.loads(line)
                except ValueError:
                    continue
                if isinstance(state, dict):
                    GLib.idle_add(overlay.update, state)
        finally:
            if not stopping.is_set():
                GLib.idle_add(quit_app)

    try:
        subprocess.Popen(
            ["libreoffice", "--impress", "--accept=pipe,name=" + pipe + ";urp;"],
            env=office_env)
        monitor = subprocess.Popen(
            [sys.executable, str(MONITOR), pipe],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            text=True, encoding="utf-8")
        overlay.window.connect("destroy", quit_app)
        for sig in (signal.SIGINT, signal.SIGTERM):
            GLib.unix_signal_add(GLib.PRIORITY_DEFAULT, sig, quit_app)
        threading.Thread(target=read_monitor, daemon=True).start()
        print("OpenPoll Linux ready (experimental X11, single monitor).",
              flush=True)
        Gtk.main()
    except OSError as exc:
        print("Could not start OpenPoll:", exc, file=sys.stderr)
        return 1
    finally:
        stopping.set()
        overlay.hide()
        try:
            stop_monitor(monitor)
        finally:
            visibility.close()
    return 0


if __name__ == "__main__":
    if "--desktop" in sys.argv[1:]:
        # A graphical launcher has no terminal; surface startup failures.
        import contextlib
        import io
        errors = io.StringIO()
        with contextlib.redirect_stderr(errors):
            result = main()
        if result:
            message = errors.getvalue().strip() or "OpenPoll could not start."
            try:
                import gi
                gi.require_version("Gtk", "3.0")
                from gi.repository import Gtk
                if Gtk.init_check()[0]:
                    dialog = Gtk.MessageDialog(
                        message_type=Gtk.MessageType.ERROR,
                        buttons=Gtk.ButtonsType.CLOSE,
                        text="LibreOffice OpenPoll could not start")
                    dialog.format_secondary_text(message)
                    dialog.run()
                    dialog.destroy()
            except (ImportError, ValueError, RuntimeError):
                pass
        sys.exit(result)
    sys.exit(main())
