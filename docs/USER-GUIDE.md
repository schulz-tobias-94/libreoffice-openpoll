# User guide

## Install on Windows

The current companion and installer are named DirectPoll Impress.

Download the Windows x64 lightweight installer from the repository Releases section. Save your work and close Impress, Writer, Calc and the companion before installing. The installer installs for the current user, normally under `%LOCALAPPDATA%\Programs\DirectPoll Impress`.

If Setup reports a missing .NET prerequisite, install **.NET 10 Desktop Runtime — Windows x64** from Microsoft's official .NET download page. The desktop installer includes the standard runtime. Run the downloaded installer, return to Setup and click Install again. The runtime installer may require administrator approval; the DirectPoll installer itself does not. Install WebView2 Runtime and LibreOffice with Python/UNO if necessary. Neither .NET SDK nor Inno Setup is required for users.

On first installation select the optional LibreOffice DirectPoll menu task. If the menu is missing, close LibreOffice, then manually add `Extension\DirectPoll-Impress-Menu.oxt` from the installation directory through LibreOffice **Tools → Extension Manager → Add…** and restart. Do not select automatic registration if the menu is already installed.

The installer and application are unsigned. Keep security software enabled; if blocked, stop and report the detection. Do not disable protection or add exclusions.

## Prepare a presentation

1. Create your poll at [DirectPoll](https://directpoll.com/).
2. Copy the **Result link** (`https://directpoll.com/r?...`). The Vote link is for the audience; the Cockpit link is private and is used by the moderator.
3. Start the companion from the Windows Start menu, click **Start Impress** and open your `.odp` presentation.
4. Choose **DirectPoll → Insert DirectPoll...**. Paste the result link and click Insert.
5. Move or resize the rectangle. Save your presentation. Repeat on other slides if desired; only one top-level placeholder per slide is supported.

Alternative: create an ordinary rectangle and set its object name to `DirectPoll:https://directpoll.com/r?...` using your actual result link. Avoid grouping the rectangle or using it on a master slide.

## Present

Press F5 to start a full-screen slideshow. The overlay appears automatically when the slideshow reaches a poll slide. Use the DirectPoll cockpit to start and manage voting; the audience can use the QR code or Vote link. Results update through DirectPoll itself. Navigate to ordinary slides to hide the overlay. When using a projector, choose the presentation display in Impress. The companion reads that setting dynamically.

Keep the companion running throughout. End the slideshow and close LibreOffice when finished, then close the companion. To restart, launch the companion again. It waits briefly for previous Office processes; if still running, save and close all LibreOffice windows and retry. Never force-close an application with unsaved work.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| Installer still requests .NET | Run `& "$env:ProgramFiles\dotnet\dotnet.exe" --list-runtimes` in PowerShell. Both `Microsoft.NETCore.App 10.0.x` and `Microsoft.WindowsDesktop.App 10.0.x` should appear. Install Desktop Runtime x64, not just .NET Runtime. |
| No DirectPoll menu | Install the bundled OXT from the Extension folder; restart LibreOffice. |
| No overlay | Start Impress through the companion, use F5, check the exact object-name prefix and the result URL. |
| Only QR code shown | Start the poll from the DirectPoll cockpit. |
| Wrong monitor | Check Impress slideshow display settings, Windows Extend mode, and report monitor arrangement/scaling. |
| Exchange displays only once | Test Impress without the companion; this behavior has also been observed independently. |
| Office still running | Close all Office applications and retry; wait briefly for shutdown. |
| Security warning | Stop and report the exact detection and app version. Do not bypass it. |

## Remove or update

Close both applications. Uninstall through Windows Settings → Apps → Installed apps → DirectPoll Impress. The independent menu extension, presentations and browser data are retained. Remove the menu separately in LibreOffice Extension Manager if desired. Browser data is stored in `%LOCALAPPDATA%\DirectPollImpress\CSharpCompanionBrowserData`; after closing the companion, you may remove that folder if you want to delete its local browsing data.

Uninstall an earlier self-contained release before installing the lightweight release to avoid retaining old runtime files.

## Privacy and limitations

DirectPoll receives requests from the WebView2 browser and the audience's devices. This integration is not a poll hosting service. Result URLs are stored in the ODP shape names; anyone receiving a presentation can inspect those names. Never publish private cockpit URLs or real poll links in issue reports. Presentations will show placeholders without the companion. Full-screen live results are not part of static PDF or video exports; screen recording behavior depends on the capture method.
