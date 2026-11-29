using System.Runtime.InteropServices;
using System.Drawing.Imaging;
using System.Text;

namespace TestEvidenceStudio;
internal static class NativeCapture
{
    [StructLayout(LayoutKind.Sequential)] private struct RECT { public int Left,Top,Right,Bottom; }
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] public static extern bool IsWindow(IntPtr h);
    [DllImport("user32.dll")] private static extern bool IsIconic(IntPtr h);
    [DllImport("user32.dll")] private static extern bool IsWindowVisible(IntPtr h);
    [DllImport("user32.dll")] private static extern bool GetWindowRect(IntPtr h,out RECT r);
    [DllImport("dwmapi.dll")] private static extern int DwmGetWindowAttribute(IntPtr h,int attr,out RECT r,int size);
    [DllImport("dwmapi.dll")] public static extern int DwmFlush();
    [DllImport("user32.dll")] private static extern uint GetWindowThreadProcessId(IntPtr h,out uint pid);
    [DllImport("user32.dll",CharSet=CharSet.Unicode)] private static extern int GetWindowText(IntPtr h,StringBuilder b,int max);
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
    [DllImport("user32.dll",SetLastError=true)] public static extern bool RegisterHotKey(IntPtr h,int id,uint mods,uint vk);
    [DllImport("user32.dll")] public static extern bool UnregisterHotKey(IntPtr h,int id);
    public static bool IsOwn(IntPtr h){ GetWindowThreadProcessId(h,out uint p); return p==(uint)Environment.ProcessId; }
    public static uint WindowProcessId(IntPtr h){GetWindowThreadProcessId(h,out uint p);return p;}
    private static bool IsRestorableTarget45(IntPtr h,uint processId)=>
        h!=IntPtr.Zero&&IsWindow(h)&&processId!=0&&WindowProcessId(h)==processId&&!IsOwn(h)&&!IsIconic(h)&&IsWindowVisible(h);
    public static void RestoreCaptureTarget45(IntPtr h,uint processId)
    {
        if(!IsRestorableTarget45(h,processId))
            throw new InvalidOperationException("撮影対象が閉じられたか、撮影できないウィンドウです。試験対象を前面にして再撮影してください。");
        if(GetForegroundWindow()!=h&&(!SetForegroundWindow(h)||GetForegroundWindow()!=h))
            throw new InvalidOperationException("撮影対象を前面に戻せませんでした。試験対象を前面にして再撮影してください。");
        DwmFlush();
    }
    public static IntPtr PrepareCaptureTarget45(string mode,IntPtr h,uint processId)
    {
        if(mode is "monitor" or "region"){
            if(!IsRestorableTarget45(h,processId))return IntPtr.Zero;
            if(GetForegroundWindow()!=h&&(!SetForegroundWindow(h)||GetForegroundWindow()!=h))return IntPtr.Zero;
            DwmFlush();
            return h;
        }
        RestoreCaptureTarget45(h,processId);
        return h;
    }
    public static (byte[] png,int width,int height,string title) Capture(IntPtr h)
    {
        if(h==IntPtr.Zero||IsOwn(h)||!IsWindow(h)||IsIconic(h)||!IsWindowVisible(h))throw new InvalidOperationException("試験対象のウィンドウを前面にしてから撮影してください。");
        if(DwmGetWindowAttribute(h,9,out RECT r,Marshal.SizeOf<RECT>())!=0&&!GetWindowRect(h,out r))throw new InvalidOperationException("ウィンドウの範囲を取得できません。");
        var rect=Rectangle.FromLTRB(r.Left,r.Top,r.Right,r.Bottom);
        if(rect.Width<1||rect.Height<1||(long)rect.Width*rect.Height>100_000_000||!SystemInformation.VirtualScreen.Contains(rect))throw new InvalidOperationException("ウィンドウを画面内に収めてください。");
        // Visible foreground capture, not PrintWindow or Windows.Graphics.Capture. Never silently capture a different foreground window.
        if(GetForegroundWindow()!=h)throw new InvalidOperationException("撮影前に対象ウィンドウが切り替わりました。再撮影してください。");
        using var bitmap=new Bitmap(rect.Width,rect.Height,PixelFormat.Format24bppRgb);
        using(var g=Graphics.FromImage(bitmap))g.CopyFromScreen(rect.Location,Point.Empty,rect.Size,CopyPixelOperation.SourceCopy);
        using var stream=new MemoryStream();bitmap.Save(stream,ImageFormat.Png);var b=new StringBuilder(512);GetWindowText(h,b,b.Capacity);
        return(stream.ToArray(),rect.Width,rect.Height,b.ToString());
    }
    // v0.75 段階6: モニター全体・範囲を指定した撮影。画面の一部をそのまま写す（窓の前後は問わない）
    public static Bitmap CaptureArea(Rectangle rect)
    {
        if(rect.Width<1||rect.Height<1||(long)rect.Width*rect.Height>100_000_000)throw new InvalidOperationException("撮影する範囲が不正です。");
        var bitmap=new Bitmap(rect.Width,rect.Height,PixelFormat.Format24bppRgb);
        try{using var g=Graphics.FromImage(bitmap);g.CopyFromScreen(rect.Location,Point.Empty,rect.Size,CopyPixelOperation.SourceCopy);return bitmap;}
        catch{bitmap.Dispose();throw;}
    }
    public static byte[] ToPng(Bitmap bitmap){using var stream=new MemoryStream();bitmap.Save(stream,ImageFormat.Png);return stream.ToArray();}
    public static string WindowTitle(IntPtr h){if(h==IntPtr.Zero||!IsWindow(h))return "";var b=new StringBuilder(512);GetWindowText(h,b,b.Capacity);return b.ToString();}
    // v0.75 段階6: Windows の終了を少しだけ待ってもらい、その理由を終了の画面に出す
    [DllImport("user32.dll",CharSet=CharSet.Unicode)] public static extern bool ShutdownBlockReasonCreate(IntPtr h,string reason);
    [DllImport("user32.dll")] public static extern bool ShutdownBlockReasonDestroy(IntPtr h);
}
