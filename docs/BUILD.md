# Build from source (Windows x64)

Install Git, .NET 10 SDK x64, LibreOffice with Python/UNO, Microsoft Edge WebView2 Runtime, and Inno Setup (7 was used for development). Inno Setup and the .NET SDK are needed only to build. Use official downloads. Close any running LibreOffice sessions before testing. No execution-policy override is necessary.

From the repository root in PowerShell, create the OXT using LibreOffice's Python (or another standard Python 3 interpreter):

```powershell
& "$env:ProgramFiles\LibreOffice\program\python.exe" tools\package_extension.py
```

The output is `platforms/windows/DirectPoll-Impress-Menu.oxt`. The packaging helper uses only Python's standard library. The OXT contains the same menu source as the tested 0.1.0 package; test the rebuilt OXT before release.

Move to the Windows project directory:

```powershell
cd platforms\windows
```

For development, run:

```powershell
dotnet run --project DirectPollImpress.csproj
```

For the lightweight release, publish to a clean output directory (use a new clone or remove only old generated files after checking them):

```powershell
dotnet publish DirectPollImpress.csproj -c Release -r win-x64 --self-contained false -o bin\Lightweight
```

Test `bin\Lightweight\DirectPollImpress.exe`. The published folder must contain `uno_monitor.py` and the WebView2 dependencies alongside the executable. Do not distribute just the executable.

Open `DirectPollImpress-Lightweight.iss` in Inno Setup Compiler and choose **Build → Compile**. The output is `InstallerOutput\DirectPollImpress-Setup-0.3.2-x64-Lightweight.exe` relative to the Windows directory.

The installer script is the v0.3.2 script used previously; its dependency check is for .NET 10 Desktop Runtime (x64). Review the hardcoded Microsoft runtime patch download link before future releases. The shared runtime receives updates independently. The source project pins the WebView2 NuGet package version; review dependency updates and applicable redistribution terms before publication. Keep the third-party notices shipped with dependencies as applicable.

For development-only offline/full-runtime distribution, use `--self-contained true` with a separate output directory. The supplied lightweight installer intentionally expects `bin\Lightweight` and the shared runtime.

No Linux build is available. See [Linux plan](../platforms/linux/README.md).
