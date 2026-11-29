"""確定したバージョンでは、配置変更と名称変更を始める時点で理由を知らせる。"""
from pathlib import Path
from playwright.sync_api import sync_playwright
from ui_source import load_ui

ROOT = Path(__file__).resolve().parents[1]
SOURCE = (ROOT / 'tests/systems80.py').read_text(encoding='utf-8')
HEAD = SOURCE[SOURCE.index("HEAD = '''") + 10:SOURCE.index("'''\nVOLATILE")]
NOTE = '確定したバージョンです。編集するには確定を解除するか、新しいバージョンを作ってください'
SNAP = '()=>JSON.stringify(systems80.bundle().map(k=>D[k]))'
failures = []


def check(value, label):
    print(('PASS ' if value else 'FAIL ') + label, flush=True)
    if not value:
        failures.append(label)


with sync_playwright() as p:
    browser = p.chromium.launch()
    pg = browser.new_page(viewport={'width': 1440, 'height': 900})
    pg.set_default_timeout(8000)
    errors = []
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.on('dialog', lambda d: d.accept())
    pg.set_content(load_ui(ROOT / 'src/TestEvidenceStudio/ui/index.html').replace('<head>', HEAD, 1))
    pg.wait_for_timeout(600)
    pg.evaluate((ROOT / 'mock/patch/demo_fixture.js').read_text(encoding='utf-8'))
    pg.wait_for_timeout(900)
    pg.evaluate('''()=>{setPage('design');render();assetMenu31('nodes');
      systems80.createVersion(null,null,'確認用');
      const a=systems80.list().active;systems80.fix(a.system,a.version)}''')

    def tab(name):
        pg.evaluate('t=>{if(dlg.open)dlg.close();assetDirty312=false;assetMenu31(t)}', name)
        pg.wait_for_timeout(400)

    def clear():
        pg.evaluate('document.getElementById("sonner71")?.replaceChildren()')

    def notified():
        return pg.locator('#sonner71 .sonnerText71').filter(has_text=NOTE).count() > 0

    def blocked(script, label):
        clear()
        before = pg.evaluate(SNAP)
        pg.evaluate(script)
        pg.wait_for_timeout(100)
        check(notified(), label + '：操作時に既存の通知で説明')
        check(not pg.locator('.treeRename78:visible,#dlg[open] input[name=name],.flowBuilderOverlay71,#assetForm312 [name=feature],#assetForm312 [name=description],#assetForm312 #flowRows312').count(),
              label + '：入力を始めない')
        check(pg.evaluate(SNAP) == before, label + '：定義を変えない')
        pg.evaluate('if(dlg.open)dlg.close();document.querySelector(".treeRename78")?.dispatchEvent(new KeyboardEvent("keydown",{key:"Escape",bubbles:true}))')
        if pg.locator('.flowBuilderOverlay71').count():
            pg.locator('.fbHead71 button').last.click()

    tab('nodes')
    blocked('ux48.renameGroup(ux48.catalog().groups[0])', 'グループ名の変更')
    blocked('ux48.renameCurrentScreen(ux48.catalog().screens[0])', '一覧・見出しの画面名変更')
    blocked('''()=>{const b=document.querySelector('.treeEntry53');b.focus();
      b.dispatchEvent(new KeyboardEvent('keydown',{key:'F2',bubbles:true}))}''', 'ツリーのF2')
    blocked('''()=>document.querySelector('.treeEntry53').dispatchEvent(new MouseEvent('dblclick',{bubbles:true}))''',
            'ツリーのダブルクリック')
    pg.evaluate('document.querySelector(".treeExpand53[aria-expanded=false]")?.click()')
    pg.wait_for_timeout(200)
    blocked('''()=>{const b=document.querySelector('.treeScreen53');b.focus();
      b.dispatchEvent(new KeyboardEvent('keydown',{key:'F2',bubbles:true}))}''', 'ツリーの画面名F2')
    blocked('''()=>document.querySelector('.treeScreen53').dispatchEvent(new MouseEvent('dblclick',{bubbles:true}))''',
            'ツリーの画面名ダブルクリック')
    pg.evaluate('ux48.screenView(ux48.catalog().screens[0])')
    pg.wait_for_timeout(200)
    blocked('document.querySelector(".hierRow48 button").click()', '機能一覧の名称変更')
    blocked('nodeDialog31(model31().nodes[0].id)', '全機能一覧・詳細の名称編集')

    tab('edges')
    blocked('ux51.renameScreen(ux48.catalog().screens[0])', '図の右クリック・画面編集の名称変更')
    blocked('ux49.featureForm(model31().nodes[0],model31().nodes[0])', '図の機能名変更')

    # 自由配置の画面タイトルを実際のマウスで引く。押した時点で通知する。
    pg.evaluate('free33=true;assetMenu31("edges")')
    pg.wait_for_timeout(500)
    clear()
    before = pg.evaluate(SNAP)
    title = pg.locator('.diagramWorkspace32 [data-screen40] > rect').first
    title.scroll_into_view_if_needed()
    box = title.bounding_box()
    x, y = box['x'] + 25, box['y'] + 20
    pg.mouse.move(x, y)
    pg.mouse.down()
    check(notified(), '自由配置：押した時点で理由を通知')
    pg.mouse.move(x + 100, y + 70, steps=5)
    check(pg.locator('svg > rect[stroke-dasharray="6 3"]').count() == 0, '自由配置：移動の仮枠を出さない')
    pg.mouse.up()
    check(pg.evaluate(SNAP) == before, '自由配置：配置を変えない')

    # 接続線のドラッグも、開始時に止める。
    pg.evaluate('document.querySelector("[data-mode53=edit]").click()')
    pg.wait_for_timeout(200)
    clear()
    port = pg.locator('.featurePort40 > circle').first
    port.scroll_into_view_if_needed()
    box = port.bounding_box()
    x, y = box['x'] + box['width'] / 2, box['y'] + box['height'] / 2
    pg.mouse.move(x, y)
    pg.mouse.down()
    check(notified(), '接続線：押した時点で理由を通知')
    pg.mouse.move(x + 50, y + 20, steps=3)
    check(pg.locator('.portGhost75').count() == 0, '接続線：仮の線を描かない')
    pg.mouse.up()
    check(pg.evaluate(SNAP) == before, '接続線：定義を変えない')

    # 旧形式の機能単位の自由配置も同じ入口で止める。
    pg.evaluate('''()=>{const original=diagram31;diagram31=freeSvg33;
      try{assetMenu31('edges')}finally{diagram31=original}}''')
    pg.wait_for_timeout(300)
    clear()
    node = pg.locator('.diagramWorkspace32 .free33 [data-diagram-node31]').first
    node.scroll_into_view_if_needed()
    original = node.get_attribute('transform')
    box = node.bounding_box()
    x, y = box['x'] + 20, box['y'] + 25
    pg.mouse.move(x, y)
    pg.mouse.down()
    check(notified(), '旧自由配置：押した時点で理由を通知')
    pg.mouse.move(x + 50, y + 20, steps=3)
    check(node.get_attribute('transform') == original, '旧自由配置：表示位置を変えない')
    pg.mouse.up()
    clear()
    node.focus()
    pg.keyboard.press('Alt+ArrowDown')
    check(notified() and pg.evaluate(SNAP) == before, '旧自由配置：Alt＋矢印も理由を通知し変更しない')

    tab('flows')
    blocked('editFlow312(model31().flows[0].id)', '業務フロー名の表編集')
    blocked('ux71.openVisualFlowBuilder(model31().flows[0].id)', '業務フロー名のビジュアル編集')
    before = pg.evaluate(SNAP)
    clear()
    pg.locator('.laneScroll31').evaluate('s=>{s.scrollLeft=60;s.scrollTop=30}')
    check(not notified() and pg.evaluate(SNAP) == before, '業務フロー図：閲覧スクロールで定義を変えない')

    tab('changes')
    blocked('changeDialog31(model31().changes[0]?.id)', '改修情報の名称変更')

    # ER図は読取専用。検索・選択と、業務フローの閲覧は確定中も使える。
    pg.evaluate("D.dbEr49={name:'sample.a5er',encoding:'UTF-8',text:'[Entity]\\nPName=sample\\nLName=見本\\nField=番号,id,INTEGER,NOT NULL,0'}")
    tab('db49')
    before = pg.evaluate(SNAP)
    clear()
    pg.locator('[data-er49]').first.click()
    pg.locator('input[aria-label="テーブル・列名を検索"]').fill('sample')
    check(pg.evaluate(SNAP) == before, 'ER図：確定中も選択・検索でき、データは変わらない')
    check(not notified(), 'ER図：閲覧操作を変更操作として扱わない')

    # 保存側の保護と、解除後の通常の名称変更を確認する。
    check(pg.evaluate('()=>{try{commit31(clone(model31()),"変更");return false}catch(e){return e.message.includes("確定したバージョン")}}'),
          '保存側：commit31の保護を維持')
    check(pg.evaluate('()=>{try{model31().nodes[0].target="変更";return false}catch(e){return e.message.includes("確定したバージョン")}}'),
          '保存側：読取専用モデルの保護を維持')
    pg.evaluate('()=>{const a=systems80.list().active;systems80.unfix(a.system,a.version)}')
    tab('nodes')
    pg.evaluate('ux48.renameGroup(ux48.catalog().groups[0])')
    check(pg.locator('#dlg[open] input[name=name]').count() == 1, '解除後：名称変更の入力を開ける')
    pg.locator('#dlg input[name=name]').fill('変更後グループ')
    pg.locator('#dlg button[type=submit]').click()
    check(pg.evaluate('ux48.catalog().groups.includes("変更後グループ")'), '解除後：名称変更を保存できる')
    tab('edges')
    pg.evaluate('free33=true;assetMenu31("edges")')
    pg.evaluate('document.querySelector("[data-mode53=view]").click()')
    pg.wait_for_timeout(300)
    before = pg.evaluate(SNAP)
    title = pg.locator('.diagramWorkspace32 [data-screen40] > rect').first
    title.scroll_into_view_if_needed()
    box = title.bounding_box()
    x, y = box['x'] + 25, box['y'] + 20
    pg.mouse.move(x, y)
    pg.mouse.down()
    pg.mouse.move(x, y + 30, steps=5)
    pg.mouse.up()
    check(pg.evaluate(SNAP) != before and pg.evaluate('!!D.diagramLayout51'), '解除後：ドラッグの配置を保存できる')
    check(not errors, 'JavaScript例外なし：' + str(errors))
    browser.close()

assert not failures, failures
