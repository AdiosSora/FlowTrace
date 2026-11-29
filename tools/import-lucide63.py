"""Rebuild only the Lucide geometry asset from the approved user-provided ZIP; no network or npm execution."""
from pathlib import Path
import hashlib,json,re,stat,sys,zipfile
R=Path(__file__).resolve().parents[1]
V=R/'src/TestEvidenceStudio/ui/vendor'
MAPPING={
  "logo": "clipboard-list",
  "design": "clipboard-check",
  "run": "circle-play",
  "summary": "chart-no-axes-column",
  "io": "file-spreadsheet",
  "settings": "settings",
  "user": "user",
  "screen": "monitor",
  "folder": "folder",
  "case": "file-check",
  "plus": "plus",
  "chev": "chevron-right",
  "down": "arrow-down",
  "up": "arrow-up",
  "ok": "circle-check",
  "ng": "circle-x",
  "un": "circle-dashed",
  "hold": "circle-pause",
  "na": "circle-minus",
  "missing": "circle-alert",
  "undef": "circle-help",
  "camera": "camera",
  "arrow": "arrow-right",
  "back": "arrow-left",
  "info": "info",
  "edit": "pencil",
  "download": "download",
  "close": "x",
  "check": "check",
  "home": "house",
  "flow": "workflow",
  "image": "image",
  "bell": "bell",
  "align": "align-center-horizontal",
  "move": "move",
  "moon": "moon",
  "split": "split",
  "merge": "merge",
  "menu": "menu",
  "more": "ellipsis",
  "search": "search",
  "cart": "shopping-cart",
  "save": "save",
  "open": "folder-open",
  "minus": "minus",
  "zoomIn": "zoom-in",
  "zoomOut": "zoom-out",
  "left": "arrow-left",
  "right": "arrow-right",
  "chevDown": "chevron-down",
  "fold": "chevrons-up",
  "unfold": "chevrons-down",
  "fit": "maximize",
  "reset": "rotate-ccw",
  "undo": "undo-2",
  "redo": "redo-2",
  "delete": "trash-2",
  "warning": "triangle-alert",
  "clock": "clock",
  "stop": "square",
  "table": "table",
  "list": "list",
  "route": "route",
  "tree": "list-tree",
  "copy": "copy",
  "upload": "upload",
  "file": "file-text",
  "help": "circle-help",
  "filter": "filter",
  "panel": "panel-right",
  "map": "map",
  "shield": "shield-check",
  "chart": "chart-column",
  "link": "link",
  "keyboard": "keyboard",
  "eye": "eye",
  "db": "database",
  "sort": "arrow-down-wide-narrow",
  "swap": "arrow-left-right",
  "select": "square-check",
  "compare": "columns-2",
  "batch": "cog",
  "report": "file-text",
  "api": "plug",
  "folderOpen": "folder-open"
}
archive=Path(sys.argv[1]);digest=lambda b:hashlib.sha256(b).hexdigest()
expected=json.loads((V/'received-manifest-v0.60.json').read_text())['archiveSha256']
assert digest(archive.read_bytes())==expected,'Unexpected received archive SHA-256'
with zipfile.ZipFile(archive) as z:
    names={}
    for i in z.infolist():
        n=i.filename.replace('\\','/')
        assert not n.startswith('/') and '..' not in n.split('/') and ':' not in n and not stat.S_ISLNK(i.external_attr>>16)
        assert n not in names,n
        names[n]=i
    assert z.testzip() is None
    pkg=json.loads(z.read(names['node_modules/lucide-static/package.json']));assert pkg['version']=='1.81.0'
    icons={};files=[]
    for key,name in MAPPING.items():
        path='node_modules/lucide-static/icons/'+name+'.svg';b=z.read(names[path]);inner=re.search(r'<svg\b[^>]*>(.*?)</svg>',b.decode(),re.S).group(1).strip()
        assert not re.search(r'<(?:script|foreignObject)|\bon\w+=|href=',inner,re.I),path
        icons[key]=re.sub(r'>\s+<','><',inner)
        files.append({'key':key,'source':path,'sourceSha256':digest(b)})
    result='/* lucide-static 1.81.0 ISC; geometry extracted from supplied SVG files */\nwindow.lucide60='+json.dumps(icons,ensure_ascii=False,separators=(',',':'))+';\n'
    asset=V/'lucide-icons-1.81.0.local.js'
    if '--verify' in sys.argv: assert asset.read_bytes()==result.encode('utf-8'),'Derived geometry differs'
    else: asset.write_bytes(result.encode('utf-8'))
    (V/'lucide-manifest-v0.63.json').write_text(json.dumps({'archiveSha256':expected,'package':'lucide-static','version':pkg['version'],'outputFile':asset.name,'outputSha256':digest(result.encode('utf-8')),'icons':files},ensure_ascii=False,indent=2),encoding='utf-8')
    print('Lucide verified:',len(icons),'semantic keys,',len(set(MAPPING.values())),'distinct upstream SVG files')
