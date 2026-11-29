using System.Drawing;
using System.Drawing.Imaging;
using System.Text.Json.Nodes;
using TestEvidenceStudio;

static void Check(bool pass,string label){if(!pass)throw new Exception("FAIL "+label);Console.WriteLine("PASS "+label);}
static void Reject(Action a,string label){try{a();}catch(InvalidDataException){Console.WriteLine("PASS "+label);return;}throw new Exception("FAIL "+label);}
string root=Path.Combine(Path.GetTempPath(),"kantan-native20-"+Guid.NewGuid().ToString("N"));Directory.CreateDirectory(root);
try{
    var folder=Path.Combine(root,"project");var backup=Path.Combine(root,"backups");
    using var store=new ProjectStore(folder);
    using var bitmap=new Bitmap(40,20);bitmap.SetPixel(2,2,Color.Green);using var stream=new MemoryStream();bitmap.Save(stream,ImageFormat.Png);
    string data="data:image/png;base64,"+Convert.ToBase64String(stream.ToArray());
    var state=JsonNode.Parse("""{"nextScenario":1,"scenarios":[{"id":"s1","no":1,"name":"scenario","actors":[{"id":"a1","n":1,"name":"actor","children":[{"id":"b1","n":1,"name":"screen","children":[{"id":"g1","n":1,"name":"operation","children":[{"id":"c1","n":1,"name":"case","expected":[],"serial":1,"shots":[{"id":"z1","n":1,"kind":"image","annotations":[]}],"history":[]}]}]}]}]}],"trash17":[]}""")!.AsObject();
    ProjectStore.AllShots(state).Single()["imageData"]=data;
    string key=store.Save(state)["z1"];Check(key.Length==64&&Directory.GetFiles(Path.Combine(folder,"captures"),"*.png").Length==1,"initial commit and content-addressed image");
    Check(ProjectStore.AllShots(store.Load()!).Single()["imageData"]!.GetValue<string>()==data,"reload exact image");
    state["project"]="modified";store.Save(state);Check(store.Load(true)!["project"] is null,"previous committed state preserved");
    var invalid=state.DeepClone().AsObject();ProjectStore.AllShots(invalid).Single()["imageKey"]=new string('0',64);
    Reject(()=>store.Save(invalid),"missing reference rejected");Check(store.Load()!["project"]!.GetValue<string>()=="modified","failed save preserves current commit");
    var first=SnapshotBackup.Create(folder,backup,store.CommittedSnapshot()!);Check(first.NewImages==1&&first.Images==1,"first generation copies PNG");
    Check(!SnapshotBackup.Create(folder,backup,store.CommittedSnapshot()!).Created,"identical state does not consume a generation");
    for(int i=0;i<8;i++){state["project"]="generation "+i;store.Save(state);var result=SnapshotBackup.Create(folder,backup,store.CommittedSnapshot()!);Check(result.NewImages==0&&result.Warning=="","existing image shared, generation "+i);}
    Check(Directory.GetFiles(backup,"*.snapshot.json").Length==7&&Directory.GetFiles(Path.Combine(backup,"images"),"*.png").Length==1,"7 generations and one deduplicated PNG");
    string manifest=Directory.GetFiles(backup,"*.snapshot.json").OrderByDescending(x=>x,StringComparer.Ordinal).First();
    using var restored=new ProjectStore(Path.Combine(root,"restored"));restored.Save(SnapshotBackup.Restore(manifest,restored.Folder));Check(ProjectStore.AllShots(restored.Load()!).Single()["imageData"]!.GetValue<string>()==data,"generation restores to separate SQLite store");
    string broken=Path.Combine(backup,"broken.snapshot.json");var env=JsonNode.Parse(File.ReadAllText(manifest))!.AsObject();env["sha256"]=new string('0',64);File.WriteAllText(broken,env.ToJsonString());
    Reject(()=>SnapshotBackup.Restore(broken,restored.Folder),"corrupt manifest rejected");File.Delete(broken);
    File.WriteAllBytes(Path.Combine(backup,"images",key+".png"),new byte[]{1,2,3});using var empty=new ProjectStore(Path.Combine(root,"badrestore"));Reject(()=>SnapshotBackup.Restore(manifest,empty.Folder),"corrupt image rejected");Check(empty.CommittedSnapshot()==null,"failed restore does not commit");
    // v0.75 段階6: 使っていない撮影画像の片付け（選ぶ処理）
    var cap=Path.Combine(root,"cleanup");Directory.CreateDirectory(cap);var now=DateTime.UtcNow;var oldTime=now.AddDays(-(CaptureCleanup.KeepDays+1));
    string Put(string name,DateTime at){var f=Path.Combine(cap,name);File.WriteAllBytes(f,new byte[]{1});File.SetLastWriteTimeUtc(f,at);return f;}
    string usedKey=new string('a',64),prevKey=new string('b',64),oldKey=new string('c',64),newKey=new string('d',64);
    Put(usedKey+".png",oldTime);Put(prevKey+".png",oldTime);var oldFile=Put(oldKey+".png",oldTime);Put(newKey+".png",now);var oldTmp=Put("x.tmp",oldTime);Put("y.tmp",now);Put("note.txt",oldTime);Put("short.png",oldTime);
    var plan=CaptureCleanup.Plan(cap,new string?[]{"{\"imageKey\":\""+usedKey+"\"}","{\"imageKey\":\""+prevKey+"\"}",null},now);
    Check(plan.Unused.Count==1&&plan.Unused[0]==oldFile,"cleanup picks only old PNG not named in current or previous save");
    Check(plan.Temps.Count==1&&plan.Temps[0]==oldTmp,"cleanup picks only old temp files");
    Check(plan.Kept==3,"cleanup keeps used, previous and recent images");
    Check(CaptureCleanup.Plan(Path.Combine(root,"none"),new string?[]{""},now).Unused.Count==0,"missing captures folder is not an error");
    var savedPlan=CaptureCleanup.Plan(Path.Combine(folder,"captures"),new[]{store.CommittedSnapshot(),store.PreviousSnapshot()},now.AddDays(30));
    Check(savedPlan.Unused.Count==0&&savedPlan.Kept==1,"image referenced by the real saved state is kept even when old");
}finally{Microsoft.Data.Sqlite.SqliteConnection.ClearAllPools();Directory.Delete(root,true);}
