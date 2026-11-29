"""v0.75 段階2: CSS を組み替えても見た目が変わらないことを確かめる道具。

2つの画面ファイル一式（変更前と変更後）を同じ手順で操作し、各場面で全要素の計算後スタイル
（::before と ::after を含む）を突き合わせる。違いがあれば、要素・プロパティ・前後の値を出す。

使い方
  python tests/style_compare75.py <変更前の ui フォルダー> [変更後の ui フォルダー]
変更後を省くと src/TestEvidenceStudio/ui を使う。変更前を省くと、git の HEAD の ui を取り出して使う。

わかること・わからないこと
- 場面（下の STATES）で表示される要素の、計算後の値をすべて比べる。値が同じなら、その場面の見た目は同じ。
- マウスを重ねたとき（:hover）、場面に含めていないダイアログ、幅 1440 px 以外の画面幅は比べていない。
"""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from playwright.sync_api import sync_playwright
from ui_source import load_ui, wait_ui_idle

R = Path(__file__).resolve().parents[1]
UI = R / 'src/TestEvidenceStudio/ui'
MEM = ('<head><script>const mem75=new Map([["ux58.motion","off"]]);Object.defineProperty(window,"localStorage",'
       '{value:{getItem:k=>mem75.get(k)??null,setItem:(k,v)=>mem75.set(k,String(v)),removeItem:k=>mem75.delete(k)}});</script>')

CLOSE = 'dlg.open&&dlg.close();document.querySelectorAll(".flowBuilderOverlay71").forEach(n=>n.remove());let bp=document.getElementById("basketPanel42");if(bp)bp.hidden=true'
TAB = 'i=>[...document.querySelectorAll(".assetTabs31 button")][i].click()'

# 場面の名前と、その場面にするための JS。前の場面の状態を引き継ぐので、順番どおりに実行する
STATES = [
    ('home42', 'setPage("home42")'),
    *[(f'assets-tab{i}', f'setPage("assets");({TAB})({i})') for i in range(7)],
    ('screenEditor', 'setPage("assets");ux49.screenEditor(model31().nodes[0])'),
    ('basket', f'{CLOSE};D.basket42=[];ux42.addCandidates(model31().edges.slice(0,3).map(e=>ux42.makeRoute([e.id])));document.getElementById("basketButton42").click()'),
    ('registration', 'ux42.registration(ux42.basket())'),
    ('flowBuilder', f'{CLOSE};setPage("assets");({TAB})(2)'),
    ('design', f'{CLOSE};setPage("design")'),
    ('run', 'setPage("run")'),
    ('summary', 'setPage("summary")'),
    ('io', 'setPage("io")'),
    ('settings', 'setPage("settings")'),
    # ダーク表示（設定の「表示の色」）。最後にまとめて確かめる
    *[(f'dark-{pg}', f'{CLOSE};document.documentElement.dataset.theme62="dark";setPage("{pg}")') for pg in ('home42', 'assets', 'design', 'run', 'summary', 'settings')],
]

SNAP = r'''()=>{
  const out=[];
  const h=s=>{let x=2166136261;for(let i=0;i<s.length;i++){x^=s.charCodeAt(i);x=Math.imul(x,16777619)}return (x>>>0).toString(36)};
  // 独自プロパティ（--名前）の並びは毎回変わるので、並べ替えてから比べる
  const css=(el,pe)=>{const c=getComputedStyle(el,pe);const a=[];for(let i=0;i<c.length;i++){const n=c[i];a.push(n+':'+c.getPropertyValue(n))}return a.sort().join('\n')+'\n'};
  // 見た目に関係しない要素（script など）は、番号の数え方からも外す。読み込むファイルが増えても、ほかの要素の番号がずれないように
  const skip=el=>['SCRIPT','STYLE','LINK','META','TITLE','TEMPLATE'].includes(el.tagName)||el.id==='sonner71';
  const walk=(el,p)=>{
    // 右下の通知（#sonner71）は時間で消えるので比べない
    if(skip(el))return;
    let s=css(el,null);
    for(const pe of ['::before','::after']){const c=getComputedStyle(el,pe).content;if(c&&c!=='none'&&c!=='normal')s+=pe+'\n'+css(el,pe)}
    window.__styles75[p]=s;out.push([p,h(s)]);
    [...el.children].filter(c=>!skip(c)).forEach((c,i)=>walk(c,p+'/'+c.tagName+'~'+i));
  };
  window.__styles75={};walk(document.documentElement,'HTML');return out}'''


def head_ui(tmp):
    tmp = Path(tmp)
    tar = subprocess.run(['git', '-C', str(R), 'archive', 'HEAD', 'src/TestEvidenceStudio/ui'], check=True, capture_output=True).stdout
    subprocess.run(['tar', '-x', '-f', '-', '-C', str(tmp)], input=tar, check=True)
    return tmp / 'src/TestEvidenceStudio/ui'


def open_page(browser, ui):
    pg = browser.new_page(viewport={'width': 1440, 'height': 900})
    pg.set_default_timeout(15000)
    pg.context.set_offline(True)
    pg.errors = []
    pg.on('pageerror', lambda e: pg.errors.append(str(e)))
    pg.set_content(load_ui(Path(ui) / 'index.html').replace('<head>', MEM, 1))
    pg.evaluate('motion58.set("off");buildFlowTraceSample();setPage("home42");save()')
    wait_ui_idle(pg)
    return pg


def settled(pg):
    """描画と動きの終了を確かめてから、全要素の計算後スタイルを取る。"""
    wait_ui_idle(pg)
    return dict(pg.evaluate(SNAP))


def enter_state(pg, name, js):
    pg.evaluate(f'()=>{{{js}}}')
    wait_ui_idle(pg)
    if name == 'flowBuilder':
        pg.locator('#openFlowBuilder71').click()
        buttons = pg.locator('.flowBuilderOverlay71 .fbFeatBtn71')
        buttons.nth(1).wait_for()
        buttons.nth(0).click()
        buttons.nth(1).click()
        wait_ui_idle(pg)


def diff_props(a, b):
    pa = dict(line.split(':', 1) for line in a.split('\n') if ':' in line)
    pb = dict(line.split(':', 1) for line in b.split('\n') if ':' in line)
    return [(k, pa.get(k), pb.get(k)) for k in sorted(set(pa) | set(pb)) if pa.get(k) != pb.get(k)]


def compare(base_ui, new_ui, limit=40):
    problems = []
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
        pages = [open_page(browser, base_ui), open_page(browser, new_ui)]
        for name, js in STATES:
            for pg in pages:
                enter_state(pg, name, js)
            snaps = [settled(pg) for pg in pages]
            if set(snaps[0]) != set(snaps[1]):
                problems.append((name, '要素の並びが違う', sorted(set(snaps[0]) ^ set(snaps[1]))[:5]))
                continue
            bad = [k for k in snaps[0] if snaps[0][k] != snaps[1][k]]
            for k in bad[:limit]:
                a, b = (pg.evaluate('k=>window.__styles75[k]', k) for pg in pages)
                desc = pages[1].evaluate('k=>{let el=document.documentElement;const skip=e=>["SCRIPT","STYLE","LINK","META","TITLE","TEMPLATE"].includes(e.tagName)||e.id==="sonner71";for(const seg of k.split("/").slice(1)){el=[...el.children].filter(c=>!skip(c))[+seg.split("~")[1]]}return el.tagName.toLowerCase()+(el.id?"#"+el.id:"")+(el.className&&typeof el.className==="string"?"."+el.className.trim().split(/\\s+/).join("."):"")}', k)
                problems.append((name, desc, diff_props(a, b)[:8]))
            print(f'{name}: 要素 {len(snaps[0])} 件、違い {len(bad)} 件')
        errors = [e for pg in pages for e in pg.errors]
        browser.close()
    return problems, errors


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(prefix='ui_head75_') as tmp:
        base = Path(sys.argv[1]) if len(sys.argv) > 1 else head_ui(tmp)
        new = Path(sys.argv[2]) if len(sys.argv) > 2 else UI
        problems, errors = compare(base, new)
    for name, what, props in problems:
        print('---', name, what)
        for row in props:
            print('   ', row)
    if errors:
        print('JS エラー', errors)
    print('style_compare75', 'OK' if not problems and not errors else f'違い {len(problems)} 件')
    sys.exit(1 if problems or errors else 0)
