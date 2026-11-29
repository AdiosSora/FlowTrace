using System.IO.Compression;
using System.Security.Cryptography;
using System.Text;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Imaging;
using System.Text.Json.Nodes;
using TestEvidenceStudio;

static void Check(bool pass,string label){if(!pass)throw new Exception("FAIL "+label);Console.WriteLine("PASS "+label);}
static void Reject(Action a,string label,string? contains=null){try{a();}catch(InvalidDataException ex){if(contains is not null&&!ex.Message.Contains(contains,StringComparison.Ordinal))throw new Exception($"FAIL {label} (unexpected message: {ex.Message})");Console.WriteLine("PASS "+label);return;}throw new Exception("FAIL "+label);}
string root=Path.Combine(Path.GetTempPath(),"flowtrace-native80-"+Guid.NewGuid().ToString("N"));Directory.CreateDirectory(root);
try{
    using var bitmap=new Bitmap(30,10);bitmap.SetPixel(1,1,Color.Blue);using var stream=new MemoryStream();bitmap.Save(stream,ImageFormat.Png);
    string data="data:image/png;base64,"+Convert.ToBase64String(stream.ToArray());
    JsonObject Legacy(){var s=JsonNode.Parse("""{"project":"架空","nextScenario":1,"scenarios":[{"id":"s1","no":1,"name":"scenario","actors":[{"id":"a1","n":1,"name":"actor","children":[{"id":"b1","n":1,"name":"screen","children":[{"id":"g1","n":1,"name":"operation","children":[{"id":"c1","n":1,"name":"case","expected":[],"serial":1,"shots":[{"id":"z1","n":1,"kind":"image","annotations":[]}],"history":[]}]}]}]}]}],"trash17":[],"assets31":{"nodes":[{"id":"n1","name":"画面A"}]}}""")!.AsObject();ProjectStore.AllShots(s).Single()["imageData"]=data;return s;}
    JsonObject Systems(){return JsonNode.Parse("""{"format":1,"active":{"system":"sy1","version":"v2"},"systems":[{"id":"sy1","name":"架空","versions":[{"id":"v1","label":"v1.0","state":"fixed","from":"","createdAt":"","fixedAt":"","links":[],"data":{"assets31":{"nodes":[{"id":"n1","name":"画面A"}]}}},{"id":"v2","label":"v2.0","state":"editing","from":"v1","createdAt":"","fixedAt":"","links":[{"id":"l1","node":"n1","toSystem":"sy2","toVersion":"w1","toNode":"m1","label":"連携"}],"data":null}]},{"id":"sy2","name":"相手","versions":[{"id":"w1","label":"v1.0","state":"editing","from":"","createdAt":"","fixedAt":"","links":[],"data":{}}]}]}""")!.AsObject();}
    JsonObject Migrated(){var s=Legacy();s["systems80"]=Systems();return s;}
    string folder=Path.Combine(root,"project"),backupPath=Path.Combine(folder,ProjectStore.Migration80Backup);
    string key=Convert.ToHexString(SHA256.HashData(stream.ToArray())).ToLowerInvariant();
    JsonObject Refs(){var s=Legacy();var shot=ProjectStore.AllShots(s).Single();shot.Remove("imageData");shot["imageKey"]=key;return s;}
    JsonObject ReadState(string path){using var zip=ZipFile.OpenRead(path);using var entry=zip.GetEntry("state.json")!.Open();return JsonNode.Parse(entry)!.AsObject();}
    void Archive(string path,params (string Name,byte[] Bytes)[] entries){using var zip=ZipFile.Open(path,ZipArchiveMode.Create);foreach(var e in entries){using var output=zip.CreateEntry(e.Name,CompressionLevel.NoCompression).Open();output.Write(e.Bytes);}}
    byte[] stateBytes=Encoding.UTF8.GetBytes(Refs().ToJsonString());byte[] png=stream.ToArray();string imageName="images/"+key+".png";
    using(var store=new ProjectStore(folder)){
        store.Save(Legacy());var old=Legacy();old["project"]="変更";store.Save(old);Check(!File.Exists(backupPath),"バージョンを持たない保存では控えを作らない");
        store.Save(Migrated());var kept=ReadState(backupPath);
        Check(kept["systems80"] is null&&kept["project"]!.GetValue<string>()=="変更","控えは移し替え前に保存した状態");
        var shot=ProjectStore.AllShots(kept).Single();Check(!shot.ContainsKey("imageData")&&shot["imageKey"]!.GetValue<string>()==key,"state.json は base64 を含まず画像IDを参照する");
        using(var zip=ZipFile.OpenRead(backupPath)){var image=zip.GetEntry(imageName)!;Check(zip.Entries.Count==2&&image.Length==image.CompressedLength,"PNG は無圧縮で1回だけ格納する");}
        var before=File.ReadAllBytes(backupPath);var m=Migrated();m["project"]="移行後";store.Save(m);Check(before.SequenceEqual(File.ReadAllBytes(backupPath)),"既にある控えは上書きしない");
    }
    using(var again=new ProjectStore(folder)){var before=File.ReadAllBytes(backupPath);var m=Migrated();m["project"]="開き直し";again.Save(m);Check(before.SequenceEqual(File.ReadAllBytes(backupPath)),"開き直しても控えを上書きしない");}
    string projects=Path.Combine(root,"restores");
    using(var restored=ProjectBackup.Restore(backupPath,projects)){
        var back=restored.Load(refs:true)!;Check(back["systems80"] is null&&back["project"]!.GetValue<string>()=="変更"&&ProjectStore.AllShots(back).Single()["imageData"]!.GetValue<string>()==ProjectStore.CaptureUrl(key),"新しいプロジェクトに復元し画像は URL 参照で読み込む");
        Check(File.ReadAllBytes(restored.CaptureFile(key)!).SequenceEqual(png),"画像のバイト列が往復で一致する");
    }
    var exact=new BackupLimits(stateBytes.Length,png.Length,1,stateBytes.Length+png.Length);
    string exactZip=Path.Combine(root,"exact.zip");ProjectBackup.Create(exactZip,folder,Refs(),exact);
    using(var restored=ProjectBackup.Restore(exactZip,projects,exact)){Check(true,"状態・画像1枚・件数・合計が上限と同じなら往復できる");}
    {
        var state=Refs();var c=state["scenarios"]![0]!["actors"]![0]!["children"]![0]!["children"]![0]!["children"]![0]!;
        var historical=ProjectStore.AllShots(state).Single().DeepClone();historical!["id"]="history-image";historical["n"]=2L;c["serial"]=2L;
        c["history"]!.AsArray().Add(new JsonObject{["shots"]=new JsonArray(historical)});
        var trash=ProjectStore.AllShots(state).First().DeepClone();trash!["id"]="trash-image";
        state["trash17"]!.AsArray().Add(new JsonObject{["id"]="trash-entry",["kind"]="evidence",["payload"]=trash});
        string path=Path.Combine(root,"history-trash.zip");ProjectBackup.Create(path,folder,state);
        using var restored=ProjectBackup.Restore(path,projects,out var refs);
        Check(ProjectStore.AllShots(refs).Count()==3&&ProjectStore.AllShots(refs).All(z=>z["imageData"]!.GetValue<string>()==ProjectStore.CaptureUrl(key))&&Directory.GetFiles(Path.Combine(restored.Folder,"captures")).Length==1,"履歴・ごみ箱の画像も往復し同じ画像を重複格納しない");
        byte[] before=File.ReadAllBytes(path);bool rejected=false;try{ProjectBackup.Create(path,folder,state);}catch(IOException){rejected=true;}
        Check(rejected&&before.SequenceEqual(File.ReadAllBytes(path))&&!Directory.GetFiles(root,"*.tmp").Any(),"既存の出力ファイルを変えず作成途中だけを片づける");
    }
    {
        var state=Refs();var c=state["scenarios"]![0]!["actors"]![0]!["children"]![0]!["children"]![0]!["children"]![0]!;
        c["shots"]!.AsArray().Add(JsonNode.Parse("""{"id":"t1","n":2,"kind":"table","headers":["col"],"rows":[["v"]],"annotations":[]}""")!);
        c["serial"]=2L;
        string path=Path.Combine(root,"with-table.zip");ProjectBackup.Create(path,folder,state);
        using var restored=ProjectBackup.Restore(path,projects,out var refs);
        Check(ProjectStore.AllShots(refs).Count()==2&&ProjectStore.AllShots(refs).Single(z=>z["id"]!.GetValue<string>()=="t1")["imageData"] is null,"表データ証跡を含むプロジェクトも往復できる");
    }
    foreach(var (limits,label) in new[]{(exact with {StateBytes=stateBytes.Length-1},"状態"),(exact with {ImageBytes=png.Length-1},"画像1枚"),(exact with {Images=0},"画像件数"),(exact with {TotalBytes=stateBytes.Length+png.Length-1},"合計")}){
        Reject(()=>ProjectBackup.Create(Path.Combine(root,"too-small.zip"),folder,Refs(),limits),label+"の上限超過は作成を拒否する");
        Reject(()=>ProjectBackup.Restore(exactZip,projects,limits),label+"の上限超過は復元を拒否する");
    }
    void BadArchive(string label,params (string,byte[])[] entries){
        var path=Path.Combine(root,Guid.NewGuid()+".zip");Archive(path,entries);var before=Directory.GetDirectories(projects).Order().ToArray();
        Reject(()=>ProjectBackup.Restore(path,projects),label);Check(before.SequenceEqual(Directory.GetDirectories(projects).Order()),label+"で復元途中のフォルダーを残さない");
    }
    BadArchive("余分な項目を拒否する",("state.json",stateBytes),(imageName,png),("extra.txt",[]));
    BadArchive("ディレクトリ項目を拒否する",("state.json",stateBytes),(imageName,png),("images/",[]));
    foreach(string name in new[]{"../escape.png","images/../escape.png","images\\"+key+".png","images//"+key+".png","/"+imageName,"images/"+key.ToUpperInvariant()+".png",imageName+"\n"})BadArchive("パスの細工を拒否: "+name,("state.json",stateBytes),(name,png));
    BadArchive("画像項目の重複を拒否する",("state.json",stateBytes),(imageName,png),(imageName,png));
    BadArchive("状態項目の重複を拒否する",("state.json",stateBytes),("state.json",stateBytes));
    BadArchive("壊れた JSON を拒否する",("state.json",Encoding.UTF8.GetBytes("{broken")),(imageName,png));
    BadArchive("配列の state.json を拒否する",("state.json",Encoding.UTF8.GetBytes("[]")),(imageName,png));
    {
        var badType=Refs();ProjectStore.AllShots(badType).Single()["imageKey"]=123;
        BadArchive("文字列でない画像IDを拒否する",("state.json",Encoding.UTF8.GetBytes(badType.ToJsonString())),(imageName,png));
    }
    {
        byte[] notPng=Encoding.UTF8.GetBytes("not-a-png-file-at-all");
        string fakeKey=Convert.ToHexString(SHA256.HashData(notPng)).ToLowerInvariant();
        var badPngState=Refs();ProjectStore.AllShots(badPngState).Single()["imageKey"]=fakeKey;
        BadArchive("ハッシュが一致しても PNG でなければ拒否する",("state.json",Encoding.UTF8.GetBytes(badPngState.ToJsonString())),("images/"+fakeKey+".png",notPng));
    }
    var corrupt=png.ToArray();corrupt[^1]^=1;
    BadArchive("ハッシュ不一致を拒否する",("state.json",stateBytes),(imageName,corrupt));
    BadArchive("欠けた画像を拒否する",("state.json",stateBytes));
    BadArchive("欠けた状態を拒否する",(imageName,png));
    BadArchive("未参照画像を拒否する",("state.json",stateBytes),(imageName,png),("images/"+new string('a',64)+".png",png));
    var inline=Encoding.UTF8.GetBytes(Legacy().ToJsonString());BadArchive("base64 を含む状態を拒否する",("state.json",inline),(imageName,png));
    var missingKey=Refs();ProjectStore.AllShots(missingKey).Single().Remove("imageKey");BadArchive("画像IDのない画像を拒否する",("state.json",Encoding.UTF8.GetBytes(missingKey.ToJsonString())));
    string truncated=Path.Combine(root,"truncated.zip");File.WriteAllBytes(truncated,File.ReadAllBytes(exactZip)[..20]);Reject(()=>ProjectBackup.Restore(truncated,projects),"途中で切れた ZIP を拒否する");
    void RejectClean(Action a,string label,string? contains=null){
        var before=Directory.GetDirectories(projects).Order().ToArray();
        Reject(a,label,contains);
        Check(before.SequenceEqual(Directory.GetDirectories(projects).Order()),label+"で復元途中のフォルダーを残さない");
    }
    void ForgeCdSize(byte[] zipBytes,uint size,params string[] targetNames){
        int patched=0;
        for(int i=0;i<=zipBytes.Length-46;i++){
            if(BitConverter.ToUInt32(zipBytes,i)!=0x02014b50)continue;
            int nameLen=BitConverter.ToUInt16(zipBytes,i+28);
            if(i+46+nameLen>zipBytes.Length)continue;
            if(!targetNames.Contains(Encoding.UTF8.GetString(zipBytes,i+46,nameLen),StringComparer.Ordinal))continue;
            BitConverter.GetBytes(size).CopyTo(zipBytes,i+24);
            patched++;
        }
        Check(patched==targetNames.Length,"中央ディレクトリのヘッダー改ざん件数が一致する");
    }
    // Central-directory sizes can understate the actual bytes returned by an entry stream.
    byte[] forged=File.ReadAllBytes(exactZip);
    ForgeCdSize(forged,1u,"state.json",imageName);
    string forgedZip=Path.Combine(root,"forged.zip");File.WriteAllBytes(forgedZip,forged);
    RejectClean(()=>ProjectBackup.Restore(forgedZip,projects,exact with {StateBytes=stateBytes.Length-1}),"状態ヘッダーが過少でも実際に読んだバイトで制限する","安全上限");
    RejectClean(()=>ProjectBackup.Restore(forgedZip,projects,exact with {ImageBytes=png.Length-1}),"画像ヘッダーが過少でも実際に読んだバイトで制限する","安全上限");
    RejectClean(()=>ProjectBackup.Restore(forgedZip,projects,exact with {TotalBytes=stateBytes.Length+png.Length-1}),"合計ヘッダーが過少でも実際に読んだバイトで制限する","安全上限");
    // Deflate entries on .NET 10 truncate at the declared uncompressed size; reject and clean up either way.
    string deflateZip=Path.Combine(root,"deflate.zip");
    using(var z=ZipFile.Open(deflateZip,ZipArchiveMode.Create)){foreach(var (nm,bs) in new[]{("state.json",stateBytes),(imageName,png)}){using var o=z.CreateEntry(nm,CompressionLevel.SmallestSize).Open();o.Write(bs);}}
    byte[] forgedDeflateState=File.ReadAllBytes(deflateZip);
    ForgeCdSize(forgedDeflateState,1u,"state.json",imageName);
    string forgedDeflateStateZip=Path.Combine(root,"forged-deflate-state.zip");File.WriteAllBytes(forgedDeflateStateZip,forgedDeflateState);
    RejectClean(()=>ProjectBackup.Restore(forgedDeflateStateZip,projects,exact with {StateBytes=stateBytes.Length-1}),"圧縮状態ヘッダーが過少なら拒否する");
    byte[] forgedDeflateImage=File.ReadAllBytes(deflateZip);
    ForgeCdSize(forgedDeflateImage,1u,imageName);
    string forgedDeflateImageZip=Path.Combine(root,"forged-deflate-image.zip");File.WriteAllBytes(forgedDeflateImageZip,forgedDeflateImage);
    RejectClean(()=>ProjectBackup.Restore(forgedDeflateImageZip,projects,exact with {ImageBytes=png.Length-1}),"圧縮画像ヘッダーが過少なら拒否する");
    RejectClean(()=>ProjectBackup.Restore(forgedDeflateImageZip,projects,exact with {TotalBytes=stateBytes.Length+png.Length-1}),"圧縮合計ヘッダーが過少なら拒否する");
    string fail=Path.Combine(root,"fail");using(var store=new ProjectStore(fail)){store.Save(Legacy());Directory.CreateDirectory(Path.Combine(fail,ProjectStore.Migration80Backup));string committed=store.CommittedSnapshot()!;bool threw=false;try{store.Save(Migrated());}catch(IOException){threw=true;}Check(threw&&store.CommittedSnapshot()==committed&&!committed.Contains("systems80")&&!Directory.GetFiles(fail,"*.tmp").Any(),"控えを配置できなければ保存せず一時ファイルも残さない");}
    string damaged=Path.Combine(root,"damaged");using(var store=new ProjectStore(damaged)){
        store.Save(Legacy());File.WriteAllBytes(store.CaptureFile(key)!,corrupt);string committed=store.CommittedSnapshot()!;
        var migratedRef=Refs();migratedRef["systems80"]=Systems();
        Reject(()=>store.Save(migratedRef),"控えの画像ハッシュ不一致なら移し替えの保存を拒否する","ハッシュ");Check(committed==store.CommittedSnapshot()&&!File.Exists(Path.Combine(damaged,ProjectStore.Migration80Backup))&&!Directory.GetFiles(damaged,"*.tmp").Any()&&File.ReadAllBytes(store.CaptureFile(key)!).SequenceEqual(corrupt),"控えの途中失敗でも元の保存と画像は残す");
    }
    using(var current=new ProjectStore(folder)){Check(current.Load(refs:true)!["project"]!.GetValue<string>()=="開き直し","復元失敗・成功で現在のプロジェクトを変えない");}
    using(var fresh=new ProjectStore(Path.Combine(root,"fresh"))){fresh.Save(Migrated(),true);Check(!File.Exists(Path.Combine(fresh.Folder,ProjectStore.Migration80Backup)),"移行済みデータの複製先では控えを作らない");}
    // opt-in: random PNG-equivalent bytes, streamed without allocating the image or a base64 string.
    if(Environment.GetEnvironmentVariable("FLOWTRACE_LARGE_BACKUP_TEST")=="1"){
        var clock=Stopwatch.StartNew();string big=Path.Combine(root,"large");Directory.CreateDirectory(Path.Combine(big,"captures"));var state=Refs();var shots=ProjectStore.AllShots(state).Single().Parent!.AsArray();shots.Clear();
        for(int i=0;i<6;i++){
            string tmp=Path.Combine(big,"image.tmp");using var hash=IncrementalHash.CreateHash(HashAlgorithmName.SHA256);byte[] buffer=new byte[128*1024];long left=90L*1024*1024;
            using(var output=File.Create(tmp)){while(left>0){RandomNumberGenerator.Fill(buffer);if(left==90L*1024*1024)new byte[]{137,80,78,71,13,10,26,10}.CopyTo(buffer,0);int n=(int)Math.Min(left,buffer.Length);hash.AppendData(buffer,0,n);output.Write(buffer,0,n);left-=n;}}
            string k=Convert.ToHexString(hash.GetHashAndReset()).ToLowerInvariant();File.Move(tmp,Path.Combine(big,"captures",k+".png"));shots.Add(JsonNode.Parse("{\"id\":\"big"+i+"\",\"n\":"+(i+1)+",\"kind\":\"image\",\"annotations\":[],\"imageKey\":\""+k+"\"}"));
        }
        state["scenarios"]![0]!["actors"]![0]!["children"]![0]!["children"]![0]!["children"]![0]!["serial"]=6L;
        using var bigStore=new ProjectStore(big);bigStore.Save(state);var migrated=JsonNode.Parse(bigStore.CommittedSnapshot()!)!.AsObject();migrated["systems80"]=Systems();bigStore.Save(migrated);
        string zipPath=Path.Combine(big,ProjectStore.Migration80Backup);long bytes=new FileInfo(zipPath).Length;Check(bytes>512L*1024*1024,"512MiB を超える ZIP を Backup80 で作成する");
        using(var restored=ProjectBackup.Restore(zipPath,projects,out var directRefs)){
            Check(ProjectStore.AllShots(directRefs).Count()==6&&ProjectStore.AllShots(directRefs).All(z=>z["imageData"]!.GetValue<string>().StartsWith(ProjectStore.CaptureUrlPrefix)),"512MiB 超の復元直後に URL 参照で状態を返す");
            var back=restored.Load(refs:true)!;Check(ProjectStore.AllShots(back).Count()==6&&ProjectStore.AllShots(back).All(z=>z["imageData"]!.GetValue<string>().StartsWith(ProjectStore.CaptureUrlPrefix)),"512MiB 超を復元し全画像をハッシュ検証して URL 参照で読み込む");
        }
        Console.WriteLine($"PASS large archive {bytes} bytes; elapsed {clock.Elapsed.TotalSeconds:F2}s; peak process {Process.GetCurrentProcess().PeakWorkingSet64} bytes");
    }
    ProjectStore.Validate(Legacy());Check(true,"systems80 の無いデータは今まで通り通す");
    ProjectStore.Validate(Migrated());Check(true,"正しい systems80 を通す");
    void Bad(Action<JsonObject> edit,string label){var s=Migrated();edit(s["systems80"]!.AsObject());Reject(()=>ProjectStore.Validate(s),label);}
    Bad(s=>s["format"]=2,"format が 1 でなければ断る");
    Bad(s=>s["systems"]![1]!["versions"]![0]!["id"]="v1","バージョンの ID の重複を断る");
    Bad(s=>s["systems"]![1]!["id"]="sy1","システムの ID の重複を断る");
    Bad(s=>s["systems"]![0]!["versions"]![1]!["links"]!.AsArray().Add(JsonNode.Parse("""{"id":"l1"}""")),"連携の ID の重複を断る");
    Bad(s=>s["active"]!["version"]="none","active が無いバージョンを指せば断る");
    Bad(s=>s["systems"]![0]!["versions"]![1]!["data"]=new JsonObject(),"開いているバージョンの data が null でなければ断る");
    Bad(s=>s["systems"]![0]!["versions"]![0]!["data"]=null,"ほかのバージョンの data が object でなければ断る");
    Bad(s=>s["systems"]![0]!["versions"]![0]!["state"]="done","バージョンの状態が不正なら断る");
    Bad(s=>s["systems"]=new JsonArray(),"システムが空なら断る");
    Bad(s=>s["systems"]![0]!["versions"]![1]!["links"]!.AsArray().Add(JsonNode.Parse("""{"id":"l2"}""")),"連携の項目が欠けていれば断る");
    Bad(s=>s["systems"]![0]!["versions"]![1]!["links"]![0]!["toNode"]=1,"連携の項目が文字列でなければ断る");
    Bad(s=>s["systems"]![0]!["versions"]![1]!["links"]![0]!["label"]=new string('x',201),"連携の項目が 200 字を超えれば断る");
    Bad(s=>s["systems"]![0]!["versions"]![1]!["links"]![0]!["id"]="l1\n","連携の ID の末尾の改行を断る");
    Bad(s=>s["systems"]![0]!["versions"]![0]!["lineage"]=null,"バージョンの由来が null なら断る");
    Bad(s=>s["systems"]![0]!["versions"]![0]!["lineage"]=new JsonArray(),"バージョンの由来が配列なら断る");
    Bad(s=>s["systems"]![0]!["versions"]![0]!["data"]!["systems80"]=new JsonObject(),"ほかのバージョンの data に決まり外の項目があれば断る");
    {var s=Migrated();var vs=s["systems80"]!["systems"]![0]!["versions"]!;vs[0]!["lineage"]=new JsonObject();vs[1]!["lineage"]=JsonNode.Parse("""{"n:n1":"v1"}""");vs[0]!["data"]=JsonNode.Parse("""{"assets31":{"nodes":[]},"diagramLayout33":{},"diagramLayout51":{},"screenNotes34":{},"basket42":[],"dbEr49":{}}""");s["systems80"]!["systems"]![0]!["versions"]![1]!["links"]![0]!["toNode"]="";
     ProjectStore.Validate(s);using var ok=new ProjectStore(Path.Combine(root,"lineage"));ok.Save(s);Check(ok.Load()!["systems80"]!["systems"]![0]!["versions"]![1]!["lineage"]!["n:n1"]!.GetValue<string>()=="v1","アプリが作る由来と全項目の data・空の連携先を通して保存できる");}
    foreach(var (bad,label) in new[]{("","空"),("  ","空白だけ"),("\u0085","U+0085 だけ"),("\uFEFF","U+FEFF だけ"),("\u3000\u00A0","全角空白と NBSP だけ"),(new string('x',101),"101 文字")}){
        Bad(s=>s["systems"]![0]!["name"]=bad,"システム名が"+label+"なら断る");
        Bad(s=>s["systems"]![0]!["versions"]![0]!["label"]=bad,"バージョン名が"+label+"なら断る");
    }
    Bad(s=>s["origin80"]=new JsonArray(),"元のバージョンの記録が配列なら断る");
    Bad(s=>s["origin80"]=JsonNode.Parse("""{"system":"sy1"}"""),"元のバージョンの記録にバージョンが無ければ断る");
    Bad(s=>s["origin80"]=JsonNode.Parse("""{"system":"sy1","version":"v 1"}"""),"元のバージョンの記録の ID が不正なら断る");
    {var s=Migrated();s["systems80"]!["origin80"]=JsonNode.Parse("""{"system":"sy1","version":"v1"}""");ProjectStore.Validate(s);s["systems80"]!["origin80"]=JsonNode.Parse("""{"system":"gone","version":"gone"}""");ProjectStore.Validate(s);Check(true,"元のバージョンの記録を通し、指すバージョンが消えていても通す");}
    {var s=Migrated();s["systems80"]!["systems"]![0]!["name"]="A\u0085B";s["systems80"]!["systems"]![1]!["name"]=new string('y',100);s["systems80"]!["systems"]![0]!["versions"]![0]!["label"]="\uFEFFv";ProjectStore.Validate(s);Check(true,"空白以外を含む 100 文字までの名前を通す");}
    using(var reopen=new ProjectStore(folder)){var p=CaptureCleanup.Plan(Path.Combine(folder,"captures"),new[]{reopen.CommittedSnapshot(),reopen.PreviousSnapshot()},DateTime.UtcNow.AddDays(30));Check(p.Unused.Count==0&&p.Kept==1,"移行後も画像の片付けで画像を消さない");}
    Console.WriteLine("ALL PASS");
}catch(Exception ex){Console.Error.WriteLine(ex);Environment.ExitCode=1;}finally{try{Microsoft.Data.Sqlite.SqliteConnection.ClearAllPools();Directory.Delete(root,true);Console.WriteLine("PASS temporary files removed");}catch(Exception ex){Console.Error.WriteLine(ex);Environment.ExitCode=1;}}
