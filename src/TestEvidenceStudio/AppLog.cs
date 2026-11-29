using Serilog;
using Serilog.Events;

namespace TestEvidenceStudio;

/// <summary>
/// v0.75 段階6: 動きの記録（ログ）。Serilog で %LOCALAPPDATA%\KantanIntegration\logs\flowtrace-日付.log に書く。
/// 起動・終了・保存にかかった時間・撮影・エラーを残し、問い合わせのときに何が起きたかを追えるようにする。
/// 試験の中身（操作文・期待結果・画像）は書かない。ファイルは1日ごとに分け、14日分だけ残す。
/// </summary>
internal static class AppLog
{
    private const int KeepDays = 14;
    public static string Folder { get; private set; } = "";

    public static void Start(string root)
    {
        Folder = Path.Combine(root, "logs");
        try
        {
            Directory.CreateDirectory(Folder);
            Log.Logger = new LoggerConfiguration()
                .MinimumLevel.Information()
                .Enrich.WithProperty("Version", Application.ProductVersion)
                .WriteTo.File(Path.Combine(Folder, "flowtrace-.log"),
                    rollingInterval: RollingInterval.Day,
                    retainedFileCountLimit: KeepDays,
                    restrictedToMinimumLevel: LogEventLevel.Information,
                    outputTemplate: "{Timestamp:yyyy-MM-dd HH:mm:ss.fff zzz} [{Level:u3}] {Message:lj}{NewLine}{Exception}",
                    shared: true)
                .CreateLogger();
        }
        catch (Exception ex) when (ex is IOException or UnauthorizedAccessException)
        {
            // ログを書けなくても、アプリは動かす（記録がないだけ）
            Log.Logger = new LoggerConfiguration().CreateLogger();
            System.Diagnostics.Debug.WriteLine("ログを開始できません: " + ex.Message);
        }
    }

    public static void Stop() => Log.CloseAndFlush();
}
