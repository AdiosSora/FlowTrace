using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;
using System.Text.Json;
using System.Text.Json.Nodes;
using System.Drawing;
using System.Diagnostics;
using Serilog;

namespace TestEvidenceStudio;
internal sealed class MainForm : Form
{
    private const string Url="https://tes.local/index.html";
    private readonly WebView2 web=new(){Dock=DockStyle.Fill};
    private readonly string root=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),"KantanIntegration");
    private ProjectStore? store;
    private readonly MiniForm mini;
    private readonly NotifyIcon tray;
    private readonly System.Windows.Forms.Timer timer=new(){Interval=3000};
    private bool ready,training,closing,allowClose,hot1,hot2,hot3,hot4,hot5,delayedEdit,delayedTransition,blocked=true,capturePending,saveFailed;
    // v0.75 段階6: 保存は別の糸で動かす（大きいプロジェクトで画面が固まっていたため）。savesRunning は動いている保存の数
    private int savesRunning; private bool shuttingDown,hot6; private string delayedMode="window";
    // loadSeq は画面に読み込ませた回数。切り替え前の画面データの保存が、切り替え後のプロジェクトに入らないようにする
    private int loadSeq,savesStarted; private DateTime lastSaveDone=DateTime.MinValue;
    private readonly System.Windows.Forms.Timer shutdownTimer=new(){Interval=10000};
    private readonly System.Windows.Forms.Timer backupTimer=new(){Interval=30000};
    private bool backupBusy,switching; private int switchSeq; private TaskCompletionSource<bool>? switchAck; private string? lastBackupRaw; private DateTime lastBackupAt=DateTime.MinValue;
    private string backupStatus="まだバックアップなし";
    private IntPtr returnTo;
    private bool miniCommandPending, wasMinimized, returnToMini;
    private FormWindowState lastWindowState=FormWindowState.Normal;
    private (int Request,string Token,bool Edit,bool Delayed,bool Transition,string Mode,IntPtr Target,uint ProcessId)? captureCheck45;
    private int captureSequence45;
    private string contextToken="",delayedToken="";
    private string caseLabel="試験項目なし", shortcutText="未登録";
    public MainForm()
    {
        Text="FlowTrace v0.77";Icon=AppIcon.Load();MinimumSize=new Size(800,560);FitToScreen();
        Controls.Add(web); mini=new MiniForm(()=>Capture(false),()=>Capture(true),()=>CaptureClipboard(false),()=>ShowMain(),()=>miniHide(),MiniCommand,()=>Capture(false,false,true));
        Resize+=(_,_)=>{if(WindowState==FormWindowState.Minimized){if(!wasMinimized){wasMinimized=true;ShowMini();}}else{wasMinimized=false;lastWindowState=WindowState;mini.Hide();}};
        var menu=new ContextMenuStrip(); menu.Items.Add("メイン画面",null,(_,_)=>ShowMain());menu.Items.Add("ミニコントローラー",null,(_,_)=>MinimizeToMini());menu.Items.Add("終了",null,(_,_)=>Close());
        tray=new NotifyIcon{Icon=AppIcon.Load(),Text="FlowTrace",Visible=true,ContextMenuStrip=menu};tray.DoubleClick+=(_,_)=>ShowMain();
        timer.Tick+=(_,_)=>{timer.Stop();if(contextToken!=delayedToken){Notify("試験項目が変わったため撮影を中止しました。");return;}Capture(delayedEdit,true,delayedTransition,delayedMode);};
        backupTimer.Tick+=async(_,_)=>await RunBackup(false);backupTimer.Start();
        Shown+=async(_,_)=>await Initialize();
        FormClosing+=OnClosing;
        shutdownTimer.Tick+=(_,_)=>{shutdownTimer.Stop();Log.Warning("Windows の終了までに保存が終わりませんでした。待たずに閉じます");FinishShutdown();};
        void miniHide()=>mini.Hide();
    }
    // 初期の窓の大きさを、起動したモニターの作業領域に収める（1440×900 固定だと、小さい画面や縦置きの画面ではみ出していたため）
    private void FitToScreen()
    {
        var area=Screen.FromPoint(Cursor.Position).WorkingArea;
        int w=Math.Min(1440,(int)(area.Width*0.94)),h=Math.Min(900,(int)(area.Height*0.92));
        StartPosition=FormStartPosition.Manual;
        Bounds=new Rectangle(area.Left+(area.Width-w)/2,area.Top+(area.Height-h)/2,Math.Max(w,MinimumSize.Width),Math.Max(h,MinimumSize.Height));
    }
    private async Task Initialize()
    {
        try {
            Directory.CreateDirectory(root);
            var last=Path.Combine(root,"last-project.txt");string folder=File.Exists(last)?File.ReadAllText(last).Trim():Path.Combine(root,"projects","default");
            if(string.IsNullOrWhiteSpace(folder)||!Directory.Exists(folder))folder=Path.Combine(root,"projects","default");
            store=new ProjectStore(folder);
            var env=await CoreWebView2Environment.CreateAsync(null,Path.Combine(root,"webview"));await web.EnsureCoreWebView2Async(env);
            var core=web.CoreWebView2;
            core.Settings.AreBrowserAcceleratorKeysEnabled=false; // Application handles navigation and safe redraw; normal editing shortcuts remain enabled.
            core.Settings.IsPasswordAutosaveEnabled=false;core.Settings.IsGeneralAutofillEnabled=false;core.Settings.AreDevToolsEnabled=false;core.Settings.AreDefaultContextMenusEnabled=false;core.Settings.AreHostObjectsAllowed=false;core.Settings.IsWebMessageEnabled=true;
            core.SetVirtualHostNameToFolderMapping("tes.local",Path.Combine(AppContext.BaseDirectory,"ui"),CoreWebView2HostResourceAccessKind.DenyCors);
            core.NavigationStarting+=(_,e)=>{if(!string.Equals(e.Uri,Url,StringComparison.OrdinalIgnoreCase))e.Cancel=true;};
            core.NewWindowRequested+=(_,e)=>e.Handled=true;
            core.PermissionRequested+=(_,e)=>e.State=CoreWebView2PermissionState.Deny;
            core.AddWebResourceRequestedFilter("*",CoreWebView2WebResourceContext.All);
            core.WebResourceRequested+=(_,e)=>{if(!Uri.TryCreate(e.Request.Uri,UriKind.Absolute,out var u)||(u.Scheme!="http"&&u.Scheme!="https"))return;if(u.AbsoluteUri.StartsWith(ProjectStore.CaptureUrlPrefix,StringComparison.Ordinal)){e.Response=CaptureResponse(env,u.AbsoluteUri[ProjectStore.CaptureUrlPrefix.Length..]);return;}if(u.Host!="tes.local")e.Response=env.CreateWebResourceResponse(null,403,"Blocked","");};
            core.WebMessageReceived+=OnMessage;
            core.DownloadStarting+=(_,e)=>{
                var def=e.GetDeferral();bool prior=blocked;blocked=true;
                string requested=Path.GetFileName(e.ResultFilePath);
                bool report=((requested.StartsWith("FlowTrace_",StringComparison.Ordinal)||requested.StartsWith("簡単結合試験_",StringComparison.Ordinal))&&requested.EndsWith("結果.xlsx",StringComparison.OrdinalIgnoreCase)) || (requested.StartsWith("システム資産_",StringComparison.Ordinal)&&(requested.EndsWith(".xlsx",StringComparison.OrdinalIgnoreCase)||requested.EndsWith(".json",StringComparison.OrdinalIgnoreCase)||requested.EndsWith(".svg",StringComparison.OrdinalIgnoreCase)));
                e.Handled=true;
                void Result(string status,string message,string detail=""){
                    if(report)Send(new{type="download293",fileName=requested,status,message,detail});
                    else if(status!="completed")Notify(message);
                }
                try{
                    using var d=new SaveFileDialog{FileName=requested,OverwritePrompt=true,AddExtension=false,InitialDirectory=store!.Folder};
                    if(d.ShowDialog(this)!=DialogResult.OK){e.Cancel=true;Result("cancelled","出力をキャンセルしました。");return;}
                    e.ResultFilePath=d.FileName;
                    var operation=e.DownloadOperation;
                    EventHandler<object>? onState=null;
                    onState=(_,_)=>{
                        if(operation.State==CoreWebView2DownloadState.InProgress)return;
                        operation.StateChanged-=onState;
                        if(operation.State==CoreWebView2DownloadState.Completed){Result("completed","ファイルを保存しました。");return;}
                        var reason=operation.InterruptReason.ToString();
                        var cause=reason switch{
                            "FileAccessDenied"=>"保存先にアクセスできません。書き込み権限やExcelで開いていないか確認し、別の場所に保存してください。",
                            "FileNoSpace"=>"保存先の空き容量が不足しています。空き容量を確保するか、別の場所へ保存してください。",
                            "FileNameTooLong"=>"保存先のファイル名・パスが長すぎます。短いパスに変更してください。",
                            "FileTransientError"=>"保存先で一時的なファイルエラーが発生しました。ファイルの使用状況を確認して再試行してください。",
                            _=>"ファイルの保存が中断されました。保存先の権限・空き容量・ファイル使用状況を確認してください。"
                        };
                        Result("error",cause,reason);
                    };
                    operation.StateChanged+=onState;
                }catch(Exception ex){e.Cancel=true;Result("error","保存先を開けませんでした。別の保存先を選んで再試行してください。",ex.GetType().Name+": "+ex.Message);}
                finally{blocked=prior;def.Complete();}
            };
            RegisterKeys();core.Navigate(Url);
        }catch(Exception ex){MessageBox.Show(this,"起動できません。WebView2 Runtime と保存先を確認してください。\n"+ex.Message,"起動エラー");allowClose=true;Close();}
    }
    private void RegisterKeys()
    {
        const uint noRepeat=0x4000,shift=4,ctrl=2,alt=1,f8=0x77;
        hot1=NativeCapture.RegisterHotKey(Handle,1,noRepeat,f8);hot2=NativeCapture.RegisterHotKey(Handle,2,noRepeat|shift,f8);
        if(hot1&&hot2){hot3=NativeCapture.RegisterHotKey(Handle,3,noRepeat|ctrl|shift,f8);hot4=NativeCapture.RegisterHotKey(Handle,4,noRepeat|ctrl,f8);hot5=NativeCapture.RegisterHotKey(Handle,5,noRepeat|alt,f8);hot6=NativeCapture.RegisterHotKey(Handle,6,noRepeat|alt|shift,f8);shortcutText="F8 / Shift+F8"+(hot3?" / Ctrl+Shift+F8 遷移":" / 遷移キー競合")+(hot6?" / Alt+Shift+F8 範囲":"");Log.Information("撮影キー {Keys}",shortcutText);return;}
        if(hot1)NativeCapture.UnregisterHotKey(Handle,1);if(hot2)NativeCapture.UnregisterHotKey(Handle,2);
        hot1=NativeCapture.RegisterHotKey(Handle,1,noRepeat|ctrl|alt,f8);hot2=NativeCapture.RegisterHotKey(Handle,2,noRepeat|ctrl|alt|shift,f8);
        shortcutText=hot1&&hot2?"Ctrl+Alt+F8 / Ctrl+Alt+Shift+F8":"一部または全部が競合（遅延撮影を利用）";Log.Warning("撮影キーが競合 {Keys}",shortcutText);
    }
    protected override void WndProc(ref Message m){if(m.Msg==0x0312){if(m.WParam.ToInt32()==1)Capture(false);if(m.WParam.ToInt32()==2)Capture(true);if(m.WParam.ToInt32()==3)Capture(false,false,true);if(m.WParam.ToInt32()==4)MiniCommand("next");if(m.WParam.ToInt32()==5)MiniCommand("undo");if(m.WParam.ToInt32()==6)Capture(false,false,false,"region");return;}base.WndProc(ref m);}
    private void Send(object value){if(web.CoreWebView2!=null)web.CoreWebView2.PostWebMessageAsJson(JsonSerializer.Serialize(value));}
    // v0.75 段階2: https://captures75.tes.local/<sha256>.png を、開いているプロジェクトの captures フォルダーから返す。名前は sha256 の形に限り、ほかは 404。
    // tes.local（仮想ホスト）の下に置くと WebResourceRequested が呼ばれず画像が出なかった（実機で確認）ので、割り当てていない別のホスト名にした。画面（https://tes.local）から fetch するので CORS の許可を付ける
    private CoreWebView2WebResourceResponse CaptureResponse(CoreWebView2Environment env,string name){try{var path=name.EndsWith(".png",StringComparison.Ordinal)?store?.CaptureFile(name[..^4]):null;if(path is null)return env.CreateWebResourceResponse(null,404,"Not Found","");return env.CreateWebResourceResponse(new MemoryStream(File.ReadAllBytes(path)),200,"OK","Content-Type: image/png\r\nCache-Control: no-cache\r\nAccess-Control-Allow-Origin: https://tes.local");}catch(Exception ex){return env.CreateWebResourceResponse(null,500,"Error","X-Error: "+ex.GetType().Name);}}
    private void SendState(JsonObject? state){saveFailed=false;ready=true;capturePending=false;captureCheck45=null;mini.SetCapturePrompt("",_=>{});miniCommandPending=false;blocked=true;training=false;contextToken="";lastBackupRaw=null;lastBackupAt=DateTime.MinValue;var backupFolder=SnapshotBackup.Location(root,store!.Folder);backupStatus="まだバックアップなし";try{if(Directory.Exists(backupFolder)){var latest=Directory.GetFiles(backupFolder,"*.snapshot.json").OrderByDescending(x=>x,StringComparer.Ordinal).FirstOrDefault();if(latest!=null)backupStatus="前回の世代: "+File.GetLastWriteTime(latest).ToString("yyyy/MM/dd HH:mm:ss")+"（整合性未再検証）";}}catch(Exception ex){backupStatus="バックアップ状態取得失敗: "+ex.Message;}Send(new{type="load",loadId=++loadSeq,state=store.ToRefs(state),folder=store.Folder,shortcuts=shortcutText,imageRefs=true,backupFolder,backupStatus});StartCleanup();}
    // v0.75 段階6: 開いたプロジェクトの使っていない撮影画像を、裏でごみ箱へ移す（7日より古いものだけ）
    private async void StartCleanup(){var target=store;if(target is null)return;try{var r=await Task.Run(()=>CaptureCleanup.Run(target));Log.Information("撮影画像の片付け 移動 {Moved} 一時ファイル {Temp} 残した {Kept} {Warning}",r.Moved,r.TempRemoved,r.Kept,r.Warning);if(IsDisposed||!ReferenceEquals(store,target))return;if(r.Moved>0)Notify($"使っていない撮影画像 {r.Moved} 枚をごみ箱へ移しました（7日より前のもの）。");else if(r.Warning!="")Notify(r.Warning);}catch(Exception ex){Log.Warning(ex,"撮影画像を片付けられません");}}
    private void OnMessage(object? sender,CoreWebView2WebMessageReceivedEventArgs e)
    {
        if(!string.Equals(e.Source,Url,StringComparison.OrdinalIgnoreCase))return;
        string type="";int rev=0;
        try {
            var m=JsonNode.Parse(e.WebMessageAsJson)!.AsObject();type=m["type"]?.GetValue<string>()??"";
            switch(type){
                case "ready": WithSwitchAsync(LoadInitialAsync,type);break;
                // 切り替え中の保存も受け付けて今のプロジェクトに入れる。切り替えは保存が静まってから行う（SettleSavesAsync）
                case "save": if(!ready||(m["loadId"] is JsonValue lid&&lid.GetValue<int>()!=loadSeq))break;rev=m["rev"]?.GetValue<int>()??0;StartSave(rev,m["state"]!.AsObject());break;
                case "context": contextToken=m["token"]?.GetValue<string>()??""; blocked=m["blocked"]?.GetValue<bool>()??true;caseLabel=m["label"]?.GetValue<string>()??"試験項目なし";mini.UpdateStatus(ReadMiniStatus(m));RefreshMini();break;
                case "captureNotice": mini.SetNotice(m["message"]?.GetValue<string>()??"");break;
                case "capturePrompt": {
                    var promptId=m["id"]?.GetValue<string>()??"";
                    var message=m["message"]?.GetValue<string>()??"";
                    mini.SetCapturePrompt(message,ok=>Send(new{type="captureAnswer",id=promptId,ok}));
                    if(!string.IsNullOrEmpty(message)){
                        if(WindowState==FormWindowState.Minimized)ShowMini();
                        else if(!ContainsFocus)ShowMain();
                    }
                    break;
                }
                case "captureDecision": {
                    var req=m["request"]?.GetValue<int>()??0;
                    var pending=captureCheck45;
                    if(pending is null||req!=pending.Value.Request){if(req>0)Send(new{type="captureFinished",request=req});break;}
                    captureCheck45=null;capturePending=false;RefreshMini();
                    var q=pending.Value;
                    if(m["ok"]?.GetValue<bool>()==true&&q.Token==contextToken&&m["token"]?.GetValue<string>()==q.Token)
                        Capture(q.Edit,q.Delayed,q.Transition,q.Mode,true,q.Target,q.ProcessId,q.Request);
                    else Send(new{type="captureFinished",request=q.Request});
                    break;
                }
                case "miniDone": miniCommandPending=false;RefreshMini();break;
                case "captureAccepted": capturePending=false;if(m["edit"]?.GetValue<bool>()==true){blocked=true;ShowMain();}else {mini.SetNotice("撮影しました："+(m["number"]?.GetValue<string>()??""));tray.ShowBalloonTip(1000,"撮影しました",m["number"]?.GetValue<string>()??"",ToolTipIcon.Info);}RefreshMini();break;
                case "captureRejected": capturePending=false;RefreshMini();Notify(m["message"]?.GetValue<string>()??"撮影を登録できませんでした。");break;
                case "delayTransition": case "delayCapture": if(!ready||blocked||capturePending||timer.Enabled||switching||m["token"]?.GetValue<string>()!=contextToken){Notify("撮影できる試験項目を選択してください。");break;}delayedToken=contextToken;delayedTransition=type=="delayTransition";delayedEdit=m["edit"]?.GetValue<bool>()??false;delayedMode=CaptureMode(m["mode"]?.GetValue<string>());WindowState=FormWindowState.Minimized;timer.Start();RefreshMini();Send(new{type="delayNotice",message="3秒以内に試験対象ウィンドウへ切り替えてください。"});break;
                case "mini": MinimizeToMini();break;
                case "showMain": ShowMain();break;
                case "copyText": Clipboard.SetText(m["text"]?.GetValue<string>()??"");break;
                case "clipboard": if(m["token"]?.GetValue<string>()!=contextToken){Notify("確認先が変わりました。");break;}CaptureClipboard(false);break;
                case "restoreFocus": if(saveFailed){ShowMain();Notify("保存に失敗したためメイン画面に留まります。");break;}if(returnToMini)MinimizeToMini();else if(WindowState==FormWindowState.Minimized)WindowState=lastWindowState;if(returnTo!=IntPtr.Zero&&NativeCapture.IsWindow(returnTo)&&!NativeCapture.SetForegroundWindow(returnTo))Notify("元のウィンドウに手動で戻ってください。");returnTo=IntPtr.Zero;returnToMini=false;break;
                case "zoom48":
                    var direction=m["direction"]?.GetValue<int>()??0;
                    if(direction>=-1&&direction<=1)web.ZoomFactor=direction==0?1.0:Math.Clamp(Math.Round(web.ZoomFactor+direction*0.1,2),0.7,1.8);
                    break;
                case "switchReady": if(m["seq"]?.GetValue<int>()==switchSeq)switchAck?.TrySetResult(m["ok"]?.GetValue<bool>()??false);break;
                case "projectOpen": WithSwitchAsync(SelectProject,type);break;
                case "projectNew": WithSwitchAsync(NewProject,type);break;
                case "projectRecent42": WithSwitchAsync(()=>OpenRecent42(m["folder"]?.GetValue<string>()??""),type);break;
                case "projectClone42": WithSwitchAsync(CloneProject42,type);break;
                case "projectFolder42": Process.Start(new ProcessStartInfo{FileName=store!.Folder,UseShellExecute=true});break;
                case "restoreBackup": WithSwitchAsync(RestoreBackup,type);break;
                case "exportBackup": WithSwitchAsync(ExportBackup,type);break;
                case "openSample": WithSwitchAsync(OpenSample,type);break;
                case "backupNow": _=RunBackup(true);break;
                case "backupStatus": Send(new{type="backupStatus",status=backupStatus,busy=backupBusy});break;
                case "restoreSnapshot": WithSwitchAsync(RestoreSnapshot,type);break;
                case "restorePrevious": WithSwitchAsync(RestorePrevious,type);break;
                case "loadFailed": ready=false;blocked=true;Send(new{type="loadError",message=m["message"]?.GetValue<string>()??"読み込みデータの検証に失敗しました。"});break;
                case "closeReady": if(shuttingDown){FinishShutdown();break;}allowClose=true;Close();break;
                case "closeFailed": if(shuttingDown){Log.Warning("Windows の終了の前に保存できませんでした");FinishShutdown();break;}closing=false;MessageBox.Show(this,"編集画面やダイアログを閉じ、保存が完了してから終了してください。保存エラー時は保存先を確認して再保存し、必要に応じてZIPバックアップを出力してください。");break;
            }
        }catch(Exception ex){Log.Error(ex,"画面からの依頼 {Type} を処理できません",type);if(type=="save"){saveFailed=true;Send(new{type="saveError",rev,message=ex.Message});}else {capturePending=false;Notify(ex.Message);}if(type is "ready") {ready=false;Send(new{type="loadError",message=ex.Message});}}
    }
    // 画面側から届いた「現在の試験」の情報を、ミニコントローラーの表示用にまとめる（項目がない旧形式でも動く）
    private MiniStatus ReadMiniStatus(JsonObject m)
    {
        string S(string k)=>m[k] is JsonValue v&&v.TryGetValue(out string? t)?t??"":"";
        int N(string k)=>m[k] is JsonValue v&&v.TryGetValue(out int n)?n:(m[k] is JsonValue d&&d.TryGetValue(out double x)?(int)x:0);
        bool B(string k,bool fallback=false)=>m[k] is JsonValue v&&v.TryGetValue(out bool b)?b:fallback;
        return new MiniStatus(caseLabel,S("no"),S("action"),S("check"),S("checkResult"),N("checkNo"),N("checkCount"),N("evidence"),B("evidenceOk",true),N("done"),N("total"),S("status"),S("guide"),S("reason"),shortcutText,B("canOK"),B("canJudge"),B("canPrev"),B("canNext"));
    }
    private void ShowMain(){mini.Hide();if(WindowState==FormWindowState.Minimized)WindowState=lastWindowState;Show();Activate();}
    private void MinimizeToMini(){WindowState=FormWindowState.Minimized;ShowMini();}
    private void ShowMini(){RefreshMini();mini.PlaceNear(WindowState==FormWindowState.Normal?Bounds:RestoreBounds);if(!mini.Visible)mini.Show();}
    private void RefreshMini(){mini.SetBusy(!ready||blocked||capturePending||timer.Enabled||closing||saveFailed||miniCommandPending||switching);}
    private void MiniCommand(string a){if(!ready||blocked||capturePending||timer.Enabled||miniCommandPending||saveFailed||switching)return;miniCommandPending=true;RefreshMini();Send(new{type="miniAction",action=a,token=contextToken});}
    private void Notify(string msg){mini.SetNotice(msg);RefreshMini();Send(new{type="notice",message=msg});if(!ContainsFocus)tray.ShowBalloonTip(1800,"FlowTrace",msg,ToolTipIcon.Info);}
    private void Capture(bool edit,bool delayed=false,bool transition=false,string mode="window",bool approved45=false,IntPtr target45=default,uint process45=0,int request45=0)
    {
        if(!ready||capturePending||((!delayed||approved45)&&blocked)||closing||timer.Enabled||saveFailed||switching||string.IsNullOrEmpty(contextToken)){if(approved45)Send(new{type="captureFinished",request=request45});Notify("試験項目を選択し、編集やダイアログを閉じてから撮影してください。");return;}
        if(!approved45){var target=NativeCapture.GetForegroundWindow();capturePending=true;var request=++captureSequence45;captureCheck45=(request,contextToken,edit,delayed,transition,mode,target,NativeCapture.WindowProcessId(target));RefreshMini();Send(new{type="captureCheck",request,token=contextToken,transition,mode});return;}
        if(training){capturePending=false;Send(new{type="captureFinished",request=request45});Send(new{type="simulate",edit});if(edit)ShowMain();return;}
        var token45=contextToken;capturePending=true;RefreshMini();
        bool wasMini=mini.Visible;try{
            var h=NativeCapture.PrepareCaptureTarget45(mode,target45,process45);
            if(wasMini){mini.Hide();NativeCapture.DwmFlush();}
            var cap=mode switch{"monitor"=>CaptureMonitor(h),"region"=>CaptureRegion(h),_=>NativeCapture.Capture(h)};
            if(cap is not var (png,width,height,title)){capturePending=false;Notify("範囲の指定をやめました。");return;}
            if(token45!=contextToken)throw new InvalidOperationException("試験項目または確認先が変わったため撮影を中止しました。");
            returnTo=NativeCapture.IsOwn(h)?IntPtr.Zero:h;returnToMini=wasMini||WindowState==FormWindowState.Minimized;string key=store!.AddImage(png);capturePending=true;RefreshMini();
            Log.Information("撮影 {Mode} {W}x{H}",mode,width,height);
            Send(new{type="capture",request=request45,edit,transition,token=token45,imageKey=key,imageData=ProjectStore.CaptureUrl(key),width,height,windowTitle=title,at=DateTimeOffset.UtcNow.ToString("O"),source=mode});
            StartOcr(key,png);
        }catch(Exception ex){capturePending=false;Log.Warning(ex,"撮影できません {Mode}",mode);Notify(ex.Message);}finally{Send(new{type="captureFinished",request=request45});if(wasMini&&WindowState==FormWindowState.Minimized)ShowMini();}
    }
    private static string CaptureMode(string? m)=>m is "monitor" or "region"?m:"window";
    // モニター全体: 前面の窓があるモニター（なければマウスのあるモニター）を撮る
    private static (byte[],int,int,string)? CaptureMonitor(IntPtr h){
        var screen=h!=IntPtr.Zero&&!NativeCapture.IsOwn(h)?Screen.FromHandle(h):Screen.FromPoint(Cursor.Position);
        using var bitmap=NativeCapture.CaptureArea(screen.Bounds);
        var title=NativeCapture.IsOwn(h)?"":NativeCapture.WindowTitle(h);
        return(NativeCapture.ToPng(bitmap),bitmap.Width,bitmap.Height,"モニター全体"+(title.Length>0?"（"+title+"）":""));
    }
    // 範囲を指定: 止めた画面の上で囲んでもらう。やめたときは null
    private (byte[],int,int,string)? CaptureRegion(IntPtr h){
        capturePending=true;RefreshMini();
        try{
            var picked=RegionPicker.Pick();if(picked is null)return null;
            using var image=picked.Value.image;var title=NativeCapture.IsOwn(h)?"":NativeCapture.WindowTitle(h);
            return(NativeCapture.ToPng(image),image.Width,image.Height,"範囲を指定"+(title.Length>0?"（"+title+"）":""));
        }finally{capturePending=false;RefreshMini();}
    }
    // v0.75 段階6: 撮った画像の文字を読み、画面へ送る（保存はしない）。読めなくても撮影はそのまま
    private void StartOcr(string key,byte[] png){
        var target=store;
        _=Task.Run(async()=>{try{var watch=Stopwatch.StartNew();var text=await OcrReader.ReadAsync(png);if(text is null)return;Log.Information("文字認識 {Ms}ms {Chars}文字",watch.ElapsedMilliseconds,text.Length);
            if(IsDisposed)return;BeginInvoke(()=>{if(!IsDisposed&&store==target)Send(new{type="ocr",imageKey=key,text,lang=OcrReader.Language});});}
            catch(Exception ex){Log.Warning(ex,"文字認識に失敗");}});
    }
    // v0.75 段階6: 保存を別の糸で行い、終わったら画面へ知らせる。画面は一度に1つしか保存を送らない（app-core.js の saveInFlight75）
    private async void StartSave(int rev,JsonObject st){
        var target=store!;savesRunning++;savesStarted++;var watch=Stopwatch.StartNew();
        try{
            var keys=await Task.Run(()=>target.Save(st));
            if(watch.ElapsedMilliseconds>=SlowSaveMs)Log.Information("保存に時間がかかりました {Ms}ms rev {Rev}",watch.ElapsedMilliseconds,rev);
            if(IsDisposed||target!=store)return;
            saveFailed=false;training=false;Send(new{type="saved",rev,keys,at=DateTimeOffset.Now.ToString("O")});
        }catch(Exception ex){
            Log.Error(ex,"保存に失敗 rev {Rev}",rev);
            if(IsDisposed||target!=store)return;
            saveFailed=true;Send(new{type="saveError",rev,message=ex.Message});
        }finally{
            savesRunning--;lastSaveDone=DateTime.UtcNow;if(!IsDisposed)RefreshMini();
        }
    }
    // 切り替え・控えの作成の直前に呼ぶ。保存の応答を受けた画面が続きの保存を送るので、少しの間、次の保存が来ないことまで待つ。
    // false は終了処理が始まったので中止する、の意味。このあと切り替えまで await を挟まないこと
    private async Task<bool> SettleSavesAsync(){
        while(!IsDisposed&&!shuttingDown&&(savesRunning>0||DateTime.UtcNow-lastSaveDone<SaveQuiet))await Task.Delay(50);
        if(IsDisposed||shuttingDown||closing)return false;
        if(saveFailed)throw new InvalidOperationException("保存に失敗したため中止しました。再保存してからやり直してください。");
        return true;
    }
    private static readonly TimeSpan SaveQuiet=TimeSpan.FromMilliseconds(500);
    private void NotifyEditsStayed(int savesBefore){if(savesStarted!=savesBefore)Notify("処理中の変更は、切り替える前のプロジェクトに保存されています。");}
    private const int SlowSaveMs=500;
    private void CaptureClipboard(bool edit)
    {
        try {
        if(!ready||blocked||capturePending||training||saveFailed||timer.Enabled||closing||switching){Notify("実撮影モードで試験項目を選択してください。");return;}
        var html=Clipboard.ContainsText(TextDataFormat.Html)?Clipboard.GetText(TextDataFormat.Html):"";
        var text=Clipboard.ContainsText(TextDataFormat.UnicodeText)?Clipboard.GetText(TextDataFormat.UnicodeText):"";
        if(html.Contains("<table",StringComparison.OrdinalIgnoreCase)||text.Contains('\t')||(!Clipboard.ContainsImage()&&!string.IsNullOrEmpty(text))){if(html.Length+text.Length>12000000)throw new InvalidDataException("クリップボードが大きすぎます。");capturePending=true;RefreshMini();Send(new{type="clipboardData",token=contextToken,html,text});return;}
        if(!Clipboard.ContainsImage()){Notify("クリップボードに登録できるデータがありません。");return;}
        using var im=Clipboard.GetImage();if(im is null)return;
        using var stream=new MemoryStream();im.Save(stream,System.Drawing.Imaging.ImageFormat.Png);var png=stream.ToArray();string key=store!.AddImage(png);returnTo=IntPtr.Zero;returnToMini=WindowState==FormWindowState.Minimized;capturePending=true;RefreshMini();
        Send(new{type="capture",edit,token=contextToken,imageKey=key,imageData=ProjectStore.CaptureUrl(key),width=im.Width,height=im.Height,windowTitle="クリップボード画像",at=DateTimeOffset.UtcNow.ToString("O"),source="clipboard",returnToMini});
        }catch(Exception ex){capturePending=false;Notify("画像を登録できません："+ex.Message);}
    }
    private async void WithSwitchAsync(Func<Task> action,string type){
        if(switching||backupBusy||closing){
            if(type=="ready"){ready=false;Send(new{type="loadError",message="読み込み処理が競合しました。"});}
            else Notify("バックアップまたは終了処理中です。");
            return;
        }
        switching=true;RefreshMini();int held=0;
        try{
            if(type!="ready"){held=++switchSeq;if(!await HoldScreenAsync(held))return;}
            await action();
        }
        catch(Exception ex){
            Log.Error(ex,"画面からの依頼 {Type} を処理できません",type);
            if(!IsDisposed){
                capturePending=false;Notify(ex.Message);
                if(type=="ready"){ready=false;Send(new{type="loadError",message=ex.Message});}
            }
        }finally{
            switching=false;
            // 成功・取り消し・中止・例外のどれでも、画面の操作停止を解く
            if(!IsDisposed){if(held!=0)Send(new{type="switchEnd",seq=held});RefreshMini();}
        }
    }
    // 画面に入力を確定・保存させて操作を止める。編集中などで画面が断ったとき（理由は画面が知らせる）は false
    private async Task<bool> HoldScreenAsync(int seq){
        var ack=switchAck=new TaskCompletionSource<bool>(TaskCreationOptions.RunContinuationsAsynchronously);
        Send(new{type="switchBegin",seq});
        if(await Task.WhenAny(ack.Task,Task.Delay(TimeSpan.FromSeconds(15)))!=ack.Task){Notify("画面の応答がないため中止しました。");return false;}
        return await ack.Task&&!IsDisposed&&!shuttingDown&&!closing;
    }
    private async Task LoadInitialAsync(){
        var target=store!;
        var data=await Task.Run(()=>target.Load(refs:true));
        if(IsDisposed||shuttingDown||!ReferenceEquals(store,target))return;
        SendState(data);
    }
    private static void DeleteRestoredFolder(ProjectStore target){
        string folder=target.Folder;target.Dispose();
        try{if(Directory.Exists(folder))Directory.Delete(folder,true);}
        catch(Exception cleanup){Log.Warning(cleanup,"切替に失敗した復元フォルダーを片づけられません: {Folder}",folder);}
    }
    private bool ConfirmSwitch(){if(savesRunning>0){Notify("保存が終わってから切り替えてください。");return false;}return Confirm();}
    private bool Confirm()=>!backupBusy&&!saveFailed&&!capturePending&&!timer.Enabled&&MessageBox.Show(this,"現在のプロジェクトを閉じて切り替えます。よろしいですか？","プロジェクト",MessageBoxButtons.OKCancel)==DialogResult.OK;
    private void Switch(ProjectStore next,JsonObject? state){var refs=next.ToRefs(state);File.WriteAllText(Path.Combine(root,"last-project.txt"),next.Folder);store?.Dispose();store=next;SendState(refs);}
    private async Task SelectProject(){
        if(!ConfirmSwitch())return;
        using var d=new FolderBrowserDialog{Description="project.db があるプロジェクトフォルダーを選択"};
        if(d.ShowDialog(this)!=DialogResult.OK)return;
        if(IsDisposed||shuttingDown||closing)return;
        if(saveFailed||backupBusy)throw new InvalidOperationException("保存・バックアップ処理中のためプロジェクトを切り替えられません。");
        string selected=Path.GetFullPath(d.SelectedPath);
        if(!File.Exists(Path.Combine(selected,"project.db")))throw new InvalidOperationException("project.db がありません。");
        if(selected==store!.Folder)return;
        int savesBefore=savesStarted;
        var (next,data)=await Task.Run(()=>{var opened=new ProjectStore(selected);try{return (opened,opened.Load(refs:true));}catch{opened.Dispose();throw;}});
        try{if(!await SettleSavesAsync()){next.Dispose();return;}Switch(next,data);NotifyEditsStayed(savesBefore);}catch{if(!ReferenceEquals(store,next))next.Dispose();throw;}
    }
    private async Task NewProject(){
        if(!ConfirmSwitch())return;
        using var d=new FolderBrowserDialog{Description="空のフォルダーを選択、または新規作成"};
        if(d.ShowDialog(this)!=DialogResult.OK||!await SettleSavesAsync())return;
        if(Directory.EnumerateFileSystemEntries(d.SelectedPath).Any())throw new InvalidOperationException("空のフォルダーを指定してください。");
        var next=new ProjectStore(d.SelectedPath);try{Switch(next,null);}catch{if(!ReferenceEquals(store,next))next.Dispose();throw;}
    }
    private async Task OpenRecent42(string folder){
        if(!ConfirmSwitch())return;
        if(IsDisposed||shuttingDown||closing)return;
        if(saveFailed||backupBusy)throw new InvalidOperationException("保存・バックアップ処理中のためプロジェクトを切り替えられません。");
        string target=Path.GetFullPath(folder);
        if(target==store!.Folder)return;
        if(!File.Exists(Path.Combine(target,"project.db")))throw new InvalidOperationException("プロジェクトが見つかりません。");
        int savesBefore=savesStarted;
        var (next,state)=await Task.Run(()=>{var opened=new ProjectStore(target);try{return (opened,opened.Load(refs:true));}catch{opened.Dispose();throw;}});
        try{if(!await SettleSavesAsync()){next.Dispose();return;}Switch(next,state);NotifyEditsStayed(savesBefore);}catch{if(!ReferenceEquals(store,next))next.Dispose();throw;}
    }
    private async Task CloneProject42(){
        if(!ConfirmSwitch())return;
        var source=store!;
        if(source.CommittedSnapshot() is null)throw new InvalidOperationException("保存済みデータがありません。");
        using var d=new FolderBrowserDialog{Description="複製先の空フォルダーを選択"};
        if(d.ShowDialog(this)!=DialogResult.OK)return;
        if(IsDisposed||shuttingDown||closing)return;
        if(saveFailed||backupBusy)throw new InvalidOperationException("保存・バックアップ処理中のため複製できません。");
        string selected=Path.GetFullPath(d.SelectedPath);
        if(Directory.EnumerateFileSystemEntries(selected).Any())throw new InvalidOperationException("空のフォルダーを指定してください。");
        if(!await SettleSavesAsync())return;
        Notify("プロジェクトを複製しています…");
        int savesBefore=savesStarted;
        var (next,checkedState)=await Task.Run(()=>source.CopyTo(selected,pooling:false));
        try{if(!await SettleSavesAsync()){next.Dispose();return;}Switch(next,checkedState);NotifyEditsStayed(savesBefore);}
        catch{if(!ReferenceEquals(store,next))next.Dispose();throw;}
    }
    private async Task RunBackup(bool manual){
        if(backupBusy||switching||!ready||saveFailed||closing||savesRunning>0||store is null)return;
        var project=store.Folder;string? raw;try{raw=store.CommittedSnapshot();}catch(Exception ex){backupStatus="バックアップ失敗: "+ex.Message;Send(new{type="backupStatus",status=backupStatus,busy=false});return;}if(raw is null)return;
        if(!manual&&(raw==lastBackupRaw||DateTime.UtcNow-lastBackupAt<TimeSpan.FromMinutes(15)))return;
        backupBusy=true;backupStatus="バックアップ作成中…";Send(new{type="backupStatus",status=backupStatus,busy=true});
        try{var result=await Task.Run(()=>SnapshotBackup.Create(project,SnapshotBackup.Location(root,project),raw));
            lastBackupRaw=raw;lastBackupAt=DateTime.UtcNow;backupStatus=$"{DateTime.Now:yyyy/MM/dd HH:mm:ss} {(result.Created?"完了":"同じ内容の世代を確認")}・画像 {result.Images}件（新規 {result.NewImages}件）"+(string.IsNullOrEmpty(result.Warning)?"":" / "+result.Warning);
        }catch(Exception ex){Log.Error(ex,"バックアップに失敗");backupStatus="バックアップ失敗: "+ex.Message;}
        finally{backupBusy=false;if(!IsDisposed)Send(new{type="backupStatus",status=backupStatus,busy=false});}
    }
    private async Task RestoreSnapshot(){if(!ConfirmSwitch())return;using var d=new OpenFileDialog{Filter="世代バックアップ (*.snapshot.json)|*.snapshot.json",InitialDirectory=SnapshotBackup.Location(root,store!.Folder)};if(d.ShowDialog(this)!=DialogResult.OK||!await SettleSavesAsync())return;var next=new ProjectStore(Path.Combine(root,"projects","recovered-"+Guid.NewGuid().ToString("N")));try{var st=SnapshotBackup.Restore(d.FileName,next.Folder);next.Save(st);Switch(next,next.Load(refs:true));}catch{next.Dispose();throw;}}
    private async Task RestoreBackup(){
        if(!ConfirmSwitch())return;
        using var d=new OpenFileDialog{Filter="プロジェクトバックアップ (*.zip)|*.zip"};
        if(d.ShowDialog(this)!=DialogResult.OK)return;
        if(IsDisposed||shuttingDown||closing)return;
        if(saveFailed||backupBusy)throw new InvalidOperationException("保存・バックアップ処理中のため復元できません。");
        string fileName=d.FileName,projectsFolder=Path.Combine(root,"projects");
        Notify("バックアップを復元しています…");
        int savesBefore=savesStarted;
        var (next,state)=await Task.Run(()=>{var restored=ProjectBackup.Restore(fileName,projectsFolder,out var restoredState);return (restored,restoredState);});
        try{if(!await SettleSavesAsync()){DeleteRestoredFolder(next);return;}Switch(next,state);NotifyEditsStayed(savesBefore);}
        catch{if(!ReferenceEquals(store,next))DeleteRestoredFolder(next);throw;}
    }
    private async Task ExportBackup(){
        if(savesRunning>0||saveFailed)throw new InvalidOperationException("保存が完了してから控えを作成してください。");
        using var d=new SaveFileDialog{Filter="プロジェクトバックアップ (*.zip)|*.zip",FileName="FlowTrace_バックアップ.zip",OverwritePrompt=false};
        if(d.ShowDialog(this)!=DialogResult.OK||!await SettleSavesAsync())return;
        var target=store!;
        var raw=target.CommittedSnapshot()??throw new InvalidOperationException("保存済みデータがありません。");
        string fileName=d.FileName,sourceFolder=target.Folder;
        Notify("バックアップを作成しています…");
        await Task.Run(()=>{var state=JsonNode.Parse(raw)!.AsObject();ProjectBackup.Create(fileName,sourceFolder,state);});
        if(!IsDisposed)Notify("バックアップを保存しました。");
    }
    // 同梱のサンプル（植物の観察記録）を、新しいプロジェクトとして開く。今のプロジェクトは変更しない
    private async Task OpenSample(){if(!ConfirmSwitch()||!await SettleSavesAsync())return;var path=Path.Combine(AppContext.BaseDirectory,"samples","FlowTrace_sample.json");if(!File.Exists(path))throw new InvalidOperationException("サンプルが見つかりません: "+path);var st=JsonNode.Parse(File.ReadAllText(path))!.AsObject();ProjectStore.Validate(st);var next=new ProjectStore(Path.Combine(root,"projects","sample-"+DateTime.Now.ToString("yyyyMMdd-HHmmss")));try{next.Save(st,true);Switch(next,next.Load(refs:true));Notify("サンプル（植物の観察記録）を新しいプロジェクトとして開きました。");}catch{next.Dispose();throw;}}
    private async Task RestorePrevious(){
        if(!ConfirmSwitch())return;
        if(IsDisposed||shuttingDown||closing)return;
        if(!await SettleSavesAsync())return;
        if(backupBusy)throw new InvalidOperationException("バックアップ処理中のため復元できません。");
        var source=store!;
        // 裏の作業中の保存で「前回」がずれないよう、確認した時点の内容をここで取り出す
        var previousRaw=source.PreviousSnapshot()??throw new InvalidOperationException("前回保存データがありません。");
        string dest=Path.Combine(root,"projects","recovered-"+Guid.NewGuid().ToString("N"));
        Notify("前回保存から復元しています…");
        int savesBefore=savesStarted;
        var (next,checkedState)=await Task.Run(()=>{
            try{return source.CopyTo(dest,pooling:false,raw:previousRaw);}
            catch{try{if(Directory.Exists(dest))Directory.Delete(dest,true);}catch(Exception cleanup){Log.Warning(cleanup,"前回復元途中のフォルダーを片づけられません: {Folder}",dest);}throw;}
        });
        try{if(!await SettleSavesAsync()){DeleteRestoredFolder(next);return;}Switch(next,checkedState);NotifyEditsStayed(savesBefore);}
        catch{if(!ReferenceEquals(store,next))DeleteRestoredFolder(next);throw;}
    }
    // v0.75 段階6: Windows の終了・サインアウトでも、閉じる前に保存する。以前はそのまま閉じて、最後の数秒の変更が残らなかった。
    // 終了を少し待ってもらい（理由は Windows の終了の画面に出る）、画面に保存させてから閉じる。10秒で終わらなければ待たずに閉じる
    private void ShutdownSave(FormClosingEventArgs e){
        e.Cancel=true;if(shuttingDown)return;
        shuttingDown=true;closing=true;Log.Information("Windows の終了を受け取りました。保存してから閉じます");
        try{NativeCapture.ShutdownBlockReasonCreate(Handle,"FlowTrace が試験データを保存しています");}catch(Exception ex){Log.Warning(ex,"終了を待ってもらえません");}
        shutdownTimer.Start();Send(new{type="flushShutdown"});
    }
    private void FinishShutdown(){
        shutdownTimer.Stop();try{NativeCapture.ShutdownBlockReasonDestroy(Handle);}catch(Exception ex){Log.Warning(ex,"終了の理由を消せません");}
        Log.Information("Windows の終了に合わせて閉じます");allowClose=true;Close();
    }
    private void OnClosing(object? sender,FormClosingEventArgs e){if(allowClose)return;if(e.CloseReason==CloseReason.WindowsShutDown){if(!ready)return;ShutdownSave(e);return;}if(switching){e.Cancel=true;Notify("撮影・保存・バックアップの処理が終わってから終了してください。");return;}if(!ready)return;e.Cancel=true;if(closing)return;if(capturePending||timer.Enabled||backupBusy||savesRunning>0){Notify("撮影・保存・バックアップの処理が終わってから終了してください。");return;}closing=true;Send(new{type="flushClose"});}
    protected override void Dispose(bool disposing){if(disposing){if(hot1)NativeCapture.UnregisterHotKey(Handle,1);if(hot2)NativeCapture.UnregisterHotKey(Handle,2);if(hot3)NativeCapture.UnregisterHotKey(Handle,3);if(hot4)NativeCapture.UnregisterHotKey(Handle,4);if(hot5)NativeCapture.UnregisterHotKey(Handle,5);if(hot6)NativeCapture.UnregisterHotKey(Handle,6);timer.Dispose();shutdownTimer.Dispose();backupTimer.Dispose();tray.Visible=false;tray.Dispose();mini.Dispose();store?.Dispose();}base.Dispose(disposing);}
}
