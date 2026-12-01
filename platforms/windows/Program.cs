using System.Diagnostics;
using System.Drawing;
using System.Text.Json;
using System.Windows.Forms;
using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;

internal static class Program
{
    [STAThread]
    private static void Main()
    {
        ApplicationConfiguration.Initialize();
        Application.Run(new Companion());
    }
}

internal sealed class SlideState
{
    public int Slide { get; set; }
    public string? Url { get; set; }
    public int Display { get; set; }
    public int PageWidth { get; set; }
    public int PageHeight { get; set; }
    public int X { get; set; }
    public int Y { get; set; }
    public int Width { get; set; }
    public int Height { get; set; }
    public string? Error { get; set; }
    public string? SessionStatus { get; set; }
}

internal sealed class Companion : Form
{
    private readonly Label status = new() { Dock = DockStyle.Fill, Padding = new Padding(12), Text = "Close LibreOffice, then click Start Impress.", TextAlign = ContentAlignment.MiddleLeft };
    private readonly Button start = new() { Text = "Start Impress", Dock = DockStyle.Bottom, Height = 40 };
    private readonly System.Windows.Forms.Timer timer = new() { Interval = 200 };
    private readonly Overlay overlay = new();
    private readonly object gate = new();
    private SlideState? state;
    private long receivedAt;
    private Process? monitor;
    private string? loadedUrl;
    private bool initializing;
    private bool browserFailed;
    private string? browserError;

    public Companion()
    {
        Text = "DirectPoll Impress - C# companion";
        ClientSize = new Size(480, 150);
        StartPosition = FormStartPosition.CenterScreen;
        Controls.Add(status);
        Controls.Add(start);
        start.Click += async (_, _) => await StartImpress();
        timer.Tick += (_, _) => UpdateOverlay();
        FormClosing += (_, _) => { timer.Stop(); overlay.Dispose(); StopMonitor(); };
    }

    private static bool OfficeRunning()
    {
        foreach (var name in new[] { "soffice", "soffice.bin" })
        {
            var processes = Process.GetProcessesByName(name);
            bool found = processes.Length > 0;
            foreach (var p in processes) p.Dispose();
            if (found) return true;
        }
        return false;
    }

    private async Task StartImpress()
    {
        start.Enabled = false;
        if (OfficeRunning())
        {
            status.Text = "Waiting for any previous LibreOffice session to exit...";
            for (int i = 0; i < 20 && OfficeRunning(); i++)
                await Task.Delay(250);
            if (IsDisposed || Disposing) return;
            if (OfficeRunning())
            {
                status.Text = "LibreOffice is still running. Save and close all its windows, then retry. No processes were terminated.";
                start.Enabled = true;
                return;
            }
        }
        try
        {
            var folder = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ProgramFiles), "LibreOffice", "program");
            var office = Path.Combine(folder, "soffice.exe");
            var python = Path.Combine(folder, "python.exe");
            var helper = Path.Combine(AppContext.BaseDirectory, "uno_monitor.py");
            foreach (var path in new[] { office, python, helper })
                if (!File.Exists(path)) throw new FileNotFoundException("Required file is missing", path);
            string pipe = "DirectPoll_" + Guid.NewGuid().ToString("N");
            var officeInfo = new ProcessStartInfo(office) { UseShellExecute = false };
            officeInfo.ArgumentList.Add("--impress");
            officeInfo.ArgumentList.Add($"--accept=pipe,name={pipe};urp;");
            using (var launched = Process.Start(officeInfo)) { }
            var helperInfo = new ProcessStartInfo(python)
            {
                UseShellExecute = false, RedirectStandardOutput = true, RedirectStandardError = true,
                RedirectStandardInput = true,
                CreateNoWindow = true // Output belongs to the companion, not another console.
            };
            helperInfo.ArgumentList.Add("-u");
            helperInfo.ArgumentList.Add(helper);
            helperInfo.ArgumentList.Add(pipe);
            monitor = new Process { StartInfo = helperInfo };
            monitor.OutputDataReceived += (_, e) =>
            {
                if (string.IsNullOrEmpty(e.Data)) return;
                try
                {
                    var next = JsonSerializer.Deserialize<SlideState>(e.Data);
                    lock (gate) { state = next; receivedAt = Environment.TickCount64; }
                }
                catch (JsonException) { }
            };
            monitor.ErrorDataReceived += (_, e) =>
            {
                if (!string.IsNullOrEmpty(e.Data)) Debug.WriteLine(e.Data);
            };
            if (!monitor.Start()) throw new InvalidOperationException("Could not start UNO monitor.");
            monitor.BeginOutputReadLine();
            monitor.BeginErrorReadLine();
            lock (gate) { state = null; receivedAt = 0; }
            start.Enabled = false;
            status.Text = "Waiting for Impress connection...";
            timer.Start();
        }
        catch (Exception ex)
        {
            StopMonitor();
            start.Enabled = true;
            status.Text = ex.Message;
        }
    }

    private void StopMonitor()
    {
        var p = monitor;
        monitor = null;
        if (p == null) return;
        try
        {
            if (!p.HasExited)
            {
                // Ask the helper to exit and release its own UNO bridge.
                try { p.StandardInput.Close(); } catch (IOException) { }
                // Fallback applies ONLY to our own Python helper, never LibreOffice.
                if (!p.WaitForExit(4000)) { p.Kill(); p.WaitForExit(1000); }
            }
        }
        catch (InvalidOperationException) { }
        catch (System.ComponentModel.Win32Exception) { }
        finally { p.Dispose(); }
    }

    private static bool ValidUrl(string? url) =>
        Uri.TryCreate(url, UriKind.Absolute, out var u) && u.Scheme == "https" &&
        u.Host.Equals("directpoll.com", StringComparison.OrdinalIgnoreCase) &&
        u.AbsolutePath == "/r" && u.Query.Length > 1 && u.IsDefaultPort && u.UserInfo.Length == 0;

    private static Rectangle? GetBounds(SlideState s)
    {
        var screens = Screen.AllScreens;
        Screen? screen = s.Display == 0 ? screens.FirstOrDefault(x => !x.Primary) ?? Screen.PrimaryScreen
            : s.Display > 0 && s.Display <= screens.Length ? screens[s.Display - 1] : null;
        if (screen == null || s.PageWidth <= 0 || s.PageHeight <= 0 || s.Width <= 0 || s.Height <= 0) return null;
        var b = screen.Bounds;
        double scale = Math.Min((double)b.Width / s.PageWidth, (double)b.Height / s.PageHeight);
        double left = b.X + (b.Width - s.PageWidth * scale) / 2;
        double top = b.Y + (b.Height - s.PageHeight * scale) / 2;
        double x1 = Math.Clamp((double)s.X, 0, s.PageWidth), x2 = Math.Clamp((double)s.X + s.Width, 0, s.PageWidth);
        double y1 = Math.Clamp((double)s.Y, 0, s.PageHeight), y2 = Math.Clamp((double)s.Y + s.Height, 0, s.PageHeight);
        if (x2 <= x1 || y2 <= y1) return null;
        return Rectangle.FromLTRB((int)Math.Round(left + x1 * scale), (int)Math.Round(top + y1 * scale),
            (int)Math.Round(left + x2 * scale), (int)Math.Round(top + y2 * scale));
    }

    private async void UpdateOverlay()
    {
        try
        {
            if (monitor == null || monitor.HasExited)
            {
                overlay.Hide(); timer.Stop(); StopMonitor(); start.Enabled = true;
                status.Text = OfficeRunning() ? "Session ended. LibreOffice may still be shutting down; click Start Impress to retry." : "Session ended. Ready to start Impress again.";
                return;
            }
            SlideState? current; long timestamp;
            lock (gate) { current = state; timestamp = receivedAt; }
            if (current == null || Environment.TickCount64 - timestamp > 2000)
            { overlay.Hide(); status.Text = "Waiting for UNO slide information..."; return; }
            if (current.Slide <= 0 || !ValidUrl(current.Url))
            {
                overlay.Hide();
                status.Text = current.SessionStatus ?? (current.Slide < 0 ? $"UNO error: {current.Error}" : current.Slide == 0 ? "Connected. Start a slideshow with F5." : $"Slide {current.Slide}: no poll.");
                return;
            }
            var bounds = GetBounds(current);
            if (bounds == null || bounds.Value.Width < 1 || bounds.Value.Height < 1)
            { overlay.Hide(); status.Text = "Unsupported display or poll bounds."; return; }
            if (browserFailed) { overlay.Hide(); status.Text = browserError; return; }
            if (overlay.Bounds != bounds.Value) overlay.Bounds = bounds.Value;
            if (!overlay.Visible) overlay.Show();
            if (!initializing && overlay.Browser.CoreWebView2 == null)
            {
                initializing = true;
                try { await overlay.InitializeBrowser(); }
                catch (Exception ex) { browserFailed = true; browserError = "WebView2: " + ex.Message; }
                finally { initializing = false; }
                return; // Next tick uses the latest slide, not the state before await.
            }
            if (initializing || overlay.Browser.CoreWebView2 == null) return;
            if (loadedUrl != current.Url)
            {
                overlay.Browser.CoreWebView2.Navigate(current.Url!);
                loadedUrl = current.Url;
            }
            status.Text = $"Slide {current.Slide}: live poll on display {current.Display}.";
        }
        catch (Exception ex)
        { if (!overlay.IsDisposed) overlay.Hide(); if (!IsDisposed) status.Text = ex.Message; }
    }
}

internal sealed class Overlay : Form
{
    public WebView2 Browser { get; } = new() { Dock = DockStyle.Fill };
    public Overlay()
    {
        FormBorderStyle = FormBorderStyle.None;
        StartPosition = FormStartPosition.Manual;
        ShowInTaskbar = false;
        TopMost = true;
        AutoScaleMode = AutoScaleMode.None;
        Controls.Add(Browser);
    }
    protected override bool ShowWithoutActivation => true;
    protected override CreateParams CreateParams
    {
        get { var p = base.CreateParams; p.ExStyle |= 0x08000000 | 0x00000080; return p; }
    }
    public async Task InitializeBrowser()
    {
        var folder = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "DirectPollImpress", "CSharpCompanionBrowserData");
        var environment = await CoreWebView2Environment.CreateAsync(userDataFolder: folder);
        await Browser.EnsureCoreWebView2Async(environment);
        if (IsDisposed) return;
        var core = Browser.CoreWebView2;
        core.Settings.AreHostObjectsAllowed = false;
        core.Settings.IsWebMessageEnabled = false;
        core.NewWindowRequested += (_, e) => e.Handled = true;
        core.PermissionRequested += (_, e) => e.State = CoreWebView2PermissionState.Deny;
        core.NavigationStarting += (_, e) =>
        {
            if (e.Uri == "about:blank") return;
            if (!Uri.TryCreate(e.Uri, UriKind.Absolute, out var u) || u.Scheme != "https" ||
                !(u.Host.Equals("directpoll.com", StringComparison.OrdinalIgnoreCase) || u.Host.Equals("www.directpoll.com", StringComparison.OrdinalIgnoreCase)) ||
                !u.IsDefaultPort || u.UserInfo.Length != 0) e.Cancel = true;
        };
        core.DownloadStarting += (_, e) => e.Cancel = true;
    }
}
