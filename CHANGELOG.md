# Changelog

## v0.3.2 — release candidate

- Clarify Desktop Runtime prerequisite and offer a direct Microsoft Desktop Runtime x64 download link (10.0.15).
- Prepare source repository, user/build/release documentation and Linux roadmap; no change to the tested C# or UNO application logic.

## v0.3.1 — lightweight installer

- Framework-dependent .NET 10 build; application files measured at 1.9 MB, approximately 3 MB installed on the development machine.
- Detect required core and desktop runtimes; offer the official Microsoft download.
- Successfully tested on a second Windows computer after installing the correct Desktop Runtime.

## v0.3.0 — Windows installer

- C# WebView2 companion, local named-pipe UNO communication and graceful Office session shutdown.
- Native menu integration via independent extension v0.1.0; optional installer registration.
- Self-contained Windows x64 build and per-user Inno Setup installer; installation and removal tested.
- Earlier experimental Office-launched PowerShell extension v0.2.0 was abandoned following a behavioral security detection; it is not part of this source distribution.
