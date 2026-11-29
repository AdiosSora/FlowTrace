using Serilog;
using Windows.Graphics.Imaging;
using Windows.Media.Ocr;
using Windows.Storage.Streams;

namespace TestEvidenceStudio;

/// <summary>
/// v0.75 段階6: 撮った画像の文字を Windows の文字認識（Windows.Media.Ocr）で読む。
/// 読んだ文字は画面へ送るだけで、保存しない。期待する文言が見つかったときに「OK にしますか」と勧めるために使い、判定は人がする。
/// 日本語の認識が入っていなければ、利用者の言語で読む。どちらもなければ何もしない（撮影には影響しない）。
/// </summary>
internal static class OcrReader
{
    private static OcrEngine? engine;
    private static bool tried;
    private static readonly object gate = new();

    public static string Language => engine?.RecognizerLanguage.LanguageTag ?? "";

    private static OcrEngine? Engine()
    {
        lock (gate) return EngineCore();
    }

    private static OcrEngine? EngineCore()
    {
        if (tried) return engine;
        tried = true;
        try
        {
            engine = OcrEngine.TryCreateFromLanguage(new Windows.Globalization.Language("ja"))
                ?? OcrEngine.TryCreateFromUserProfileLanguages();
            if (engine is null) Log.Warning("文字認識を使えません（Windows に認識できる言語がありません）");
            else Log.Information("文字認識の言語 {Lang}", engine.RecognizerLanguage.LanguageTag);
        }
        catch (Exception ex)
        {
            Log.Warning(ex, "文字認識を始められません");
            engine = null;
        }
        return engine;
    }

    /// <summary>PNG の画像から文字を読む。使えないときや大きすぎる画像では null。</summary>
    public static async Task<string?> ReadAsync(byte[] png)
    {
        var ocr = Engine();
        if (ocr is null) return null;
        using var stream = new InMemoryRandomAccessStream();
        using (var writer = new DataWriter(stream.GetOutputStreamAt(0)))
        {
            writer.WriteBytes(png);
            await writer.StoreAsync();
            await writer.FlushAsync();
            writer.DetachStream();
        }
        stream.Seek(0);
        var decoder = await BitmapDecoder.CreateAsync(stream);
        if (decoder.PixelWidth > OcrEngine.MaxImageDimension || decoder.PixelHeight > OcrEngine.MaxImageDimension)
        {
            Log.Information("画像が大きいため文字認識をしません {W}x{H}", decoder.PixelWidth, decoder.PixelHeight);
            return null;
        }
        using var bitmap = await decoder.GetSoftwareBitmapAsync(BitmapPixelFormat.Bgra8, BitmapAlphaMode.Premultiplied);
        var result = await ocr.RecognizeAsync(bitmap);
        return string.Join("\n", result.Lines.Select(l => l.Text));
    }
}
