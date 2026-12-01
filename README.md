# LibreOffice OpenPoll

Live DirectPoll voting results in LibreOffice Impress presentations.

LibreOffice OpenPoll is an independent integration that displays a live [DirectPoll](https://directpoll.com/) results page over a resizable placeholder in a full-screen LibreOffice Impress slideshow. It follows slide changes and the selected presentation monitor, so the presenter can stay in Impress while the audience votes on their phones.

**Current release target: v0.3.2 · Windows x64**  
**Linux / Ubuntu: experimental X11 development branch; installer awaiting native validation.**

## Download and install

The current Windows application and installer retain the name **DirectPoll Impress** for compatibility. OpenPoll currently supports DirectPoll only.

Open [GitHub Releases](https://github.com/schulz-tobias-94/libreoffice-openpoll/releases) and download `DirectPollImpress-Setup-0.3.2-x64-Lightweight.exe` from the v0.3.2 release assets once published. The ZIP labelled “Source code” is for developers, not the installer.

Requirements:

- Windows x64, Windows 10 version 1809 or later / Windows 11 (tested on Windows 11; other versions need validation).
- 64-bit LibreOffice Impress with bundled Python/UNO, installed in the standard Program Files location.
- Microsoft Edge WebView2 Runtime ([official download](https://developer.microsoft.com/microsoft-edge/webview2/)).
- [.NET 10 Desktop Runtime for Windows x64](https://dotnet.microsoft.com/en-us/download/dotnet/10.0) (includes the standard .NET Runtime; neither the SDK nor a separate core runtime installer is needed).
- Internet access for DirectPoll and an active poll.

Close LibreOffice before running Setup. If the .NET Desktop Runtime is missing, Setup offers the official Microsoft download. Select the optional LibreOffice menu installation task on first installation. See the [installation and user guide](docs/USER-GUIDE.md) for detailed instructions and troubleshooting.

## Quick start

1. Open **DirectPoll Impress** from the Windows Start menu and click **Start Impress**.
2. Open or create an `.odp` presentation. Create a poll on DirectPoll and copy its **Result link** (not the Vote or Cockpit link).
3. In Impress choose **DirectPoll → Insert DirectPoll...**, paste the result URL and resize or move the new rectangle.
4. Start the slideshow with **F5**. Start the poll in the DirectPoll cockpit and invite the audience to vote. The overlay appears on slides with a poll and disappears on ordinary slides.

Use a separate poll slide for each result URL as needed. Save the `.odp` file to retain the placeholders.

## Features and status

| Feature | Status |
| --- | --- |
| Live voting / results and QR code | Tested |
| Native menu for inserting placeholders | Tested |
| Position and size set in the slide | Tested |
| Different polls on different slides | Tested |
| Full-screen slide changes and dual-monitor display | Tested |
| Standalone companion, startup / shutdown | Tested |
| Lightweight Windows installer and uninstaller | Tested |
| Independent Windows installation with missing .NET Desktop Runtime | Tested with v0.3.1 |
| Linux / Ubuntu companion and installer | Experimental; nested X11 prototype tested, native package validation pending |

The lightweight application folder was measured at 1.9 MB and the installed application at approximately 3 MB on the development machine, excluding shared system runtimes. The v0.3.2 installer changes the runtime download link and guidance, not the companion code. The revised installer should be smoke-tested before publication.

## How it works

The shared LibreOffice extension inserts a normal rectangle whose object name stores the result URL. A Windows C# companion launches Impress and a bundled Python/UNO monitor using a unique local named pipe. It places a borderless WebView2 window over that rectangle during a full-screen slideshow. It does not embed a native browser object into the ODP file.

No PowerShell execution-policy override or antivirus exception is required for the current design. The extension itself does not launch external programs. The application is unsigned; do not bypass security software if it reports a block.

Limitations: one top-level poll rectangle per slide; full-screen slideshow only; standard LibreOffice install path; display numbering assumes matching monitor order. In some Impress builds, repeated Presenter Console display exchange may fail even without the companion. Poll links stored in presentations are visible to recipients. Exported PDFs or static slides will not contain live results.

## Development

- [`extension/`](extension/): Python/UNO menu extension source and metadata.
- [`platforms/windows/`](platforms/windows/): C# companion, Python monitor, and Inno Setup project.
- [`platforms/linux/`](platforms/linux/): experimental GTK/WebKitGTK companion, Ubuntu package builder and test instructions.
- [`tools/`](tools/): reproducible extension packaging helper.
- [`docs/`](docs/): user guide, architecture, development and release instructions.

See [build instructions](docs/BUILD.md), [architecture](docs/ARCHITECTURE.md), [Linux roadmap](platforms/linux/README.md), [contributing](CONTRIBUTING.md) and [changelog](CHANGELOG.md).

## License and affiliation

MIT License (see [LICENSE](LICENSE)). Third-party runtimes, tools and services retain their own licenses and terms. This independent project is not affiliated with or endorsed by DirectPoll, The Document Foundation, or Microsoft. Product names identify the services and software used.
