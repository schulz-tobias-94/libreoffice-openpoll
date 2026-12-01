# Linux / Ubuntu — planned

No Linux companion, binary, package or CI job exists yet. This directory reserves a clear location for future implementation. The Windows build remains independent.

Proposed investigation (not a commitment to a specific toolkit):

- Test the existing Python/UNO insertion extension on Ubuntu LibreOffice and confirm the same `DirectPoll:` placeholder format.
- Use distro-provided LibreOffice/Python UNO (e.g. `python3-uno` on compatible Ubuntu installations); identify packaging and sandbox differences for deb, Snap and Flatpak.
- Evaluate GTK/WebKitGTK or Qt WebEngine for an embedded browser overlay, focusing on runtime dependencies, updates and compatibility with DirectPoll.
- Implement the same JSON slide-state contract and graceful local UNO connection lifecycle; share code only after Windows regression tests pass.
- Test X11 and Wayland separately. Wayland compositors generally restrict global window placement and always-on-top behavior; seamless overlay may require a compositor-specific solution or a different architecture. Do not promise parity until validated.
- Test slide geometry, mixed display scaling, projector switching, keyboard focus, and hidden windows.
- Choose packaging after feasibility is established, starting with an Ubuntu `.deb` and a documented dependency list. Consider other distributions later.

Acceptance criteria: installation/uninstallation without reducing system security, live results and correct overlay geometry, no presenter focus disruption, clean shutdown, and compatibility with Windows-authored `.odp` presentations. The Windows-only GitHub release must not include a Linux download until there is a tested Linux build.
