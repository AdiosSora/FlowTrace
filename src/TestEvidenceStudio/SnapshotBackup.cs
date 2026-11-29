using System.Security.Cryptography;
using System.Text;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;

namespace TestEvidenceStudio;
// Uses only immutable committed metadata and immutable capture files. No live SQLite copy.
internal static class SnapshotBackup
{
    public const int Retention=7;
    private static readonly Regex Key=new("^[a-f0-9]{64}$",RegexOptions.CultureInvariant);
    private static string Hash(string value)=>Convert.ToHexString(SHA256.HashData(Encoding.UTF8.GetBytes(value))).ToLowerInvariant();
    public static string Location(string root,string project)=>Path.Combine(root,"backups",Hash(Path.GetFullPath(project).TrimEnd(Path.DirectorySeparatorChar).ToUpperInvariant()));
    private static string[] Keys(JsonObject state)=>ProjectStore.AllShots(state).Where(z=>z["imageKey"]!=null).Select(z=>z["imageKey"]!.GetValue<string>()).Distinct().Select(k=>Key.IsMatch(k)?k:throw new InvalidDataException("不正な画像参照")).ToArray();
    private static void AtomicWrite(string path,Action<FileStream> write){string temp=path+"."+Guid.NewGuid().ToString("N")+".tmp";try{using(var f=new FileStream(temp,FileMode.CreateNew,FileAccess.Write,FileShare.None)){write(f);f.Flush(true);}File.Move(temp,path);}finally{if(File.Exists(temp))File.Delete(temp);}}
    private static string FileHash(string path){using var f=File.OpenRead(path);return Convert.ToHexString(SHA256.HashData(f)).ToLowerInvariant();}
    private static void CopyImage(string source,string dest,string key){
        if(File.Exists(dest)){if(FileHash(dest)!=key)throw new InvalidDataException("バックアップ画像のハッシュ不一致: "+key);return;}
        AtomicWrite(dest,f=>{using var input=File.OpenRead(source);using var h=IncrementalHash.CreateHash(HashAlgorithmName.SHA256);byte[] buf=new byte[128*1024];int n;while((n=input.Read(buf,0,buf.Length))>0){h.AppendData(buf,0,n);f.Write(buf,0,n);}if(Convert.ToHexString(h.GetHashAndReset()).ToLowerInvariant()!=key)throw new InvalidDataException("元画像のハッシュ不一致: "+key);});
    }
    private static JsonObject ReadManifest(string path){var envelope=JsonNode.Parse(File.ReadAllText(path))!.AsObject();if(envelope["format"]?.GetValue<string>()!="KantanSnapshot1")throw new InvalidDataException("世代バックアップ形式が不正です。");var raw=envelope["state"]?.GetValue<string>()??throw new InvalidDataException("データなし");if(Hash(raw)!=envelope["sha256"]?.GetValue<string>())throw new InvalidDataException("バックアップのハッシュが一致しません。");var state=JsonNode.Parse(raw)!.AsObject();ProjectStore.Validate(state);return state;}
    public static (string Path,int Images,int NewImages,string Warning,bool Created) Create(string project,string destination,string raw){
        Directory.CreateDirectory(destination);string blobs=Path.Combine(destination,"images");Directory.CreateDirectory(blobs);
        using var gate=new FileStream(Path.Combine(destination,".lock"),FileMode.OpenOrCreate,FileAccess.ReadWrite,FileShare.None);
        var state=JsonNode.Parse(raw)!.AsObject();ProjectStore.Validate(state);var keys=Keys(state);int added=0;
        foreach(var key in keys){string dest=Path.Combine(blobs,key+".png");if(!File.Exists(dest))added++;CopyImage(Path.Combine(project,"captures",key+".png"),dest,key);}
        var prior=Directory.GetFiles(destination,"*.snapshot.json").OrderByDescending(x=>x,StringComparer.Ordinal).FirstOrDefault();
        if(prior!=null){try{var old=ReadManifest(prior);if(old.ToJsonString()==raw)return(prior,keys.Length,added,"",false);}catch(InvalidDataException){}catch(System.Text.Json.JsonException){}}
        string target=Path.Combine(destination,DateTime.UtcNow.ToString("yyyyMMdd-HHmmss-fffffff")+"-"+Guid.NewGuid().ToString("N")+".snapshot.json");
        var envelope=new JsonObject{["format"]="KantanSnapshot1",["createdUtc"]=DateTimeOffset.UtcNow.ToString("O"),["sha256"]=Hash(raw),["state"]=raw};
        AtomicWrite(target,f=>f.Write(Encoding.UTF8.GetBytes(envelope.ToJsonString())));
        string warning="";try{
            var manifests=Directory.GetFiles(destination,"*.snapshot.json").OrderByDescending(x=>x,StringComparer.Ordinal).ToArray();
            // Validate all retained manifests before pruning; on any error preserve all files.
            var retained=new HashSet<string>(manifests.Take(Retention).SelectMany(x=>Keys(ReadManifest(x))),StringComparer.Ordinal);
            foreach(string old in manifests.Skip(Retention))File.Delete(old);
            foreach(string file in Directory.GetFiles(blobs,"*.png")){string key=Path.GetFileNameWithoutExtension(file);if(Key.IsMatch(key)&&!retained.Contains(key))File.Delete(file);}
            foreach(string temp in Directory.GetFiles(destination,"*.tmp").Concat(Directory.GetFiles(blobs,"*.tmp")))File.Delete(temp);
        }catch(Exception ex){warning="世代整理を保留: "+ex.Message;}
        return(target,keys.Length,added,warning,true);
    }
    public static JsonObject Restore(string manifest,string project){
        string dir=Path.GetDirectoryName(Path.GetFullPath(manifest))!;
        // Same lock as writer prevents pruning during restoration.
        using var gate=new FileStream(Path.Combine(dir,".lock"),FileMode.OpenOrCreate,FileAccess.ReadWrite,FileShare.None);
        var state=ReadManifest(manifest);foreach(string key in Keys(state))CopyImage(Path.Combine(dir,"images",key+".png"),Path.Combine(project,"captures",key+".png"),key);return state;
    }
}
