using System.ComponentModel;
using System.IO.Compression;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text.Json;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;

namespace TestEvidenceStudio;
internal sealed record BackupLimits(long StateBytes=64L*1024*1024,long ImageBytes=100L*1024*1024,int Images=20000,long TotalBytes=64L*1024*1024*1024);
internal static class ProjectBackup
{
    private const int BufferSize=128*1024;
    private const long FreeCheckInterval=4L*1024*1024;
    private static readonly Regex ImageName=new("\\Aimages/([a-f0-9]{64})\\.png\\z",RegexOptions.CultureInvariant);
    private static readonly Regex ImageKey=new("\\A[a-f0-9]{64}\\z",RegexOptions.CultureInvariant);
    private static readonly byte[] PngSignature=[137,80,78,71,13,10,26,10];
    private static void CheckLimits(BackupLimits limits){
        if(limits.StateBytes<0||limits.ImageBytes<0||limits.Images<0||limits.TotalBytes<0)throw new ArgumentOutOfRangeException(nameof(limits));
    }
    private static HashSet<string> Keys(JsonObject state){
        ProjectStore.Validate(state);var keys=new HashSet<string>(StringComparer.Ordinal);
        foreach(var shot in ProjectStore.AllShots(state)){
            if(shot.ContainsKey("imageData"))throw new InvalidDataException("控えには画像の参照だけを保存してください。");
            if(shot.TryGetPropertyValue("imageKey",out var keyNode)&&keyNode is not null){
                if(keyNode is not JsonValue kv||!kv.TryGetValue<string>(out var key)||!ImageKey.IsMatch(key))throw new InvalidDataException("画像IDが不正です。");
                keys.Add(key);
            }else if(shot.TryGetPropertyValue("kind",out var kindNode)&&kindNode is not null){
                if(kindNode is not JsonValue kindVal||!kindVal.TryGetValue<string>(out var kind))throw new InvalidDataException("証跡の種別が不正です。");
                if(kind=="image")throw new InvalidDataException("画像の参照がありません。");
            }
        }
        return keys;
    }
    [DllImport("kernel32.dll",EntryPoint="GetDiskFreeSpaceExW",CharSet=CharSet.Unicode,SetLastError=true)]
    private static extern bool GetDiskFreeSpaceExW(string lpDirectoryName,out ulong lpFreeBytesAvailableToCaller,out ulong lpTotalNumberOfBytes,out ulong lpTotalNumberOfFreeBytes);
    internal static long AvailableFreeSpace(string folder){
        string full=Path.GetFullPath(folder);
        if(!Path.EndsInDirectorySeparator(full))full+=Path.DirectorySeparatorChar;
        if(!GetDiskFreeSpaceExW(full,out ulong available,out _,out _))throw new IOException("保存先の空き容量を確認できません。",new Win32Exception(Marshal.GetLastWin32Error()));
        return available>long.MaxValue?long.MaxValue:(long)available;
    }
    private static void Space(string folder,long bytes){
        if(AvailableFreeSpace(folder)<bytes)throw new IOException("復元・控えの作成に必要な空き容量がありません。");
    }
    private static long Copy(Stream source,Stream target,long limit,ref long total,long totalLimit,string? key,string? folder){
        byte[] buffer=new byte[BufferSize];long count=0;using var hash=IncrementalHash.CreateHash(HashAlgorithmName.SHA256);
        string? checkFolder=folder is null?null:Path.GetFullPath(folder);long freeBudget=0;
        int n;while((n=source.Read(buffer,0,buffer.Length))>0){
            if(n>limit-count||n>totalLimit-total)throw new InvalidDataException("控えの容量が安全上限を超えています。");
            if(key is not null&&count<8){int prefix=(int)Math.Min(n,8-count);if(!buffer.AsSpan(0,prefix).SequenceEqual(PngSignature.AsSpan((int)count,prefix)))throw new InvalidDataException("PNG画像が不正です。");}
            if(checkFolder is not null){
                if(freeBudget<n){long available=AvailableFreeSpace(checkFolder);if(available<n)throw new IOException("復元・控えの作成に必要な空き容量がありません。");freeBudget=Math.Min(available,FreeCheckInterval);}
                freeBudget-=n;
            }
            count+=n;total+=n;hash.AppendData(buffer,0,n);target.Write(buffer,0,n);
        }
        if(key is not null&&(count<8||Convert.ToHexString(hash.GetHashAndReset()).ToLowerInvariant()!=key))throw new InvalidDataException("画像のハッシュが一致しません。");
        return count;
    }
    public static void Create(string path,string folder,JsonObject state,BackupLimits? limits=null){
        limits??=new();CheckLimits(limits);
        string fullPath=Path.GetFullPath(path);
        if(File.Exists(fullPath)||Directory.Exists(fullPath))throw new IOException("出力先に同名のファイルまたはフォルダーがすでに存在します。");
        var keys=Keys(state);if(keys.Count>limits.Images)throw new InvalidDataException("画像件数が安全上限を超えています。");
        using var metadata=new MemoryStream();using(var writer=new Utf8JsonWriter(metadata)){state.WriteTo(writer);}
        if(metadata.Length>limits.StateBytes)throw new InvalidDataException("状態の容量が安全上限を超えています。");
        long required=metadata.Length;
        var orderedKeys=keys.Order(StringComparer.Ordinal).ToArray();
        foreach(var key in orderedKeys){
            string imagePath=Path.Combine(folder,"captures",key+".png");
            if(!File.Exists(imagePath))throw new InvalidDataException("元画像がありません: "+key+".png");
            long size=new FileInfo(imagePath).Length;
            if(size>limits.ImageBytes||size>limits.TotalBytes-required)throw new InvalidDataException("画像の容量が安全上限を超えています。");
            required+=size;
        }
        if(required>limits.TotalBytes)throw new InvalidDataException("控えの容量が安全上限を超えています。");
        Space(Path.GetDirectoryName(fullPath)!,checked(required+1024L*(orderedKeys.Length+1)));
        string temp=fullPath+"."+Guid.NewGuid().ToString("N")+".tmp";
        try{
            using(var file=new FileStream(temp,FileMode.CreateNew,FileAccess.Write,FileShare.None,BufferSize)){
                using(var zip=new ZipArchive(file,ZipArchiveMode.Create,true)){
                    long total=0;metadata.Position=0;using(var entry=zip.CreateEntry("state.json",CompressionLevel.NoCompression).Open())Copy(metadata,entry,limits.StateBytes,ref total,limits.TotalBytes,null,null);
                    foreach(var key in orderedKeys){using var source=File.OpenRead(Path.Combine(folder,"captures",key+".png"));using var entry=zip.CreateEntry("images/"+key+".png",CompressionLevel.NoCompression).Open();Copy(source,entry,limits.ImageBytes,ref total,limits.TotalBytes,key,null);}
                }
                file.Flush(true);
            }
            File.Move(temp,fullPath);
        }finally{if(File.Exists(temp))try{File.Delete(temp);}catch(Exception cleanup){Serilog.Log.Warning(cleanup,"控え作成の一時ファイルを片づけられません: {Temp}",temp);}}
    }
    public static ProjectStore Restore(string path,string projectsFolder,BackupLimits? limits=null)=>Restore(path,projectsFolder,out _,limits);
    public static ProjectStore Restore(string path,string projectsFolder,out JsonObject restoredState,BackupLimits? limits=null){
        limits??=new();CheckLimits(limits);Directory.CreateDirectory(projectsFolder);
        string folder=Path.Combine(projectsFolder,"restored-"+Guid.NewGuid().ToString("N"));ProjectStore? store=null;bool created=false;
        try{
            using var file=new FileStream(path,FileMode.Open,FileAccess.Read,FileShare.Read,BufferSize);using var zip=new ZipArchive(file,ZipArchiveMode.Read);
            var names=new HashSet<string>(StringComparer.Ordinal);ZipArchiveEntry? stateEntry=null;var images=new Dictionary<string,ZipArchiveEntry>(StringComparer.Ordinal);
            long declared=0;
            foreach(var entry in zip.Entries){
                if(!names.Add(entry.FullName))throw new InvalidDataException("控えの項目が重複しています。");
                if(entry.FullName=="state.json")stateEntry=entry;
                else {var match=ImageName.Match(entry.FullName);if(!match.Success)throw new InvalidDataException("控えに許可されない項目があります。");if(images.Count>=limits.Images)throw new InvalidDataException("画像件数が安全上限を超えています。");images.Add(match.Groups[1].Value,entry);}
                long max=entry.FullName=="state.json"?limits.StateBytes:limits.ImageBytes;
                if(entry.Length<0||entry.Length>max||entry.Length>limits.TotalBytes-declared)throw new InvalidDataException("控えの容量が安全上限を超えています。");declared+=entry.Length;
            }
            if(stateEntry is null)throw new InvalidDataException("state.json がありません。");
            Space(projectsFolder,declared);long total=0;using var metadata=new MemoryStream();
            using(var source=stateEntry.Open())Copy(source,metadata,limits.StateBytes,ref total,limits.TotalBytes,null,null);
            metadata.Position=0;
            JsonObject state;
            try{if(JsonNode.Parse(metadata) is not JsonObject parsed)throw new InvalidDataException("状態の形式が不正です。");state=parsed;}
            catch(JsonException ex){throw new InvalidDataException("state.json の形式が不正です。",ex);}
            var keys=Keys(state);
            if(!keys.SetEquals(images.Keys))throw new InvalidDataException("参照する画像と控えの画像が一致しません。");
            if(Directory.Exists(folder)||File.Exists(folder))throw new IOException("復元先がすでに存在します。");
            Directory.CreateDirectory(folder);created=true;Directory.CreateDirectory(Path.Combine(folder,"captures"));
            foreach(var (key,entry) in images){using var source=entry.Open();using var target=new FileStream(Path.Combine(folder,"captures",key+".png"),FileMode.CreateNew,FileAccess.Write,FileShare.None,BufferSize);Copy(source,target,limits.ImageBytes,ref total,limits.TotalBytes,key,folder);target.Flush(true);}
            Space(folder,Math.Max(64L*1024,checked(metadata.Length*4)));store=new ProjectStore(folder,pooling:false);store.Save(state);restoredState=store.ToRefs(state)!;return store;
        }catch{
            store?.Dispose();
            if(created)try{Directory.Delete(folder,true);}catch(Exception cleanup){Serilog.Log.Warning(cleanup,"復元途中のフォルダーを片づけられません: {Folder}",folder);}
            throw;
        }
    }
}
