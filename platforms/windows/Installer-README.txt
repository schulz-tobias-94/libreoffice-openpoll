DIRECTPOLL IMPRESS - Windows installer lightweight prototype 0.3.2

BUILD (development computer only)
Copy all three files from this archive beside DirectPollImpress.csproj in the
DirectPoll-CSharp-Lifecycle project. The previously published Windows x64 build
must exist under bin\Lightweight\, including
DirectPollImpress.exe, uno_monitor.py and the WebView2 libraries and runtime configuration.
Open DirectPollImpress-Lightweight.iss in Inno Setup Compiler and choose Build > Compile.
Output: InstallerOutput\DirectPollImpress-Setup-0.3.2-x64-Lightweight.exe

INSTALL
Save and close LibreOffice and the companion before running Setup. Installs
for the current user, normally into %LOCALAPPDATA%\Programs\DirectPoll Impress.
LibreOffice with Python/UNO in the standard 64-bit Program Files location and
Microsoft Edge WebView2 Runtime are required. Microsoft .NET 10 Desktop Runtime (Windows x64) is also required. No SDK is needed.
If missing, Setup opens the official Microsoft download page specifically for
the .NET 10.0.15 Desktop Runtime (Windows x64):
https://dotnet.microsoft.com/en-us/download/dotnet/thank-you/runtime-desktop-10.0.15-windows-x64-installer
The Desktop Runtime includes the standard .NET Runtime. Run the downloaded
installer, return to Setup and click Install again. The link targets the tested
10.0.15 release; maintainers should update it for later security releases. Runtime
installation may require administrator approval; Setup itself is per user.
Uninstall any earlier self-contained DirectPoll Impress version first so old
runtime files do not remain in the installation directory.
Setup does not automatically download or execute prerequisites, elevate, change security settings or
launch scripts from LibreOffice. The installer and application are unsigned.

The native menu extension is bundled. Select the optional menu task only if
it is not already installed. Setup uses LibreOffice's own unopkg add command
without forcing replacement. If necessary, manually add the bundled .oxt from
the Extension subfolder via LibreOffice's Extension Manager.

USAGE
Open DirectPoll Impress from the Start menu; click Start Impress and open your
presentation. Use the DirectPoll menu to insert a poll, then F5 to present.

UNINSTALL
Close LibreOffice and DirectPoll Impress, then uninstall the companion via
Windows Installed apps. The menu is independent and can be removed separately
via LibreOffice Extension Manager. Presentations and browser data are retained.

TEST STATUS
The 0.3.1 lightweight installer and application were tested on two computers,
including a missing Desktop Runtime scenario. The updated 0.3.2 download link
and installer build have not yet been tested on Windows. Do not bypass security warnings.
