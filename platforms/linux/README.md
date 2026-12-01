# Linux / Ubuntu — experimental X11 prototype

This branch contains an initial Python / GTK 3 / WebKitGTK companion for Linux.
The Windows release remains unchanged. No Linux release or .deb installer is
available yet.

## What has been tested

Ubuntu 24.04.5 under WSL2, LibreOffice 24.2.7.2:

- The shared Impress insertion extension creates compatible DirectPoll rectangles.
- The existing UNO monitor detects full-screen slides, result URLs and geometry.
- WebKitGTK renders DirectPoll.
- The original GTK prototype shows/hides its popup on poll slides. A normal
  always-on-top managed window remained below the fullscreen presentation;
  switching to an unmanaged GTK popup worked in Xephyr + Openbox.
- Direct WSLg window stacking was not reliable with the managed overlay.

The reorganized companion and all six initial unit tests passed in Xephyr +
Openbox, including forward/backward navigation and Escape. Show-desktop mode
exposed a lingering unmanaged popup; this revision adds a visibility check.
The new focus behavior still needs regression testing. These findings do not
establish native Ubuntu, Wayland or multi-monitor compatibility.

## Development dependencies (Ubuntu 24.04)

```bash
sudo apt install libreoffice-impress python3-uno python3-gi gir1.2-gtk-3.0 gir1.2-webkit2-4.1 python3-xlib
```

Use the distribution's /usr/bin/python3, not a virtual environment that cannot
import UNO or GTK. Build the shared extension from the repository root:

```bash
python3 tools/package_extension.py --output platforms/linux/DirectPoll-Impress-Menu.oxt
```

Close LibreOffice, then register it once as the current user with
`unopkg add platforms/linux/DirectPoll-Impress-Menu.oxt`.
Do not use sudo for per-user registration.

## Run

Save and close all LibreOffice documents first. In a single-monitor X11 session,
from the repository root:

```bash
/usr/bin/python3 platforms/linux/openpoll_linux.py
```

Open an ODP with a DirectPoll placeholder (or insert one via the DirectPoll
menu), start a full-screen slideshow with F5, and navigate to the poll slide.
Close LibreOffice to end the companion session, or use Ctrl+C in the terminal
to stop the companion.

The companion starts LibreOffice with a unique local UNO pipe and reuses the
existing monitor at platforms/windows/uno_monitor.py. The path is intentional
for now: do not move or duplicate the tested Windows helper until a shared
module can be introduced with regression coverage. The generic X11 LibreOffice
backend is selected only for the launched session.

## Optional WSL development test

Xephyr and Openbox are development-only tools, not application dependencies.
With an existing nested desktop running on display :1:

```bash
DISPLAY=:1 /usr/bin/python3 platforms/linux/openpoll_linux.py
```

No WSL-specific workaround is included in the companion.

## Current limitations

- Experimental, single-monitor X11 only. The companion refuses native Wayland
  sessions and multi-monitor setups rather than guessing display coordinates.
- One poll placeholder per full-screen slide, as in the Windows release.
- The unmanaged popup is not governed by normal window-manager stacking.
  The companion now checks EWMH active-window, fullscreen, hidden, PID and
  show-desktop properties on each UNO update (normally every 200 ms). Missing
  or unverifiable active-window metadata keeps the popup hidden. This requires
  an EWMH-compatible X11 window manager and still needs GUI validation; it is
  not a security boundary or an exact UNO-to-X11 window identity mapping.
- GTK and the generic LibreOffice backend must be tested on native Ubuntu.
- Mixed DPI, multi-monitor detection, presenter console, and shutdown/restart
  regression testing remain outstanding.
- The browser is ephemeral, validates navigation URLs, and denies permission
  requests, new windows and downloads. This is not a security audit. Keep the
  operating system and WebKitGTK updated.

## Unit tests

```bash
/usr/bin/python3 -m unittest discover -s platforms/linux -p 'test_*.py'
```

These cover URL checks and slide geometry; they do not replace GUI testing.

## Roadmap

1. Verify focus-aware hiding and restoration, including show-desktop mode.
2. Improve browser failure handling and test startup/shutdown.
3. Validate native Ubuntu X11 and implement monitor/display mapping.
4. Add a user-facing launcher and test lifecycle handling.
5. Investigate Wayland separately; do not assume XWayland gives native placement.
6. Package and test an Ubuntu .deb, then publish a Linux release.

Acceptance criteria: safe installation/uninstallation, correct live poll geometry
and visibility, no presenter focus disruption, clean shutdown, and compatibility
with Windows-authored ODP presentations.
