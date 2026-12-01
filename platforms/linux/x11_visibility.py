"""Read-only EWMH checks for an unmanaged X11 presentation overlay."""
import os
from pathlib import Path


def is_local_office(pid):
    """Recognize a local LibreOffice process owned by the current user."""
    if not isinstance(pid, int) or pid <= 0:
        return False
    proc = Path("/proc") / str(pid)
    try:
        return (proc.stat().st_uid == os.getuid()
                and (proc / "comm").read_text().strip()
                in ("soffice", "soffice.bin"))
    except OSError:
        return False


class PresentationVisibility:
    """Fail closed if the active window cannot be verified.

    UNO confirms that a poll slide is active; EWMH additionally confirms that
    a visible LibreOffice fullscreen window is foreground on this X display.
    This is a desktop visibility heuristic, not a security boundary.
    """

    def __init__(self):
        # Lazy import keeps the geometry and URL tests independent of Xlib.
        from Xlib import X, Xatom, display, error
        self.X, self.Xatom, self.error = X, Xatom, error
        try:
            self.connection = display.Display()
        except (error.DisplayError, OSError) as exc:
            raise RuntimeError("Unable to connect to the X11 display") from exc
        try:
            self.root = self.connection.screen().root
            self.atoms = {
                name: self.connection.intern_atom(name)
                for name in (
                    "_NET_ACTIVE_WINDOW", "_NET_SHOWING_DESKTOP",
                    "_NET_WM_STATE", "_NET_WM_STATE_FULLSCREEN",
                    "_NET_WM_STATE_HIDDEN", "_NET_WM_PID",
                )
            }
        except Exception:
            self.connection.close()
            raise

    def _values(self, window, name, kind):
        prop = window.get_full_property(self.atoms[name], kind)
        if prop is None or prop.format != 32:
            return ()
        return tuple(prop.value)

    def active(self):
        try:
            showing_desktop = self._values(
                self.root, "_NET_SHOWING_DESKTOP", self.Xatom.CARDINAL)
            if showing_desktop and showing_desktop != (0,):
                return False
            active = self._values(
                self.root, "_NET_ACTIVE_WINDOW", self.Xatom.WINDOW)
            if len(active) != 1 or active[0] == 0:
                return False
            window = self.connection.create_resource_object("window", active[0])
            if window.get_attributes().map_state != self.X.IsViewable:
                return False
            states = self._values(window, "_NET_WM_STATE", self.Xatom.ATOM)
            if (self.atoms["_NET_WM_STATE_FULLSCREEN"] not in states
                    or self.atoms["_NET_WM_STATE_HIDDEN"] in states):
                return False
            pids = self._values(window, "_NET_WM_PID", self.Xatom.CARDINAL)
            return len(pids) == 1 and is_local_office(pids[0])
        except (self.error.XError, self.error.DisplayError, OSError):
            # A window can disappear between two property queries.
            return False

    def close(self):
        try:
            self.connection.close()
        except (self.error.DisplayError, OSError):
            pass
