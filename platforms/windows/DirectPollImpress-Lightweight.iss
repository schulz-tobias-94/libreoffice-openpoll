; DirectPoll Impress installer - build from the tested Lifecycle project folder.
; Copy this file and the .oxt beside DirectPollImpress.csproj before compiling.
#define PublishDir "bin\Lightweight"
#define AppVersion "0.3.2"

[Setup]
AppId=DirectPollImpress.Companion
AppName=DirectPoll Impress
AppVersion={#AppVersion}
DefaultDirName={localappdata}\Programs\DirectPoll Impress
DefaultGroupName=DirectPoll Impress
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64os
ArchitecturesInstallIn64BitMode=x64os
MinVersion=10.0.17763
OutputDir=InstallerOutput
OutputBaseFilename=DirectPollImpress-Setup-{#AppVersion}-x64-Lightweight
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\DirectPollImpress.exe
CloseApplications=no
RestartApplications=no

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: unchecked
Name: "installmenu"; Description: "Install the LibreOffice DirectPoll menu (select only if not already installed)"; Flags: unchecked

[Files]
Source: "{#PublishDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "DirectPoll-Impress-Menu.oxt"; DestDir: "{app}\Extension"; Flags: ignoreversion
Source: "Installer-README.txt"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\DirectPoll Impress"; Filename: "{app}\DirectPollImpress.exe"; WorkingDir: "{app}"
Name: "{group}\Installation notes"; Filename: "{app}\Installer-README.txt"
Name: "{autodesktop}\DirectPoll Impress"; Filename: "{app}\DirectPollImpress.exe"; WorkingDir: "{app}"; Tasks: desktopicon

[Code]
const
  WebViewKey = 'SOFTWARE\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}';

function OfficeFolder: String;
begin
  Result := ExpandConstant('{pf64}\LibreOffice\program');
end;

function UnopkgPath: String;
begin
  Result := OfficeFolder + '\unopkg.com';
  if not FileExists(Result) then
    Result := OfficeFolder + '\unopkg.exe';
end;

function RuntimeRegistered(Root: Integer): Boolean;
var
  Version: String;
begin
  Result := False;
  if RegQueryStringValue(Root, WebViewKey, 'pv', Version) then
    Result := (Trim(Version) <> '') and (Trim(Version) <> '0.0.0.0');
end;

{ Check the actual x64 host, not an arbitrary dotnet.exe on PATH. }
function HasRuntime10(const Line, Framework: String): Boolean;
var
  Prefix, Version: String;
  P: Integer;
begin
  Result := False;
  Prefix := Framework + ' 10.0.';
  if Copy(Line, 1, Length(Prefix)) <> Prefix then Exit;
  Version := Copy(Line, Length(Prefix) + 1, Length(Line));
  P := Pos(' ', Version);
  if P = 0 then Exit;
  Version := Copy(Version, 1, P - 1);
  { Reject prerelease runtimes. }
  Result := StrToIntDef(Version, -1) >= 0;
end;

function DesktopRuntimeInstalled: Boolean;
var
  Host, Root, Line: String;
  ExitCode, I: Integer;
  Output: TExecOutput;
  HasCore, HasDesktop: Boolean;
begin
  Result := False;
  Root := ExpandConstant('{pf64}\dotnet');
  if RegQueryStringValue(HKLM64,
    'SOFTWARE\dotnet\Setup\InstalledVersions\x64', 'InstallLocation', Host) then
    if Trim(Host) <> '' then Root := Host;
  Host := AddBackslash(Root) + 'dotnet.exe';
  if not FileExists(Host) then Exit;
  try
    if not ExecAndCaptureOutput(Host, '--list-runtimes', Root,
      SW_SHOWNORMAL, ewWaitUntilTerminated, ExitCode, Output) then Exit;
    if (ExitCode <> 0) or Output.Error then Exit;
    HasCore := False;
    HasDesktop := False;
    for I := 0 to GetArrayLength(Output.StdOut) - 1 do
    begin
      Line := Trim(Output.StdOut[I]);
      if HasRuntime10(Line, 'Microsoft.NETCore.App') then HasCore := True;
      if HasRuntime10(Line, 'Microsoft.WindowsDesktop.App') then HasDesktop := True;
    end;
    Result := HasCore and HasDesktop;
  except
    Log('Runtime detection failed: ' + GetExceptionMessage);
  end;
end;

function NextButtonClick(CurPageID: Integer): Boolean;
var
  ErrorCode: Integer;
begin
  Result := True;
  if CurPageID <> wpReady then Exit;
  if DesktopRuntimeInstalled then Exit;
  Result := False;
  if WizardSilent then Exit;
  if MsgBox('DirectPoll Impress needs the Microsoft .NET 10 Desktop Runtime (Windows x64).' + #13#10 + #13#10 +
    'Open the official Microsoft download for the .NET 10 Desktop Runtime (Windows x64)? Run the downloaded installer, then return here and click Install again. The standard .NET Runtime is included; no separate installation is needed.',
    mbConfirmation, MB_YESNO) = IDYES then
  begin
    if not ShellExec('open', 'https://dotnet.microsoft.com/en-us/download/dotnet/thank-you/runtime-desktop-10.0.15-windows-x64-installer',
      '', '', SW_SHOWNORMAL, ewNoWait, ErrorCode) then
      MsgBox('Could not open the browser. Visit https://dotnet.microsoft.com/en-us/download/dotnet/thank-you/runtime-desktop-10.0.15-windows-x64-installer manually.', mbInformation, MB_OK);
  end;
end;

function AppsRunning: Boolean;
var
  Locator, Service, Processes: Variant;
begin
  Locator := CreateOleObject('WbemScripting.SWbemLocator');
  Service := Locator.ConnectServer('.', 'root\CIMV2');
  Processes := Service.ExecQuery('SELECT ProcessId FROM Win32_Process WHERE ' +
    'Name = ''soffice.exe'' OR Name = ''soffice.bin'' OR Name = ''DirectPollImpress.exe''');
  Result := Processes.Count > 0;
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  Result := '';
  if not DesktopRuntimeInstalled then
  begin
    Result := 'Microsoft .NET 10 Desktop Runtime (Windows x64) is required. Install it from Microsoft and rerun Setup.';
    Exit;
  end;
  if (not FileExists(OfficeFolder + '\soffice.exe')) or
     (not FileExists(OfficeFolder + '\python.exe')) then
  begin
    Result := 'Install LibreOffice with Python/UNO in the standard 64-bit Program Files location before continuing.';
    Exit;
  end;
  if not (RuntimeRegistered(HKLM32) or RuntimeRegistered(HKCU32) or RuntimeRegistered(HKCU64)) then
  begin
    Result := 'Microsoft Edge WebView2 Runtime was not detected. Install it from Microsoft before continuing.';
    Exit;
  end;
  if WizardIsTaskSelected('installmenu') and (not FileExists(UnopkgPath)) then
  begin
    Result := 'LibreOffice extension manager (unopkg) was not found.';
    Exit;
  end;
  try
    if AppsRunning then
      Result := 'Save your work and close LibreOffice and DirectPoll Impress completely. Then retry. Setup will not terminate these processes.';
  except
    Result := 'Setup could not verify that LibreOffice and DirectPoll Impress are closed. Please close them and retry.';
  end;
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  ExitCode: Integer;
  ExtensionFile: String;
  Started: Boolean;
begin
  if (CurStep = ssPostInstall) and WizardIsTaskSelected('installmenu') then
  begin
    ExtensionFile := ExpandConstant('{app}\Extension\DirectPoll-Impress-Menu.oxt');
    ExitCode := -1;
    Started := Exec(UnopkgPath, 'add "' + ExtensionFile + '"',
      OfficeFolder, SW_SHOWNORMAL, ewWaitUntilTerminated, ExitCode);
    if (not Started) or (ExitCode <> 0) then
      MsgBox('The companion is installed, but automatic menu registration did not complete (code ' +
        IntToStr(ExitCode) + '). If the menu is not already present, install the bundled .oxt using LibreOffice Extension Manager.',
        mbInformation, MB_OK);
  end;
end;

function InitializeUninstall: Boolean;
begin
  Result := False;
  try
    if AppsRunning then
    begin
      MsgBox('Close LibreOffice and DirectPoll Impress before uninstalling. No processes will be terminated.', mbInformation, MB_OK);
      Exit;
    end;
  except
    MsgBox('Could not verify whether LibreOffice and DirectPoll Impress are closed. Close them and retry.', mbInformation, MB_OK);
    Exit;
  end;
  Result := True;
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
begin
  if CurUninstallStep = usPostUninstall then
    MsgBox('The companion was removed. If desired, remove the independent DirectPoll Impress Menu extension via LibreOffice Extension Manager. Presentations and browser data were not deleted.', mbInformation, MB_OK);
end;
