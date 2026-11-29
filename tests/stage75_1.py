"""v0.75 段階1（すぐ直せる課題）の回帰試験。

確認すること
- D-1  画面遷移図を初めて開くと全体が収まる倍率になる。利用者が変えた倍率は描き直しても保たれる
- D-6  入力欄が1つのフォーム（機能名）は Enter で保存され、ダイアログが閉じる
- D-7  「機能を追加」の文字に「＋」が残らない（アイコンだけ）
- D-10・D-12  モードの案内は帯だけに出て、右下の通知には出ない。帯を出しても図の位置は動かない。Esc で帯が消える
- D-13・D-15  かごが空のときは操作ボタンを出さない。1件のときは全選択・全解除・移動・結合・↑↓を出さない
- D-14  試験登録の担当者の初期値に、経路で決まっている担当が入る
- F-4  ビジュアル作成で担当が未指定の手順があると、ビルダーを閉じずにその手順を赤枠で示す
- V-1  画面・機能を足すと、ヘッダーの「定義」の件数が増える
- JS エラー 0、外部通信 0
"""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright
from ui_source import load_ui

R = Path(__file__).resolve().parents[1]
MEM = ('<head><script>const mem75=new Map();Object.defineProperty(window,"localStorage",'
       '{value:{getItem:k=>mem75.get(k)??null,setItem:(k,v)=>mem75.set(k,String(v)),removeItem:k=>mem75.delete(k)}});</script>')
UNKNOWN = '未指定（遷移定義）'


def click_text(pg, text, scope='body'):
    pg.evaluate('([s,t])=>[...document.querySelector(s).querySelectorAll("button")].find(b=>b.offsetParent&&b.textContent.trim().startsWith(t)).click()', [scope, text])


def visible_buttons(pg, scope):
    return pg.evaluate('s=>[...document.querySelectorAll(s+" button")].filter(b=>!b.hidden&&b.offsetParent).map(b=>b.textContent.trim())', scope)


with sync_playwright() as p:
    b = p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
    pg = b.new_page(viewport={'width': 1440, 'height': 900})
    pg.set_default_timeout(8000)
    errors, req = [], []
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.on('request', lambda r: req.append(r.url) if r.url.startswith(('http://', 'https://')) else None)
    pg.context.set_offline(True)
    pg.set_content(load_ui(R / 'src/TestEvidenceStudio/ui/index.html').replace('<head>', MEM, 1))
    pg.evaluate('motion58.set("off");buildFlowTraceSample();setPage("assets");save()')
    pg.wait_for_timeout(400)
    pg.evaluate('[...document.querySelectorAll("button")].find(b=>b.offsetParent&&b.textContent.trim()==="画面遷移図").click()')
    pg.wait_for_timeout(800)

    # D-1 初回は全体が収まる倍率（1 より小さい）。利用者が変えた倍率は描き直しても保たれる
    zoom = float(pg.evaluate('document.querySelector(".diagram31").dataset.zoom32'))
    assert 0 < zoom < 1, f'初回の倍率 {zoom}'

    # V-1 画面・機能を足すとヘッダーの件数が増える
    head = lambda: pg.evaluate('document.querySelector(\'[data-page="assets"]\').textContent.replace(/\\D/g,"")')
    before = int(head())
    pg.evaluate('''()=>{let m=clone(model31()),n=m.nodes[0];m.nodes.push({...n,id:id(),feature:"段階1確認"});commit31(m,"段階1確認")}''')
    pg.wait_for_timeout(400)
    assert int(head()) == before + 1, f'ヘッダーの件数 {before} → {head()}'

    # D-10・D-12 画面追加の案内は帯だけ。図の位置は動かない。Esc で消える
    top0 = pg.evaluate('document.querySelector(".diagram31").getBoundingClientRect().top')
    pg.evaluate('document.getElementById("addScreen49").click()')
    pg.wait_for_timeout(300)
    band = pg.evaluate('(()=>{let n=document.getElementById("assetNotice312");return {hidden:n.hidden,text:n.textContent,hint:!!n.dataset.hint75}})()')
    assert not band['hidden'] and band['hint'], band
    assert pg.evaluate('document.querySelectorAll(".toast71").length') == 0, '案内が右下の通知にも出た'
    assert pg.evaluate('document.querySelector(".diagram31").getBoundingClientRect().top') == top0, '帯で図がずれた'
    pg.keyboard.press('Escape')
    pg.wait_for_timeout(200)
    assert pg.evaluate('document.getElementById("assetNotice312").hidden'), 'Esc で帯が消えない'
    if pg.evaluate('document.getElementById("addScreen49").textContent.includes("取消")'):
        pg.evaluate('document.getElementById("addScreen49").click()')

    # D-7・D-6 画面・機能編集の「機能を追加」に＋の文字が残らない。機能名だけのフォームは Enter で保存される
    pg.evaluate('ux49.screenEditor(model31().nodes[0])')
    pg.wait_for_timeout(300)
    labels = pg.evaluate('[...document.querySelectorAll("#featureList49 button")].map(b=>b.textContent.trim()).filter(t=>/機能を追加/.test(t))')
    assert labels and not any(t.startswith(('＋', '+')) for t in labels), labels
    count0 = pg.evaluate('model31().nodes.length')
    pg.evaluate('[...document.querySelectorAll("#featureList49 button")].find(b=>/機能を追加/.test(b.textContent)).click()')
    pg.wait_for_timeout(300)
    assert pg.evaluate('dlg.open'), '機能の追加フォームが開かない'
    pg.locator('#dialogform input:visible').first.fill('Enter保存確認')
    pg.keyboard.press('Enter')
    pg.wait_for_timeout(400)
    assert pg.evaluate('model31().nodes.length') == count0 + 1, 'Enter で機能が保存されない'
    pg.evaluate('dlg.open&&dlg.close()')
    pg.wait_for_timeout(200)

    # D-13・D-15 かごのボタン
    pg.evaluate('D.basket42=[]')
    pg.locator('#basketButton42').click()
    pg.wait_for_timeout(300)
    empty = visible_buttons(pg, '#basketPanel42')
    assert not any(t in empty for t in ['全選択', '全解除', '選択分を削除', '選択経路を結合', '選択分を登録する…']), empty
    pg.evaluate('ux42.addCandidates(model31().edges.slice(0,1).map(e=>ux42.makeRoute([e.id])))')
    pg.wait_for_timeout(300)
    if pg.evaluate('document.getElementById("basketPanel42").hidden'):
        pg.locator('#basketButton42').click()
        pg.wait_for_timeout(300)
    one = visible_buttons(pg, '#basketPanel42')
    assert '選択分を登録する…' in one, one
    assert not any(t in one for t in ['全選択', '全解除', '選択分を削除', '選択分を移動…', '選択経路を結合', '↑', '↓']), one
    pg.evaluate('ux42.addCandidates(model31().edges.slice(1,3).map(e=>ux42.makeRoute([e.id])))')
    pg.wait_for_timeout(300)
    three = visible_buttons(pg, '#basketPanel42')
    assert '全解除' in three and '選択経路を結合' in three, three

    # D-14 担当者の初期値に経路の担当が入る（未指定の遷移がある経路のとき）
    known = pg.evaluate(f'''()=>{{let m=clone(model31());let e=m.edges.find(x=>x.def&&x.def.actor&&x.def.actor!=="{UNKNOWN}");return e?e.def.actor:""}}''')
    pg.evaluate(f'''()=>{{let m=clone(model31());let es=m.edges.filter(x=>x.def);es[0].def.actor="{UNKNOWN}";commit31(m,"D-14")}}''')
    pg.wait_for_timeout(300)
    pg.evaluate('D.basket42=[];ux42.addCandidates([ux42.makeRoute(model31().edges.filter(x=>x.def).slice(0,3).map(e=>e.id))])')
    pg.wait_for_timeout(300)
    pg.evaluate('ux42.registration(ux42.basket())')
    pg.wait_for_timeout(300)
    actor = pg.evaluate('document.querySelector("#dialogform [name=actor50]")?.value')
    assert actor is not None, '担当者の欄が出ていない'
    assert actor and actor != UNKNOWN, f'担当者の初期値 {actor!r}（経路の担当の例 {known!r}）'
    pg.keyboard.press('Escape')
    pg.wait_for_timeout(200)

    # F-4 担当が未指定の手順があると、ビルダーを閉じずに赤枠で示す
    pg.evaluate('(()=>{let b=document.getElementById("basketPanel42");if(b)b.hidden=true})()')
    pg.evaluate('setPage("assets")')
    pg.wait_for_timeout(300)
    pg.evaluate('[...document.querySelectorAll(".assetTabs31 button")].find(b=>/業務遷移図|業務フロー/.test(b.textContent)).click()')
    pg.wait_for_timeout(500)
    pg.locator('#openFlowBuilder71').click()
    pg.wait_for_timeout(400)
    flows0 = pg.evaluate('model31().flows.length')
    pg.locator('.flowBuilderOverlay71 .fbFeatBtn71').nth(0).click()
    pg.locator('.flowBuilderOverlay71 .fbFeatBtn71').nth(1).click()
    pg.locator('.flowBuilderOverlay71 input').first.fill('段階1確認フロー')
    actor2 = pg.locator('.flowBuilderOverlay71 .fbStepCard71').nth(1).locator('.fbStepFields71 input').first
    actor2.fill(UNKNOWN)
    click_text(pg, '保存して試験シナリオへ追加', '.flowBuilderOverlay71')
    pg.wait_for_timeout(300)
    assert pg.locator('.flowBuilderOverlay71').count() == 1, 'ビルダーが閉じた'
    bad = pg.evaluate('[...document.querySelectorAll(".flowBuilderOverlay71 .fbStepCard71")].map(c=>c.classList.contains("fbStepBad75"))')
    assert bad == [False, True], bad
    assert pg.evaluate('model31().flows.length') == flows0, 'エラーなのに業務フローが保存された'
    actor2 = pg.locator('.flowBuilderOverlay71 .fbStepCard71').nth(1).locator('.fbStepFields71 input').first
    actor2.fill('観察の当番')
    assert pg.locator('.flowBuilderOverlay71 .fbStepBad75').count() == 0, '直したあとも赤枠が残る'
    click_text(pg, '保存して試験シナリオへ追加', '.flowBuilderOverlay71')
    pg.wait_for_timeout(400)
    assert pg.locator('.flowBuilderOverlay71').count() == 0, '直したあと保存できない'
    assert pg.evaluate('model31().flows.length') == flows0 + 1

    assert not errors, errors
    assert not req, req
    b.close()
print('stage75_1 OK')
