using System.Diagnostics;
using System.Runtime.InteropServices;
using Serilog;
using Velopack;

namespace TestEvidenceStudio;
internal static class Program
{
    [DllImport("user32.dll")] private static extern bool SetForegroundWindow(IntPtr h);
    [DllImport("user32.dll")] private static extern bool ShowWindow(IntPtr h, int cmd);
    [DllImport("user32.dll")] private static extern bool IsIconic(IntPtr h);
    private const int SwRestore = 9;

    [STAThread]
    static void Main()
    {
        // v0.75 段階6: Velopack の入れる・消す・更新のときの処理。インストールせずに動かすときは何もしない。
        // 自動更新は有効にしていない（更新の確認先を決めていないため。計画文書の3章）
        VelopackApp.Build().Run();
        AppLog.Start(Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "KantanIntegration"));
        Log.Information("起動 {Version} {Os}", Application.ProductVersion, Environment.OSVersion.VersionString);
        // 画面の処理で拾えなかったエラーは、記録してから知らせる（知らせずに続けると、保存されていないことに気づけない）
        Application.ThreadException += (_, e) => { Log.Error(e.Exception, "画面の処理で予期しないエラー"); MessageBox.Show("予期しないエラーが起きました。作業を保存してから、アプリを起動し直してください。\n" + e.Exception.Message, "FlowTrace", MessageBoxButtons.OK, MessageBoxIcon.Error); };
        AppDomain.CurrentDomain.UnhandledException += (_, e) => Log.Fatal(e.ExceptionObject as Exception, "予期しないエラーで終了");
        Application.SetHighDpiMode(HighDpiMode.PerMonitorV2);
        Application.EnableVisualStyles();
        Application.SetCompatibleTextRenderingDefault(false);
        // ミューテックス名は旧版と共通にして、旧版と同時に起動しないようにする
        using var mutex = new Mutex(true, "Local\\KantanIntegration-v011", out bool first);
        if (!first)
        {
            // 2回目の起動では確認窓を出さず、起動中の窓を前に出して終わる
            // （確認窓がほかの窓の裏に隠れると、気づかれないままプロセスが残っていたため）
            Log.Information("2回目の起動のため、起動中の窓を前に出して終わる");
            if (!ActivateRunningInstance()) MessageBox.Show("FlowTrace は既に起動しています。タスクバーまたは通知領域から開いてください。", "FlowTrace");
            return;
        }
        try { Application.Run(new MainForm()); }
        catch (Exception ex) { Log.Fatal(ex, "起動エラー"); MessageBox.Show(ex.Message, "起動エラー", MessageBoxButtons.OK, MessageBoxIcon.Error); }
        finally { Log.Information("終了"); AppLog.Stop(); }
    }

    private static bool ActivateRunningInstance()
    {
        using var current = Process.GetCurrentProcess();
        foreach (var other in Process.GetProcessesByName(current.ProcessName))
        {
            using (other)
            {
                if (other.Id == current.Id || other.MainWindowHandle == IntPtr.Zero) continue;
                if (IsIconic(other.MainWindowHandle)) ShowWindow(other.MainWindowHandle, SwRestore);
                return SetForegroundWindow(other.MainWindowHandle);
            }
        }
        return false;
    }
}

/// <summary>アプリのアイコン。実行ファイルと同じ場所の flowtrace.ico を使い、読めないときは既定のアイコンにする。</summary>
internal static class AppIcon
{
    private static Icon? cached;
    public static Icon Load()
    {
        if (cached != null) return cached;
        try { cached = new Icon(Path.Combine(AppContext.BaseDirectory, "flowtrace.ico")); }
        catch (Exception ex) when (ex is IOException or ArgumentException or UnauthorizedAccessException) { cached = SystemIcons.Application; }
        return cached;
    }
}
