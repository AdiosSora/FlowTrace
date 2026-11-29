using System.Runtime.InteropServices;
using System.Text;
using System.Text.RegularExpressions;

namespace TestEvidenceStudio;

/// <summary>
/// v0.75 段階6: 使われなくなった撮影画像を片付ける。
/// 撮り直し・証跡の完全な削除・登録しなかった撮影のあとも、captures フォルダーに画像が残り続けていた。
/// プロジェクトを開いたときに、今の保存と前回の保存のどちらにも出てこない画像を探し、ごみ箱へ移す（元に戻せる）。
/// 片付けるのは、最後に書いてから <see cref="KeepDays"/> 日より古いものだけ。撮ったばかりでまだ保存していない画像を消さないため。
/// 使っているかどうかは、保存した JSON の全文から画像の名前（sha256 の 64 文字）を探して決める。どこかに名前が出ていれば残す。
/// </summary>
internal static class CaptureCleanup
{
    public const int KeepDays = 7;
    private static readonly Regex KeyText = new("[a-f0-9]{64}", RegexOptions.CultureInvariant);
    private static readonly Regex KeyFile = new("^[a-f0-9]{64}$", RegexOptions.CultureInvariant);

    public sealed record Result(int Moved, int TempRemoved, int Kept, string Warning);

    /// <summary>片付ける画像を選ぶ（ファイルには触らない）。試験で確かめやすいよう、選ぶ処理と移す処理を分けている。</summary>
    public static (List<string> Unused, List<string> Temps, int Kept) Plan(string captures, IEnumerable<string?> savedJson, DateTime nowUtc)
    {
        var used = new HashSet<string>(StringComparer.Ordinal);
        foreach (var raw in savedJson)
            if (raw is not null)
                foreach (Match m in KeyText.Matches(raw)) used.Add(m.Value);
        var unused = new List<string>();
        var temps = new List<string>();
        int kept = 0;
        if (!Directory.Exists(captures)) return (unused, temps, kept);
        var limit = nowUtc - TimeSpan.FromDays(KeepDays);
        foreach (var file in Directory.EnumerateFiles(captures))
        {
            var name = Path.GetFileName(file);
            var old = File.GetLastWriteTimeUtc(file) < limit;
            if (name.EndsWith(".tmp", StringComparison.OrdinalIgnoreCase)) { if (old) temps.Add(file); continue; }
            if (!name.EndsWith(".png", StringComparison.OrdinalIgnoreCase)) continue;
            var key = Path.GetFileNameWithoutExtension(name);
            if (!KeyFile.IsMatch(key)) continue;
            if (used.Contains(key) || !old) { kept++; continue; }
            unused.Add(file);
        }
        return (unused, temps, kept);
    }

    public static Result Run(ProjectStore store)
    {
        var captures = Path.Combine(store.Folder, "captures");
        // 保存の内容を1つも読めないときは、何も片付けない（全部が使われていないと見えてしまうため）
        var current = store.CommittedSnapshot();
        if (current is null) return new Result(0, 0, 0, "");
        var (unused, temps, kept) = Plan(captures, new[] { current, store.PreviousSnapshot() }, DateTime.UtcNow);
        int tempRemoved = 0;
        string warning = "";
        foreach (var t in temps)
        {
            try { File.Delete(t); tempRemoved++; }
            catch (Exception ex) when (ex is IOException or UnauthorizedAccessException) { warning = "一時ファイルを消せません: " + ex.Message; }
        }
        if (unused.Count > 0 && !ToRecycleBin(unused)) { warning = "使っていない画像をごみ箱へ移せませんでした。"; return new Result(0, tempRemoved, kept + unused.Count, warning); }
        return new Result(unused.Count, tempRemoved, kept, warning);
    }

    // エクスプローラーと同じ方法でごみ箱へ移す。確かめの窓やエラーの窓は出さない（別の糸から呼ぶため）
    [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
    private struct SHFILEOPSTRUCT
    {
        public IntPtr hwnd; public uint wFunc; public string pFrom; public string? pTo; public ushort fFlags;
        [MarshalAs(UnmanagedType.Bool)] public bool fAnyOperationsAborted; public IntPtr hNameMappings; public string? lpszProgressTitle;
    }
    [DllImport("shell32.dll", CharSet = CharSet.Unicode)] private static extern int SHFileOperation(ref SHFILEOPSTRUCT op);
    private const uint FoDelete = 3;
    private const ushort FofSilent = 0x4, FofNoConfirmation = 0x10, FofAllowUndo = 0x40, FofNoErrorUi = 0x400;

    private static bool ToRecycleBin(IEnumerable<string> files)
    {
        var from = new StringBuilder();
        foreach (var f in files) from.Append(Path.GetFullPath(f)).Append('\0');
        from.Append('\0');
        var op = new SHFILEOPSTRUCT { wFunc = FoDelete, pFrom = from.ToString(), fFlags = FofSilent | FofNoConfirmation | FofAllowUndo | FofNoErrorUi };
        return SHFileOperation(ref op) == 0 && !op.fAnyOperationsAborted;
    }
}
