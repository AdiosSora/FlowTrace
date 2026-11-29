from pathlib import Path,PurePosixPath
import zipfile,json,hashlib,re,stat,sys
r=Path(__file__).resolve().parents[1]; archive=Path(sys.argv[1]);ui=r/'src/TestEvidenceStudio/ui';v=ui/'vendor';z=zipfile.ZipFile(archive);ns={}
for i in z.infolist():
 n=i.filename.replace('\\','/');p=PurePosixPath(n)
 assert not p.is_absolute() and '..' not in p.parts and ':' not in n and not stat.S_ISLNK(i.external_attr>>16),n
 assert n not in ns,n;ns[n]=i
assert z.testzip() is None
read=lambda n:z.read(ns[n]);lock=json.loads(read('package-lock.json'));pkg=json.loads(read('package.json'));inventory=[]
for p,m in lock['packages'].items():
 if not p:continue
 a=json.loads(read(p+'/package.json'));assert a['version']==m['version'];l=[n for n in ns if n.startswith(p+'/') and re.match(r'^(license|licence|copying|notice)',n[len(p)+1:],re.I) and '/' not in n[len(p)+1:]];inventory.append({'name':a['name'],'version':a['version'],'license':a.get('license'),'licenseFiles':l,'registryIntegrity':m.get('integrity'),'resolved':m.get('resolved')})
manifest=[]
def copy(p,rel,out=None):
 n='node_modules/'+p+'/'+rel;b=read(n);dest=v/(out or (p.replace('@','').replace('/','-')+'-'+Path(rel).name));dest.write_bytes(b);manifest.append({'package':p,'source':n,'file':dest.name,'sha256':hashlib.sha256(b).hexdigest()});return b
for p,rel,out in [('animejs','dist/bundles/anime.umd.min.js','anime-4.5.0.local.js'),('sortablejs','Sortable.min.js','sortable-1.15.7.local.js'),('@floating-ui/core','dist/floating-ui.core.umd.min.js','floating-core-1.8.0.local.js'),('@floating-ui/dom','dist/floating-ui.dom.umd.min.js','floating-dom-1.8.0.local.js'),('fuse.js','dist/fuse.min.cjs','fuse-7.5.0.cjs'),('driver.js','dist/driver.js.iife.js','driver-1.14.0.local.js'),('driver.js','dist/driver.css','driver-1.14.0.local.css')]:copy(p,rel,out)
# Preserve exact Fuse bytes in a local script with only explicit CommonJS wrapper. No module fetching.
b=(v/'fuse-7.5.0.cjs').read_bytes();out=v/'fuse-7.5.0.local.js';out.write_bytes(b'(()=>{const module={exports:{}};\n'+b+b'\nwindow.Fuse=module.exports;})();\n');(v/'fuse-7.5.0.cjs').unlink();manifest[-3]['file']=out.name;manifest[-3]['transformation']='CommonJS wrapper';manifest[-3]['outputSha256']=hashlib.sha256(out.read_bytes()).hexdigest()
# Use actual SVG geometry for existing semantic icon keys. Keep provenance of each original.
mapkeys={'logo':'clipboard-list','design':'clipboard-check','run':'circle-play','summary':'chart-no-axes-column','io':'file-spreadsheet','settings':'settings','user':'user-round','screen':'monitor','folder':'folder','case':'file-check','plus':'plus','chev':'chevron-right','down':'chevron-down','up':'chevron-up','ok':'circle-check','ng':'circle-x','un':'circle-dashed','hold':'circle-pause','na':'circle-minus','missing':'circle-alert','undef':'circle-help','camera':'camera','arrow':'arrow-right','back':'arrow-left','info':'info','edit':'pencil','download':'download','close':'x','check':'check','home':'house','flow':'workflow','image':'image'}
icons={}
for k,n in mapkeys.items():
 src='node_modules/lucide-static/icons/'+n+'.svg'
 if src not in ns:continue
 b=read(src);s=b.decode();inner=re.search(r'<svg\b[^>]*>(.*?)</svg>',s,re.S).group(1).strip();assert not re.search(r'<(?:script|foreignObject)|\bon\w+=|href=',inner,re.I);icons[k]=inner;manifest.append({'package':'lucide-static','source':src,'file':'lucide-icons-1.81.0.local.js','sha256':hashlib.sha256(b).hexdigest()})
(v/'lucide-icons-1.81.0.local.js').write_text('/* lucide-static 1.81.0 ISC; geometry extracted from received SVG files */\nwindow.lucide60='+json.dumps(icons,ensure_ascii=False)+';\n')
used={'animejs','sortablejs','@floating-ui/core','@floating-ui/dom','fuse.js','lucide-static','driver.js'}
for item in inventory:
 if item['name'] not in used:continue
 assert item['licenseFiles'],item
 for n in item['licenseFiles']:
  copy(item['name'],n.split('/'+item['name']+'/',1)[1], 'LICENSE-'+item['name'].replace('@','').replace('/','-')+'.txt')
(v/'received-manifest-v0.60.json').write_text(json.dumps({'archiveSha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'packageJson':pkg,'inventory':inventory,'included':manifest,'note':'Received node_modules snapshot; lockfile metadata checked, original tarball SRI cannot be revalidated from extracted files.'},ensure_ascii=False,indent=2))
(v/'received-package-lock.json').write_bytes(read('package-lock.json'))
print('verified package versions',len(inventory),'direct',len(pkg['dependencies']),'lucide',len(icons))
