using Microsoft.Data.Sqlite;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using System.Security.Cryptography;

namespace TestEvidenceStudio;
internal sealed class ProjectStore : IDisposable
{
    public string Folder { get; }
    private readonly SqliteConnection db;
    private readonly FileStream projectLock;
    private string? committedJson; private bool committedLoaded; private bool backup80Done;
    // v0.75 段階6: 保存は画面の処理とは別の糸（スレッド）で行う。データベースと保存済みの内容は、この鍵で1つずつ使う
    private readonly object sync=new();
    private readonly object imageSync=new();
    public string? CommittedSnapshot(){lock(sync){if(!committedLoaded){committedJson=Read("state");committedLoaded=true;}return committedJson;}}
    // 前回の保存の内容（使っていない撮影画像を調べるときに使う）
    public string? PreviousSnapshot(){lock(sync)return Read("previous");}
    private static readonly Regex SafeId = new("^[a-zA-Z0-9_-]{1,128}$", RegexOptions.CultureInvariant);
    private static readonly Regex SafeKey = new("^[a-f0-9]{64}$", RegexOptions.CultureInvariant);
    private static readonly byte[] PngSignature = [137, 80, 78, 71, 13, 10, 26, 10];
    public ProjectStore(string folder,bool pooling=true)
    {
        Folder=Path.GetFullPath(folder); Directory.CreateDirectory(Folder); Directory.CreateDirectory(Path.Combine(Folder,"captures"));
        projectLock=new FileStream(Path.Combine(Folder,".lock"),FileMode.OpenOrCreate,FileAccess.ReadWrite,FileShare.None);
        db=new SqliteConnection(new SqliteConnectionStringBuilder{DataSource=Path.Combine(Folder,"project.db"),Mode=SqliteOpenMode.ReadWriteCreate,Pooling=pooling}.ToString());
        try{db.Open();using var cmd=db.CreateCommand();cmd.CommandText="PRAGMA journal_mode=WAL; PRAGMA synchronous=FULL; CREATE TABLE IF NOT EXISTS state(id INTEGER PRIMARY KEY CHECK(id=1),json TEXT NOT NULL,updated TEXT NOT NULL); CREATE TABLE IF NOT EXISTS previous(id INTEGER PRIMARY KEY CHECK(id=1),json TEXT NOT NULL,updated TEXT NOT NULL);";cmd.ExecuteNonQuery();}catch{db.Dispose();projectLock.Dispose();throw;}
    }
    // v0.75 段階2: 画面へは画像を base64 で送らず、専用のホスト名の URL で渡す（MainForm が captures フォルダーから返す）
    public const string CaptureUrlPrefix="https://captures75.tes.local/";
    public static string CaptureUrl(string key)=>CaptureUrlPrefix+key+".png";
    public string? CaptureFile(string key){if(!SafeKey.IsMatch(key))return null;var path=ImagePath(key);return File.Exists(path)?path:null;}
    public JsonObject? ToRefs(JsonObject? state){if(state is null)return null;foreach(var z in AllShots(state)){if(z["imageKey"] is JsonValue v&&v.GetValue<string>() is string key&&CaptureFile(key) is not null)z["imageData"]=CaptureUrl(key);}return state;}
    private string ImagePath(string key){if(!SafeKey.IsMatch(key))throw new InvalidDataException("画像IDが不正です。");return Path.Combine(Folder,"captures",key+".png");}
    public string AddImage(byte[] png){lock(imageSync)return AddImageCore(png);}
    private string AddImageCore(byte[] png){
        if(png.Length<8||png.Length>100*1024*1024||!png.AsSpan(0,8).SequenceEqual(new byte[]{137,80,78,71,13,10,26,10}))throw new InvalidDataException("PNG画像が不正または大きすぎます。");
        string key=Convert.ToHexString(SHA256.HashData(png)).ToLowerInvariant(),path=ImagePath(key);if(File.Exists(path)){string hash;using(var existing=File.OpenRead(path))hash=Convert.ToHexString(SHA256.HashData(existing)).ToLowerInvariant();if(hash!=key)throw new InvalidDataException("保存済み画像のハッシュ不一致: "+key);Touch(path);return key;}
        using(var ms=new MemoryStream(png))using(var im=Image.FromStream(ms,true,true)){if(im.Width<1||im.Height<1||(long)im.Width*im.Height>100_000_000)throw new InvalidDataException("画像サイズが上限を超えています。");}
        string temp=path+"."+Guid.NewGuid().ToString("N")+".tmp";try{using(var fs=new FileStream(temp,FileMode.CreateNew,FileAccess.Write,FileShare.None)){fs.Write(png);fs.Flush(true);}File.Move(temp,path);}finally{if(File.Exists(temp))File.Delete(temp);}return key;
    }
    // v0.75 段階6: 同じ画像をもう一度撮ったときは、ファイルの日時を今にする（使っていない古い画像の片付け CaptureCleanup で消されないように）
    private static void Touch(string path){try{File.SetLastWriteTimeUtc(path,DateTime.UtcNow);}catch(Exception ex) when (ex is IOException or UnauthorizedAccessException){Serilog.Log.Warning("画像の日時を更新できません: {Message}",ex.Message);}}
    private static JsonArray Arr(JsonNode? n,string label)=>n as JsonArray??throw new InvalidDataException(label+" が不正です。");
    private static string Str(JsonNode? n)=>n?.GetValue<string>()??"";
    private static long Num(JsonNode? n)=>n?.GetValue<long>()??0;
    private static IEnumerable<JsonObject> Cases(JsonObject state){foreach(var s in Arr(state["scenarios"],"シナリオ"))foreach(var a in Arr(s?["actors"],"利用者"))foreach(var b in Arr(a?["children"],"画面"))foreach(var g in Arr(b?["children"],"操作"))foreach(var c in Arr(g?["children"],"試験"))yield return c!.AsObject();}
    private static IEnumerable<JsonObject> Shots(JsonObject c){foreach(var z in Arr(c["shots"],"画像"))yield return z!.AsObject();foreach(var h in Arr(c["history"],"履歴"))foreach(var z in Arr(h?["shots"],"履歴画像"))yield return z!.AsObject();}
    // Trash entries are kept with the project, and image bytes use the same content-addressed store.
    private static IEnumerable<JsonObject> TrashShots(JsonObject state){
        if(state["trash17"] is not JsonArray trash)yield break;
        foreach(var entry in trash){
            var payload=entry?["payload"] as JsonObject??throw new InvalidDataException("ごみ箱のデータが不正です。");
            var kind=Str(entry?["kind"]);
            if(kind=="evidence")yield return payload;
            else if(kind=="scenario"||kind=="node")foreach(var z in WalkTrash(payload))yield return z;
            else throw new InvalidDataException("ごみ箱の種別が不正です。");
        }
    }
    private static IEnumerable<JsonObject> WalkTrash(JsonObject n){
        if(n["shots"] is JsonArray){foreach(var z in Shots(n))yield return z;yield break;}
        foreach(var child in Arr(n["actors"]??n["children"],"ごみ箱の階層"))foreach(var z in WalkTrash(child!.AsObject()))yield return z;
    }
    internal static IEnumerable<JsonObject> AllShots(JsonObject state)=>Cases(state).SelectMany(Shots).Concat(TrashShots(state));
    public static void Validate(JsonObject state){
        var ss=Arr(state["scenarios"],"シナリオ");if(ss.Count<1||ss.Count>2000)throw new InvalidDataException("シナリオ件数が不正です。");var ids=new HashSet<string>();var sn=new HashSet<long>();int cases=0,shots=0;
        void ID(JsonNode? n){var v=Str(n);if(!SafeId.IsMatch(v)||!ids.Add(v))throw new InvalidDataException("IDが不正または重複しています。");}
        void Walk(JsonArray aa,int level){var numbers=new HashSet<long>();foreach(var n in aa){ID(n?["id"]);long k=Num(n?["n"]);if(k<1||!numbers.Add(k)||string.IsNullOrWhiteSpace(Str(n?["name"])))throw new InvalidDataException("階層番号または名称が不正です。");if(level<3){Walk(Arr(n?["children"],"階層"),level+1);continue;}if(++cases>20000)throw new InvalidDataException("試験件数上限です。");var c=n!.AsObject();Arr(c["expected"],"期待結果");var serial=Num(c["serial"]);var ns=new HashSet<long>();var zs=new HashSet<string>();foreach(var z in Shots(c)){if(++shots>20000)throw new InvalidDataException("画像件数上限です。");string zid=Str(z["id"]);long zn=Num(z["n"]);if(!SafeId.IsMatch(zid)||!zs.Add(zid)||zn<1||zn>serial||!ns.Add(zn))throw new InvalidDataException("エビデンス番号またはIDが不正です。");Arr(z["annotations"],"注釈");}}}
        foreach(var s in ss){ID(s?["id"]);long no=Num(s?["no"]);if(no<1||!sn.Add(no))throw new InvalidDataException("シナリオ番号が不正です。");Walk(Arr(s?["actors"],"利用者"),0);}
        if(state["trash17"] is not null){
            var trash=Arr(state["trash17"],"ごみ箱");if(trash.Count>20000)throw new InvalidDataException("ごみ箱の件数上限です。");
            foreach(var e in trash){ID(e?["id"]);var z=e?["payload"] as JsonObject??throw new InvalidDataException("ごみ箱の内容が不正です。");var kind=Str(e?["kind"]);
                if(kind=="scenario"){ID(z["id"]);long no=Num(z["no"]);if(no<1||!sn.Add(no))throw new InvalidDataException("削除済みシナリオ番号が不正です。");Walk(Arr(z["actors"],"削除済み利用者"),0);}
                else if(kind=="node"){long level=Num(e?["level"]);if(level<0||level>3)throw new InvalidDataException("削除済み階層が不正です。");Walk(new JsonArray(z.DeepClone()),(int)level);}
                else if(kind=="evidence"){if(++shots>20000||!SafeId.IsMatch(Str(z["id"]))||Num(z["n"])<1)throw new InvalidDataException("ごみ箱のエビデンスが不正または件数上限です。");Arr(z["annotations"],"ごみ箱の注釈");}
                else throw new InvalidDataException("ごみ箱の種別が不正です。");
            }
        }
        if(state["systems80"] is not null)Systems80(state["systems80"]);
    }
    public const string Migration80Backup="migration80-backup.zip";
    private static string? Text(JsonNode? n)=>n is JsonValue v&&v.TryGetValue<string>(out var t)?t:null;
    private static readonly string[] Bundle80=["assets31","diagramLayout33","diagramLayout51","screenNotes34","basket42","dbEr49"];
    private static readonly string[] LinkFields=["node","toSystem","toVersion","toNode","label"];
    private static bool Id80(string id)=>SafeId.IsMatch(id)&&!id.EndsWith('\n');
    private static readonly System.Buffers.SearchValues<char> Blank80=System.Buffers.SearchValues.Create("\t\n\v\f\r \u0085\u00A0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200A\u2028\u2029\u202F\u205F\u3000\uFEFF");
    private static void Systems80(JsonNode? node){
        static void Bad(string m)=>throw new InvalidDataException(m);
        static bool Name(JsonNode? n)=>Text(n) is string t&&t.Length is >=1 and <=100&&t.AsSpan().IndexOfAnyExcept(Blank80)>=0;
        var s=node as JsonObject;if(s is null||!(s["format"] is JsonValue f&&f.TryGetValue<long>(out long fv)&&fv==1))Bad("システム・バージョンの形式が不正です。");
        var active=s!["active"] as JsonObject;string? activeSystem=Text(active?["system"]),activeVersion=Text(active?["version"]);if(activeSystem is null||activeVersion is null)Bad("開いているバージョンの指定が不正です。");
        if(s.TryGetPropertyValue("origin80",out var origin)&&!(origin is JsonObject o&&Text(o["system"]) is string os&&Id80(os)&&Text(o["version"]) is string ov&&Id80(ov)))Bad("元のバージョンの記録の形式が不正です。");
        var systems=s["systems"] as JsonArray;if(systems is null||systems.Count<1||systems.Count>100)Bad("システムの件数が不正です。");
        var systemIds=new HashSet<string>(StringComparer.Ordinal);var versionIds=new HashSet<string>(StringComparer.Ordinal);bool hit=false;
        foreach(var x in systems!){
            var sys=x as JsonObject;string id=Text(sys?["id"])??"";if(sys is null||!Id80(id)||!systemIds.Add(id)||!Name(sys["name"]))Bad("システムのIDまたは名前が不正か重複しています。");
            var versions=sys!["versions"] as JsonArray;if(versions is null||versions.Count<1||versions.Count>100)Bad("バージョンの件数が不正です。");
            foreach(var y in versions!){
                var v=y as JsonObject;string vid=Text(v?["id"])??"";if(v is null||!Id80(vid)||!versionIds.Add(vid)||!Name(v["label"]))Bad("バージョンのIDまたは名前が不正か重複しています。");
                string st=Text(v!["state"])??"";if(st!="editing"&&st!="fixed")Bad("バージョンの状態が不正です。");
                var links=v["links"] as JsonArray;if(links is null||links.Count>500)Bad("連携が不正です。");var linkIds=new HashSet<string>(StringComparer.Ordinal);
                if(v.ContainsKey("lineage")&&v["lineage"] is not JsonObject)Bad("バージョンの由来の形式が不正です。");
                foreach(var l in links!){string lid=Text(l?["id"])??"";if(!Id80(lid)||!linkIds.Add(lid))Bad("連携のIDが不正か重複しています。");if(!LinkFields.All(k=>Text(l![k]) is string t&&t.Length<=200))Bad("連携の形式が不正です。");}
                if(id==activeSystem&&vid==activeVersion){hit=true;if(v["data"] is not null)Bad("開いているバージョンの退避データが残っています。");}
                else if(v["data"] is not JsonObject data||data.Any(p=>!Bundle80.Contains(p.Key)))Bad("バージョンのデータの形式が不正です。");
            }
        }
        if(!hit)Bad("開いているバージョンが見つかりません。");
    }
    private void Backup80(){
        if(backup80Done)return;var path=Path.Combine(Folder,Migration80Backup);
        if(!File.Exists(path)){var raw=CommittedSnapshot();if(raw is not null){var old=JsonNode.Parse(raw)!.AsObject();if(old["systems80"] is null)ProjectBackup.Create(path,Folder,old);}}
        backup80Done=true;
    }
    private string? Read(string table){using var c=db.CreateCommand();c.CommandText=$"SELECT json FROM {table} WHERE id=1";return c.ExecuteScalar() as string;}
    private static void CopyVerifiedImage(string sourcePath,string targetPath,string key){
        const int bufferSize=128*1024;
        byte[] buffer=new byte[bufferSize];long count=0;
        using var hash=IncrementalHash.CreateHash(HashAlgorithmName.SHA256);
        using var source=new FileStream(sourcePath,FileMode.Open,FileAccess.Read,FileShare.Read,bufferSize);
        using var target=new FileStream(targetPath,FileMode.CreateNew,FileAccess.Write,FileShare.None,bufferSize);
        int n;
        while((n=source.Read(buffer,0,buffer.Length))>0){
            if(n>100L*1024*1024-count)throw new InvalidDataException("PNG画像が不正または大きすぎます。");
            if(count<8){int prefix=(int)Math.Min(n,8-count);if(!buffer.AsSpan(0,prefix).SequenceEqual(PngSignature.AsSpan((int)count,prefix)))throw new InvalidDataException("PNG画像が不正です。");}
            count+=n;hash.AppendData(buffer,0,n);target.Write(buffer,0,n);
        }
        if(count<8||Convert.ToHexString(hash.GetHashAndReset()).ToLowerInvariant()!=key)throw new InvalidDataException("元画像のハッシュ不一致: "+Path.GetFileName(sourcePath));
        target.Flush(true);
    }
    // raw を渡すと、その内容を複写する（前回保存の復元）。省くと今の保存内容
    public (ProjectStore Store,JsonObject State) CopyTo(string targetFolder,bool pooling=true,string? raw=null){
        raw??=CommittedSnapshot()??throw new InvalidOperationException("保存済みデータがありません。");
        var state=JsonNode.Parse(raw)!.AsObject();Validate(state);
        var keys=new HashSet<string>(StringComparer.Ordinal);
        foreach(var z in AllShots(state)){
            if(z["imageData"] is not null)throw new InvalidDataException("保存データに画像本体が残っています。");
            if(z["imageKey"] is JsonValue v){string key=v.GetValue<string>();if(!SafeKey.IsMatch(key))throw new InvalidDataException("画像IDが不正です。");keys.Add(key);}
        }
        long required=Math.Max(64L*1024,checked((long)System.Text.Encoding.UTF8.GetByteCount(raw)*4));
        foreach(var key in keys){
            string src=ImagePath(key);
            if(!File.Exists(src))throw new InvalidDataException("元画像がありません: "+Path.GetFileName(src));
            required=checked(required+new FileInfo(src).Length);
        }
        Directory.CreateDirectory(targetFolder);
        if(ProjectBackup.AvailableFreeSpace(targetFolder)<required)throw new IOException("複製・復元の作成に必要な空き容量がありません。");
        var next=new ProjectStore(targetFolder,pooling:pooling);
        try{
            foreach(var key in keys)CopyVerifiedImage(ImagePath(key),Path.Combine(next.Folder,"captures",key+".png"),key);
            next.Save(state);
            var checkedState=next.Load(refs:true)??throw new InvalidDataException("保存済みデータを確認できません。");
            return (next,checkedState);
        }catch{next.Dispose();throw;}
    }
    public JsonObject? Load(bool previous=false,bool refs=false){var raw=previous?PreviousSnapshot():CommittedSnapshot();if(raw is null)return null;var state=JsonNode.Parse(raw)!.AsObject();Validate(state);var hydrated=new Dictionary<string,string>(StringComparer.Ordinal);foreach(var z in AllShots(state)){if(z["imageKey"] is JsonValue v){string key=v.GetValue<string>();if(!hydrated.TryGetValue(key,out var data)){var path=ImagePath(key);if(!File.Exists(path))throw new InvalidDataException("元画像がありません: "+Path.GetFileName(path));using var image=File.OpenRead(path);if(Convert.ToHexString(SHA256.HashData(image)).ToLowerInvariant()!=key)throw new InvalidDataException("元画像のハッシュ不一致: "+Path.GetFileName(path));if(refs)data=CaptureUrl(key);else{image.Position=0;using var bytes=new MemoryStream();image.CopyTo(bytes);data="data:image/png;base64,"+Convert.ToBase64String(bytes.ToArray());}hydrated.Add(key,data);}z["imageData"]=data;}}return state;}
    public Dictionary<string,string> Save(JsonObject state,bool importing=false){lock(sync)return SaveCore(state,importing);}
    private Dictionary<string,string> SaveCore(JsonObject state,bool importing){Validate(state);var keys=new Dictionary<string,string>();var encoded=new Dictionary<string,string>(StringComparer.Ordinal);const string prefix="data:image/png;base64,";foreach(var z in AllShots(state)){if(z["imageData"] is JsonValue v){string data=v.GetValue<string>();if(!data.StartsWith(prefix,StringComparison.Ordinal))throw new InvalidDataException("PNG以外の画像です。");if(!encoded.TryGetValue(data,out string? key)){key=AddImage(Convert.FromBase64String(data[prefix.Length..]));encoded.Add(data,key);}z["imageKey"]=key;}else if(z["imageKey"] is not null&&(importing||!File.Exists(ImagePath(Str(z["imageKey"])))))throw new InvalidDataException("元画像がありません。");if(z["imageKey"] is not null)keys[Str(z["id"])]=Str(z["imageKey"]);z.Remove("imageData");}
        string json=state.ToJsonString();if(CommittedSnapshot()==json)return keys;if(state["systems80"] is not null)Backup80();using var tx=db.BeginTransaction();using var cmd=db.CreateCommand();cmd.Transaction=tx;cmd.CommandText="INSERT OR REPLACE INTO previous SELECT * FROM state WHERE id=1; INSERT INTO state(id,json,updated) VALUES(1,$json,$updated) ON CONFLICT(id) DO UPDATE SET json=excluded.json,updated=excluded.updated;";cmd.Parameters.AddWithValue("$json",json);cmd.Parameters.AddWithValue("$updated",DateTimeOffset.UtcNow.ToString("O"));cmd.ExecuteNonQuery();tx.Commit();committedJson=json;committedLoaded=true;return keys;}
    public void Dispose(){lock(sync){db.Dispose();projectLock.Dispose();}}
}
