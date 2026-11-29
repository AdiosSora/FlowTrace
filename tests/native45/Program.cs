using System.Drawing;
using System.Diagnostics;
using System.Reflection;
using System.Windows.Forms;
using TestEvidenceStudio;

internal static class Program
{
    [STAThread]
    private static int Main(string[] args)
    {
        if(args.Contains("target45")){RunTarget45();return 0;}
        try{CheckCaptureTarget45();}catch(Exception ex){Console.Error.WriteLine(ex);return 1;}
        using var mini = new MiniForm(() => {}, () => {}, () => {}, () => {}, () => {}, _ => {}, () => {});
        T Field<T>(string name) => (T)typeof(MiniForm).GetField(name, BindingFlags.Instance | BindingFlags.NonPublic)!.GetValue(mini)!;
        void Check(bool value, string text) { if (!value) throw new Exception(text); Console.WriteLine("PASS " + text); }
        const string message = "現在の確認には「DB・表」が必要です。「画像」を補足証跡として登録しますか？この登録だけでは証跡条件を満たしません。";
        // 非表示の間に通知が届いてから最小化する場合も、本文と返答欄の高さを確保する。
        foreach (bool compact in new[] { false, true })
        {
            if (compact) typeof(MiniForm).GetMethod("ToggleCompact", BindingFlags.Instance | BindingFlags.NonPublic)!.Invoke(mini, null);
            mini.SetNotice(message);
            int normal = mini.ClientSize.Height;
            mini.SetCapturePrompt(message, _ => {});
            var prompt = Field<Panel>("capturePrompt45");
            var text = Field<Label>("captureText45");
            var notice = Field<Label>("noticeLabel");
            mini.PerformLayout(); prompt.PerformLayout();
            Check(mini.ClientSize.Height == normal + prompt.Height, $"最小表示={compact}：確認全体の高さを追加");
            Check(text.Height >= TextRenderer.MeasureText(message, text.Font, new Size(376, int.MaxValue), TextFormatFlags.WordBreak).Height, "確認本文を省略しない");
            Check(notice.Height >= TextRenderer.MeasureText(message, notice.Font, new Size(376, int.MaxValue), TextFormatFlags.WordBreak).Height, "知らせ本文を省略しない");
            mini.SetBusy(true);
            Check(Field<FlowLayoutPanel>("captureAnswers45").Controls.OfType<Button>().All(b => b.Enabled), "処理中も確認に返答できる");
            Check(!Field<Button>("captureButton").Enabled && !Field<Button>("nextButton").Enabled, "返答待ちは撮影・移動不可");
            mini.SetCapturePrompt("", _ => {});
            Check(mini.ClientSize.Height == normal, "返答後は元の高さに戻る");
        }
        CheckMiniDismiss45(message);
        return 0;
    }

    private static void CheckMiniDismiss45(string message)
    {
        var events = new List<string>();
        using var mini = new MiniForm(() => {}, () => {}, () => {}, () => {}, () => events.Add("hide"), _ => {}, () => {});
        T Field<T>(string name) => (T)typeof(MiniForm).GetField(name, BindingFlags.Instance | BindingFlags.NonPublic)!.GetValue(mini)!;
        void Check(bool value, string text) { if (!value) throw new Exception(text); Console.WriteLine("PASS " + text); }
        mini.Show();
        Application.DoEvents();
        typeof(MiniForm).GetMethod("ToggleMore", BindingFlags.Instance | BindingFlags.NonPublic)!.Invoke(mini, null);
        int normal = mini.ClientSize.Height;
        var hideButton = Field<FlowLayoutPanel>("moreRow").Controls.OfType<Button>().Single(b => b.Text == "隠す");

        mini.SetCapturePrompt(message, ok => events.Add("answer:" + ok));
        mini.SetBusy(true);
        hideButton.PerformClick();
        Check(events.SequenceEqual(new[] { "answer:False", "hide" }), "確認中の「隠す」で非表示前にキャンセル返答する");
        Check(mini.ClientSize.Height == normal && !Field<Panel>("capturePrompt45").Visible, "「隠す」後は確認表示と高さを戻す");

        events.Clear();
        hideButton.PerformClick();
        Check(events.SequenceEqual(new[] { "hide" }), "確認なしでの「隠す」は返答しない");

        events.Clear();
        mini.SetCapturePrompt(message, ok => events.Add("answer:" + ok));
        mini.SetBusy(true);
        mini.Close();
        Check(events.SequenceEqual(new[] { "answer:False" }) && !mini.Visible && !mini.IsDisposed, "確認中の「×」で非表示前にキャンセル返答して隠す");
        Check(mini.ClientSize.Height == normal && !Field<Panel>("capturePrompt45").Visible, "「×」後は確認表示と高さを戻す");

        events.Clear();
        mini.Show();
        Application.DoEvents();
        mini.Close();
        Check(events.Count == 0 && !mini.Visible && !mini.IsDisposed, "確認なしでの「×」は返答しない");
    }

    private static void RunTarget45()
    {
        using var target=new Form{Text="Capture target 45",StartPosition=FormStartPosition.Manual,Bounds=new Rectangle(80,80,320,240)};
        target.Shown+=(_,_)=>{
            Console.WriteLine(target.Handle.ToInt64());
            _=Task.Run(()=>{while(Console.ReadLine() is string command){
                target.Invoke(()=>{if(command=="hide")target.Hide();else target.Close();});
                if(command=="hide")Console.WriteLine("hidden");else break;
            }});
        };
        Application.Run(target);
    }

    private static void CheckCaptureTarget45()
    {
        using var child=Process.Start(new ProcessStartInfo(Environment.ProcessPath!,"target45"){
            UseShellExecute=false,RedirectStandardOutput=true,RedirectStandardInput=true,CreateNoWindow=true
        })!;
        string? Read()=>child.StandardOutput.ReadLineAsync().WaitAsync(TimeSpan.FromSeconds(10)).GetAwaiter().GetResult();
        void Reject(IntPtr h,uint pid,string text){
            try{NativeCapture.RestoreCaptureTarget45(h,pid);throw new Exception(text);}
            catch(InvalidOperationException){}
            try{NativeCapture.PrepareCaptureTarget45("window",h,pid);throw new Exception(text);}
            catch(InvalidOperationException){Console.WriteLine("PASS "+text);}
        }
        void FallbackZero(IntPtr h,uint pid,string text){
            foreach(var mode in new[]{"monitor","region"}){
                if(NativeCapture.PrepareCaptureTarget45(mode,h,pid)!=IntPtr.Zero)throw new Exception($"{mode}: {text}");
            }
            Console.WriteLine("PASS "+text);
        }
        try{
            var target=new IntPtr(long.Parse(Read()!));uint pid=(uint)child.Id;
            using var main=new Form{Text="Confirmation 45",StartPosition=FormStartPosition.Manual,Bounds=new Rectangle(120,120,280,200)};
            main.Show();main.Activate();Application.DoEvents();
            if(!NativeCapture.SetForegroundWindow(main.Handle)||NativeCapture.GetForegroundWindow()!=main.Handle){
                Console.WriteLine("SKIP sandbox で前面窓を設定できないため、窓の復帰・実撮影は実機確認");
                if(NativeCapture.GetForegroundWindow()!=target){
                    Reject(target,pid,"前面へ復帰できないときは撮影しない");
                    FallbackZero(target,pid,"前面へ復帰できないとき monitor/region は Zero で続行する");
                }
            }
            else{
                if(NativeCapture.PrepareCaptureTarget45("window",target,pid)!=target||NativeCapture.GetForegroundWindow()!=target)
                    throw new Exception("確認後に元の窓へ戻る");
                var capture=NativeCapture.Capture(target);
                if(capture.title!="Capture target 45"||capture.png.Length==0)throw new Exception("確認後も保持した窓を撮影する");
                Console.WriteLine("PASS 本体の確認後に元の窓を復帰・撮影する");
                foreach(var mode in new[]{"monitor","region"}){
                    NativeCapture.SetForegroundWindow(main.Handle);Application.DoEvents();
                    if(NativeCapture.PrepareCaptureTarget45(mode,target,pid)!=target||NativeCapture.GetForegroundWindow()!=target)
                        throw new Exception($"{mode} でも有効な外部窓へ復帰する");
                }
                Console.WriteLine("PASS monitor/region も有効な外部窓へ復帰する");
            }
            Reject(IntPtr.Zero,0,"対象なしでは撮影しない");
            FallbackZero(IntPtr.Zero,0,"対象なしでも monitor/region は Zero で続行する");
            Reject(main.Handle,(uint)Environment.ProcessId,"自アプリは撮影しない");
            FallbackZero(main.Handle,(uint)Environment.ProcessId,"自アプリ前面でも monitor/region は Zero で続行する");
            Reject(target,pid+1,"対象のプロセスが変わったら撮影しない");
            FallbackZero(target,pid+1,"対象のプロセスが変わっても monitor/region は Zero で続行する");
            child.StandardInput.WriteLine("hide");child.StandardInput.Flush();
            if(Read()!="hidden")throw new Exception("対象を隠す");
            Reject(target,pid,"対象が非表示なら撮影しない");
            FallbackZero(target,pid,"対象が非表示でも monitor/region は Zero で続行する");
            child.StandardInput.WriteLine("close");child.StandardInput.Flush();
            if(!child.WaitForExit(10000))throw new Exception("対象を閉じる");
            Reject(target,pid,"対象が消えても別の窓を撮影しない");
            FallbackZero(target,pid,"対象が閉じても monitor/region は Zero で続行する");
        }finally{if(!child.HasExited){child.Kill(entireProcessTree:true);child.WaitForExit();}}
    }
}

namespace TestEvidenceStudio
{
    internal static class AppIcon { public static Icon Load() => SystemIcons.Application; }
}
