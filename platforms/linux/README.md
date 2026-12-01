# Linux / Ubuntu — experimental X11 prototype

This branch contains an initial Python / GTK 3 / WebKitGTK companion for Linux.
The Windows release remains unchanged. An experimental Ubuntu .deb can be built
from this branch; it has not yet been validated on native Ubuntu.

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
Focus-aware hiding and restoration passed in Xephyr + Openbox, as did normal
shutdown (terminal returned and no matching LibreOffice, UNO, companion or
WebKit processes remained). These findings do not establish native Ubuntu,
Wayland or multi-monitor compatibility.

## Experimental installer (Ubuntu 24.04 X11)

Build from the repository root on Ubuntu/Debian, without sudo:

```bash
/usr/bin/python3 platforms/linux/build_deb.py
```

The installer is written to `dist/libreoffice-openpoll_0.4.0~alpha1_all.deb`.
It is unsigned and intended for local testing, not a stable release.
Copy that file to the target Ubuntu machine. Save and close LibreOffice,
then install using the local package path (APT resolves dependencies):

```bash
sudo apt install ./libreoffice-openpoll_0.4.0~alpha1_all.deb
```

Use the distribution's APT-managed LibreOffice, not a Snap or Flatpak.
At the login screen select an Xorg session (on Ubuntu 24.04, "Ubuntu on Xorg")
and use one monitor. Launch **LibreOffice OpenPoll** from the applications
menu, or run `libreoffice-openpoll` from a terminal for diagnostics.
The DirectPoll menu extension is bundled under LibreOffice's system extension
directory; it should be discovered on LibreOffice startup. No individual user
profile is edited by the installer. If you previously installed the
development OXT, remove that user-installed copy via Extension Manager first
to avoid shadowing the packaged copy.

For acceptance testing on native Ubuntu, check installation and dependency
resolution, the application menu, the DirectPoll insertion menu, live poll
position and rendering, keyboard navigation, focus changes, closing and
relaunching the companion, and uninstall. To remove (close LibreOffice first):

```bash
sudo apt remove libreoffice-openpoll
```

After removal, restart LibreOffice and confirm the packaged extension menu
and application launcher are gone. A separately installed user extension is
not removed. Presentations, LibreOffice profiles, and shared dependencies are
not deleted by this package. The build uses dpkg-deb with root-owned payload
metadata and does not execute root maintainer scripts. Bundled-extension
registration/removal and graphical launcher behavior require native testing.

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
  an EWMH-compatible X11 window manager and still needs native GUI validation; it is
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

1. Validate the experimental .deb on native Ubuntu X11, including removal.
2. Improve browser failure handling and test additional startup/shutdown cases.
3. Implement monitor/display mapping and test mixed DPI.
4. Investigate Wayland separately; do not assume XWayland gives native placement.
5. Publish a Linux pre-release after validation.

Acceptance criteria: safe installation/uninstallation, correct live poll geometry
and visibility, no presenter focus disruption, clean shutdown, and compatibility
with Windows-authored ODP presentations.
