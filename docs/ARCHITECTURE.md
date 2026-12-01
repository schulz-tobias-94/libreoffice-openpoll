# Architecture

## Components

- **LibreOffice extension**: `extension/main.py` registers a UNO job and creates a rectangle on the current slide. The shape's name contains `DirectPoll:` followed by a HTTPS DirectPoll results URL. The extension does not launch external processes.
- **Windows companion**: `platforms/windows/Program.cs` runs a WinForms UI and WebView2 overlay. It starts LibreOffice with a randomly named local UNO pipe, then launches LibreOffice's bundled Python with the fixed monitor file. The monitor is started by the companion, not by Office.
- **UNO adapter**: `platforms/windows/uno_monitor.py` connects using UNO, identifies a running full-screen presentation, reads the first matching top-level rectangle, and emits newline-delimited JSON on stdout about every 200 ms. Closing stdin signals shutdown. If an observed LibreOffice session no longer has frames or documents, it can request normal, vetoable desktop termination. It releases its own bridges on exit. Only the helper itself may be killed as a timeout fallback, never LibreOffice.
- **Installer**: `platforms/windows/DirectPollImpress-Lightweight.iss` installs the framework-dependent application per user and optionally registers the OXT through `unopkg`. It checks .NET Desktop Runtime, WebView2 and LibreOffice at installation time.

## Integration protocol

The placeholder format and monitor message format are the intended cross-platform contract. Keep those stable so Windows and future Linux companions can consume the same ODP presentations.

Example monitor state (illustrative, not a working poll):

```json
{"Slide":2,"Url":"https://directpoll.com/r?EXAMPLE","Display":2,"PageWidth":28000,"PageHeight":15750,"X":2800,"Y":3150,"Width":22400,"Height":11025}
```

`Slide` is one-based; 0 means no active slide, -1 indicates an error. When no poll applies, the `Url` field may be absent. `Display` is the LibreOffice presentation display property; Windows maps 0 to a secondary screen if one exists, otherwise the primary screen. Geometry is in UNO hundredths of a millimeter. The companion scales it to the full-screen display while preserving the slide aspect ratio and letterboxing. Messages may also contain `Error` or `SessionStatus`. See the actual helper and `SlideState` class for implementation details.

## Security boundaries

The current design validates the initial result URL as HTTPS on directpoll.com with `/r` and a query. WebView2 restricts top-level navigation, denies permission requests, blocks downloads and new windows, and disables host objects and web messages. This is not a formal security audit or a guarantee about website content. The local UNO pipe is unique per session but is not an authentication boundary; never expose UNO to a network. The helper is included as readable source. No dynamic script generation, execution-policy override or antivirus exclusions are required. The installer may invoke LibreOffice's normal extension registration program. Keep runtimes updated.

## Cross-platform strategy

The existing Windows helper remains in the Windows directory to preserve the tested project layout. A future Linux implementation can extract its portable UNO protocol logic into a shared module, adapt connection/startup behavior, and use a Linux-native web renderer and window manager integration. Do not attempt to run WinForms or WebView2 natively on Linux. See the Linux roadmap.
