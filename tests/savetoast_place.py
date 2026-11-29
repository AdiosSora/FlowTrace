"""業務フロー保存の通知にある「試験に追加」の回帰試験。

確認すること
- 保存したときと同じ場所なら、手順の件数だけ試験が増える
- 保存したあとでシナリオ・バージョン・システム・プロジェクトを変えると取り込まず、理由を警告で知らせる
- 保存した業務フローがなくなっていても取り込まない
- 取り込まないときは、開いている場所の試験も業務フローも作成元も変わらない
- JS エラー 0
"""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright
from ui_source import load_ui

R = Path(__file__).resolve().parents[1]
MEM = ('<head><script>const memToast=new Map();Object.defineProperty(window,"localStorage",'
       '{value:{getItem:k=>memToast.get(k)??null,setItem:(k,v)=>memToast.set(k,String(v)),removeItem:k=>memToast.delete(k)}});</script>')

# 通知を作ったあとで場所を変える操作
MOVES = {
    'シナリオ': '''()=>{const s=clone(S());s.id=id();s.no=D.nextScenario++;s.name="別のシナリオ";s.actors=[];s.order=[];s.targets={};s.nextActor=0;
        D.scenarios.push(s);sid=s.id;selection=null;ensureData();setPage("design")}''',
    'バージョン': '()=>{systems80.createVersion()}',
    'システム': '()=>{const k=systems80.addSystem("別の標本システム");systems80.switchTo(k,systems80.list().systems.find(s=>s.id===k).versions[0].id)}',
    # 同じ見本を作り直すと、業務フローの ID が同じ別のプロジェクトになる
    'プロジェクト': '()=>{buildFlowTraceSample();D.project="別のプロジェクト"}',
    '業務フローの削除': '()=>{const m=clone(model31());m.flows=m.flows.filter(f=>f.id!=="flowGarden");commit31(m,"削除")}',
}
STATE = '''()=>JSON.stringify({project:D.project,sid,active:D.systems80?.active||null,
    tests:D.scenarios.map(s=>[s.id,flat(s).map(q=>[q.c.id,q.c.source31||null])]),flows:model31().flows})'''
COUNT = '()=>D.scenarios.reduce((n,s)=>n+ordered(s).length,0)'


def save_flow(pg):
    pg.evaluate('motion58.set("off");buildFlowTraceSample();setPage("assets");assetMenu31("flows");save()')
    pg.wait_for_timeout(500)
    pg.evaluate('ux71.openVisualFlowBuilder("flowGarden")')
    pg.locator('.flowBuilderOverlay71 .fbStepCard71').first.wait_for()
    steps = pg.locator('.flowBuilderOverlay71 .fbStepCard71').count()
    pg.locator('.fbFoot71 button', has_text='業務フローを保存').click()
    button = pg.locator('.sonnerItem71 button', has_text='試験に追加')
    button.wait_for()
    return steps, button


with sync_playwright() as p:
    b = p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
    html = load_ui(R / 'src/TestEvidenceStudio/ui/index.html').replace('<head>', MEM, 1)
    errors = []
    for label in [None, *MOVES]:
        pg = b.new_page(viewport={'width': 1440, 'height': 900})
        pg.set_default_timeout(8000)
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.on('dialog', lambda d: d.accept())
        pg.context.set_offline(True)
        pg.set_content(html)
        steps, button = save_flow(pg)
        if label:
            pg.evaluate(MOVES[label])
            pg.wait_for_timeout(200)
        before, count = pg.evaluate(STATE), pg.evaluate(COUNT)
        assert button.count() == 1, f'{label}: 通知のボタンが残っていない'
        button.evaluate('b=>b.click()')
        pg.wait_for_timeout(700)
        warned = pg.locator('.sonnerItem71', has_text='試験に追加していません').count()
        if label:
            assert pg.evaluate(STATE) == before, f'{label}を変えたのに内容が変わった'
            assert warned == 1, f'{label}: 警告の数 {warned}'
        else:
            added = pg.evaluate(COUNT) - count
            assert steps > 0 and added == steps, f'同じ場所: 追加 {added} / 手順 {steps}'
            assert warned == 0, '同じ場所なのに警告が出た'
        print('PASS', label or '同じ場所', flush=True)
        pg.close()
    assert not errors, errors
    b.close()
print('savetoast_place: OK')
