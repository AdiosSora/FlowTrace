"""v0.75 画面を操作しただけでは保存データ（D）が変わらないことの試験。

確認すること
- サンプル（植物の観察記録）を開き、一度保存したあと、各工程・各画面を開いて回っても JSON.stringify(D) が変わらない
- 画像の重複管理（blobIndex71）は、件数が変わらないかぎり書き換わらない
- 試験の中身を変えて保存すると、その試験の updatedAt71 だけが進む（ほかの試験は変わらない）
- JS エラー 0、外部通信 0
"""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright
from ui_source import load_ui

R = Path(__file__).resolve().parents[1]
MEM = ('<head><script>const mem75=new Map();Object.defineProperty(window,"localStorage",'
       '{value:{getItem:k=>mem75.get(k)??null,setItem:(k,v)=>mem75.set(k,String(v)),removeItem:k=>mem75.delete(k)}});</script>')
PAGES = ['home42', 'assets', 'design', 'run', 'summary', 'io', 'settings', 'home42']


def snapshot(pg):
    # 再開位置（どの画面・どの試験を開いていたか）は「続きから再開」のために D に残す決まりなので、比べる対象から外す
    return pg.evaluate('JSON.stringify(D,(k,v)=>k==="resume"||k==="resume25"?undefined:v)')


with sync_playwright() as p:
    b = p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
    pg = b.new_page(viewport={'width': 1440, 'height': 900})
    pg.set_default_timeout(8000)
    errors, req = [], []
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.on('request', lambda r: req.append(r.url) if r.url.startswith(('http://', 'https://')) else None)
    pg.context.set_offline(True)
    pg.set_content(load_ui(R / 'src/TestEvidenceStudio/ui/index.html').replace('<head>', MEM, 1))
    pg.evaluate('motion58.set("off");buildFlowTraceSample();setPage("home42");save()')
    pg.wait_for_timeout(400)

    base = snapshot(pg)
    visited = []
    for name in PAGES:
        if not pg.evaluate(f'!!document.querySelector(\'[data-page="{name}"]\')') and name != 'settings':
            continue
        pg.evaluate(f'setPage("{name}")')
        pg.wait_for_timeout(350)
        visited.append(name)
        now = snapshot(pg)
        assert now == base, f'{name} を開いただけで D が変わった（{len(base)} → {len(now)} 文字）'
    print('開いた画面', visited)

    # 試験の中身を変えて保存すると、その試験の更新日時だけが進む
    stamps = pg.evaluate('ordered().map(q=>q.c.updatedAt71)')
    project_stamp = pg.evaluate('D.updatedAt71')
    assert all(stamps), '保存後は全試験に updatedAt71 がある'
    pg.wait_for_timeout(20)
    pg.evaluate('ordered()[1].c.title=(ordered()[1].c.title||"")+"（変更）";save()')
    after = pg.evaluate('ordered().map(q=>q.c.updatedAt71)')
    changed = [i for i, (x, y) in enumerate(zip(stamps, after)) if x != y]
    assert changed == [1], f'更新日時が進んだ試験 {changed}'
    assert pg.evaluate('D.updatedAt71') > project_stamp, 'プロジェクトの更新日時も進む'

    assert not errors, errors
    assert not req, req
    b.close()
print('stable75 OK')
