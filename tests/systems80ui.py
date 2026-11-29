import sys, json
from pathlib import Path
from playwright.sync_api import sync_playwright
from ui_source import load_ui

ROOT = Path(__file__).resolve().parents[1]
SRC = (ROOT / 'tests' / 'systems80.py').read_text(encoding='utf-8')
HEAD = SRC[SRC.index("HEAD = '''") + 10:SRC.index("'''\nVOLATILE")]
SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else None
SNAP = '()=>JSON.stringify([D.assets31,D.diagramLayout33,D.diagramLayout51,D.screenNotes34,D.dbEr49])'
CASES = '()=>D.scenarios.flatMap(s=>flat(s).map(q=>q.c))'
NOTES = '()=>[...document.querySelectorAll("#sonner71 .sonnerText71,#edgeError50,#assetNotice312,#dialogform [role=alert],#assetImportReport312")].filter(e=>e.getClientRects().length).map(e=>e.innerText.trim()).filter(Boolean).join(" / ")'
FIXED = '確定したバージョンは変更できません'

checks = 0


def ok(cond, label, detail=''):
    global checks
    if not cond:
        raise AssertionError(f'{label} {detail}')
    checks += 1


with sync_playwright() as p:
    browser = p.chromium.launch()
    pg = browser.new_page(viewport={'width': 1440, 'height': 900})
    errors = []
    natives = []
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.on('dialog', lambda d: (natives.append(d.message), d.accept()))

    def wait(ms=700):
        pg.wait_for_timeout(ms)

    def shot(name):
        if SHOTS:
            SHOTS.mkdir(parents=True, exist_ok=True)
            pg.screenshot(path=str(SHOTS / name))

    def tab(name):
        pg.evaluate('t=>{if(dlg.open)dlg.close();assetDirty312=false;assetMenu31(t);document.querySelectorAll("#sonner71 li").forEach(x=>x.remove())}', name)
        wait(900)

    def click(selector, ms=700):
        pg.locator(selector).first.click()
        wait(ms)

    def bar(act):
        if not pg.locator(f'#s80bar [data-act={act}]').is_visible():
            click('#s80menuButton')
        click(f'#s80bar [data-act={act}]')

    def dialog_button(text):
        click(f'#dialogform button:has-text("{text}")', 900)

    def listing():
        return pg.evaluate('()=>systems80.list()')

    def active_system():
        data = listing()
        return next(s for s in data['systems'] if s['id'] == data['active']['system'])

    def pick_version(label):
        value = next(v['id'] for v in active_system()['versions'] if v['label'] == label)
        pg.select_option('#s80version', value)
        wait(1100)

    def ops():
        return pg.evaluate('()=>model31().edges.map(e=>JSON.stringify(e))')

    def menu(selector, item, position=None):
        tab('edges')
        wait(500)
        pg.locator('.diagramWorkspace32 .diagram31 ' + selector).first.click(button='right', force=True, position=position)
        wait(400)
        pg.locator('[role=menu] button:visible,[role=menuitem]:visible').filter(has_text=item).first.click()
        wait(900)

    pg.set_content(load_ui(ROOT / 'src/TestEvidenceStudio/ui/index.html').replace('<head>', HEAD, 1))
    wait(600)
    pg.evaluate((ROOT / 'mock/patch/demo_fixture.js').read_text(encoding='utf-8'))
    wait(900)
    pg.evaluate('setPage("design");render()')
    wait(300)
    tab('nodes')

    ok(pg.locator('#s80bar').count() == 1, '帯がある')
    ok(pg.locator('#s80bar [data-act=s80diff]').count() == 0, '未移行は控えめな帯')
    ok(pg.evaluate('()=>!D.systems80'), '表示だけでは移行しない')

    first_ops = ops()
    bar('s80newVersion')
    ok(pg.get_attribute('#dialogform [name=label]', 'maxlength') == '100', 'バージョン名の入力欄は 100 文字まで')
    dialog_button('作成')
    data = listing()
    ok(data['migrated'] and len(data['systems'][0]['versions']) == 2, 'バージョンを作る')
    ok(active_system()['versions'][1]['active'], '新しいバージョンを開く')

    tab('edges')
    pg.get_by_text('変える', exact=True).first.click()
    wait()
    click('#assetPage312 button[data-act=edge31]:has-text("編集")')
    field = pg.locator('#assetPage312 [name=op]')
    field.fill(field.input_value() + ' バージョン2で追加した確認')
    bar('s80diff')
    wait()
    ok(pg.locator('#s80diff').count() == 0 and '保存または破棄' in pg.evaluate(NOTES), '未保存の入力があると比較を開かない', pg.evaluate(NOTES))
    pg.locator('#assetPage312 button[type=submit]:visible').click()
    wait(900)
    second_ops = ops()
    ok(first_ops != second_ops, '図を変える')

    before = pg.evaluate(CASES)
    tab('edges')
    bar('s80diff')
    summary = pg.locator('#s80summary').inner_text()
    ok('変更 1' in summary and '追加 0' in summary and '削除 0' in summary, '差分の件数', summary)
    pg.locator('#s80diff summary').click()
    text = pg.locator('#s80diff').inner_text()
    ok(all(w not in text for w in ('screen51:', 'transitionKind', 'expect31')), '内部名を出さない', text)
    boxes = pg.evaluate('()=>[...document.querySelectorAll("#s80diff [data-key80]")].map(x=>[x.dataset.key80.split(":")[0],x.checked,x.disabled])')
    ok(sum(1 for b in boxes if b[1]) == 1 and len(boxes) >= 2, '追加・変更だけ初期選択', boxes)
    shot('04-diff.png')
    pg.fill('#s80scenario', 'バージョンの確認<b>試験</b>')
    click('#s80diff [data-act=s80create]', 1500)
    after = pg.evaluate(CASES)
    made = len(after) - len(before)
    ok(made >= 1 and after[:len(before)] == before, '試験を作り既存は変えない', made)
    ok(f'{made}件の試験を作りました' in pg.evaluate(NOTES), '作成件数の通知', pg.evaluate(NOTES))
    source = after[-1].get('source31') or {}
    version2 = listing()['active']['version']
    ok(source.get('version80') == version2 and source.get('key80') and source.get('base80'), 'バージョンの情報が付く', source)
    tab('edges')
    if not pg.locator('#s80diff').count():
        bar('s80diff')
    ok(pg.locator('#s80diff .s80done').count() == 1, '作成済みの表示')
    ok(pg.locator('#s80diff [data-key80]:checked').count() == 0, '作成済みは初期選択しない')
    bar('s80diff')

    count = len(after)
    pg.evaluate('()=>{let n=model31().nodes[0];ux42.addDefinition(n,transitionDef31(n,"担当者","Web","かご経由の操作","かご経由の確認",Object.keys(kinds23)[0]),"")}')
    wait()
    pg.evaluate('setPage("design");render()')
    wait()
    pg.locator('button:visible').filter(has_text='試験追加かご').first.click()
    wait()
    pg.locator('.basketPanel42 input[type=checkbox]:visible').first.check()
    wait(300)
    pg.locator('button:visible').filter(has_text='選択分を登録する').first.click()
    wait()
    pg.locator('#dialogform [type=submit]').click()
    wait(1500)
    cases = pg.evaluate(CASES)
    added = [c for c in cases if c['action'] == 'かご経由の操作']
    ok(len(cases) == count + 1 and added, 'かご経由の登録', (len(cases), count, pg.evaluate(NOTES)))
    ok((added[0].get('source31') or {}).get('version80') == version2, 'かご経由にもバージョンの情報', added[0].get('source31'))

    close = pg.locator('.basketPanel42 button:visible').filter(has_text='閉じる')
    if close.count():
        close.first.click()
        wait()
    tab('nodes')
    bar('s80panel')
    ok('確定したバージョンの図は書き換えません' in pg.locator('#s80panel').inner_text(), 'バージョンのパネル')
    shot('01-bar-panel.png')

    bar('s80addSystem')
    ok(pg.get_attribute('#dialogform [name=name]', 'maxlength') == '100', 'システム名の入力欄は 100 文字まで')
    pg.fill('#dialogform [name=name]', '標本<b>&"x')
    dialog_button('追加')
    wait(500)
    ok(active_system()['name'] == '標本<b>&"x', 'システムを追加')
    ok(pg.locator('#s80bar b b').count() == 0 and '標本<b>&"x' in pg.locator('#s80bar').inner_text(), '名前をエスケープする')
    old_names = pg.evaluate('()=>{let s=D.systems80.systems[0],v=s.versions[1];let shared=D.name+D.scenarios.map(x=>x.name).join();return v.data.assets31.nodes.flatMap(n=>[n.target,n.feature]).filter(w=>!shared.includes(w))}')
    for name in ('nodes', 'edges', 'flows', 'changes', 'add', 'exchange', 'db49'):
        tab(name)
        body = pg.evaluate('()=>{let c=document.querySelector("#assetPage312").cloneNode(true);c.querySelectorAll("#s80bar,#s80panel").forEach(x=>x.remove());return c.textContent}')
        ok(pg.evaluate('()=>model31().nodes.length') == 0, '空のシステム', name)
        left = [w for w in old_names if w and w in body]
        ok(not left, '前のバージョンの内容が残らない', (name, left))
        ok(not errors, '空のシステムでエラーがない', (name, errors))

    pg.evaluate('()=>{let src=D.systems80.systems[0].versions[1].data.assets31.nodes[0],m=clone(model31());m.nodes.push({...clone(src),id:"acc-1",group:"標本整理",target:"標本ラベル画面",feature:"ラベル機能"});commit31(m,"試験用")}')
    account = listing()['active']['system']
    tab('nodes')
    bar('s80newVersion')
    dialog_button('作成')
    other = next(s for s in listing()['systems'] if s['id'] != account)
    pg.select_option('#s80system', other['id'])
    wait(1200)
    ok(listing()['active']['system'] == other['id'] and ops() == second_ops, 'システムを切り替える')
    tab('nodes')
    if not pg.locator('#s80panel').count():
        bar('s80panel')
    target_system = next(s for s in listing()['systems'] if s['id'] == account)
    for version, label in ((target_system['versions'][1], '消える相手への連携'), (target_system['versions'][0], '記録を標本へ渡す')):
        click('#s80panel [data-act=s80addLink]')
        pg.select_option('#dialogform [name=target]', json.dumps([account, version['id']], separators=(',', ':')))
        pg.select_option('#dialogform [name=toNode]', 'acc-1')
        pg.fill('#dialogform [name=label]', label)
        dialog_button('追加')
    ok(pg.locator('#s80panel tr[data-link80]').count() == 2, '連携を追加', pg.evaluate(NOTES))
    pg.select_option('#s80system', account)
    wait(1200)
    pick_version(target_system['versions'][0]['label'])
    tab('nodes')
    if not pg.locator('#s80panel').count():
        bar('s80panel')
    click(f'#s80panel [data-act=s80removeVersion][data-ver="{target_system["versions"][1]["id"]}"]', 1100)
    pg.select_option('#s80system', other['id'])
    wait(1200)
    tab('nodes')
    if not pg.locator('#s80panel').count():
        bar('s80panel')
    ok('相手がありません' in pg.locator('#s80panel').inner_text(), '相手がない表示')
    pg.locator('#s80panel h3').nth(1).scroll_into_view_if_needed()
    shot('02-links.png')
    bar('s80map')
    ok(pg.locator('#s80map g[data-map80]').count() == 2 and pg.locator('#s80map path.s80line').count() == 1, '全システムの連携図')
    ok('相手がありません' in pg.locator('#s80map').inner_text(), '図の一覧にも相手がない表示')
    shot('03-map.png')
    pg.evaluate('()=>{document.documentElement.dataset.theme62="dark"}')
    wait(400)
    shot('06-map-dark.png')
    pg.evaluate('()=>{delete document.documentElement.dataset.theme62}')
    bar('s80map')
    if not pg.locator('#s80panel').count():
        bar('s80panel')
    count_links = pg.locator('#s80panel tr[data-link80]').count()
    pg.locator('#s80panel tr[data-link80]').filter(has_text='消える相手への連携').locator('[data-act=s80removeLink]').click()
    wait(900)
    ok(pg.locator('#s80panel tr[data-link80]').count() == count_links - 1, '連携を削除')
    click('#s80panel [data-act=s80panel]')

    tab('edges')
    bar('s80fix')
    ok(listing()['fixed'] and pg.locator('#s80fixed').is_visible(), '確定中の表示')
    frozen = pg.evaluate(SNAP)
    for name in ('nodes', 'edges', 'flows', 'changes', 'exchange'):
        tab(name)
        ok(pg.locator('#s80fixed').is_visible(), '確定中は常に説明', name)
    menu('[data-diagram-node31]', '機能名を変更')
    ok(not pg.locator('#dlg[open] input[name=name]').count(), '確定中は名称変更の入力を開かない')
    ok('確定したバージョンです' in pg.evaluate(NOTES), '確定中の名称変更を操作時に説明', pg.evaluate(NOTES))
    shot('05-fixed.png')
    ok(pg.evaluate(SNAP) == frozen, '確定中は名称が変わらない')
    menu('[data-diagram-node31]', '機能を削除')
    ok((FIXED in pg.evaluate(NOTES) or '削除できません' in pg.evaluate(NOTES)) and pg.evaluate(SNAP) == frozen, '確定中は削除できず理由が出る', pg.evaluate(NOTES))
    menu('[data-diagram-edge31]', '遷移を編集')
    if pg.locator('#assetPage312 [name=op]').count():
        pg.locator('#assetPage312 [name=op]').fill('確定中の変更')
        pg.locator('#assetPage312 button[type=submit]:visible').click()
        wait(900)
    ok(FIXED in pg.evaluate(NOTES) and pg.evaluate(SNAP) == frozen, '確定中の遷移保存を説明', pg.evaluate(NOTES))
    tab('exchange')
    # 複製した定義は別の資産なので、取込を確定できる形にするには uuid71 を外す。同じ uuid71 のままなら取込前に拒否する。
    build = '(fresh)=>{let m=clone(model31()),n={...clone(m.nodes[0]),id:"zz-imp",target:"取込画面",feature:"取込機能"};if(fresh)assetObjects312(n).forEach(x=>delete x.uuid71);m.nodes.push(n);return JSON.stringify({format:"KantanAssets",version:1,assets:m})}'
    pg.set_input_files('#assetFile312', files=[{'name': 'dup.json', 'mimeType': 'application/json', 'buffer': pg.evaluate(build, False).encode()}])
    wait(900)
    report = pg.locator('#assetImportReport312').inner_text()
    ok('uuid71' in report and '重複' in report and pg.locator('#assetApply312').is_disabled(), '同じ uuid71 の取込は確定できない', report)
    pg.set_input_files('#assetFile312', files=[{'name': 'a.json', 'mimeType': 'application/json', 'buffer': pg.evaluate(build, True).encode()}])
    wait(900)
    ok(pg.locator('#assetApply312').is_enabled(), '確定中でも取込の検証は通る', pg.locator('#assetImportReport312').inner_text())
    click('#assetApply312', 900)
    ok(FIXED in pg.evaluate(NOTES) and pg.evaluate(SNAP) == frozen, '確定中の取込を説明', pg.evaluate(NOTES))
    memo = {'format': 'test-evidence-screen-notes', 'version': 1, 'notes': [{'id': 'nt1', 'nodeId': pg.evaluate('()=>model31().nodes[0].id'), 'kind': '機能メモ', 'status': '未対応', 'title': '確定中メモ', 'body': '本文', 'changeIds': [], 'imagePng': ''}]}
    tab('exchange')
    pg.set_input_files('#noteFile34', files=[{'name': 'n.json', 'mimeType': 'application/json', 'buffer': json.dumps(memo).encode()}])
    wait(900)
    dialog_button('取り込む')
    ok('確定したバージョンです' in pg.evaluate(NOTES) and pg.evaluate(SNAP) == frozen, '確定中のメモ取込を説明', pg.evaluate(NOTES))
    ok(not errors, '確定中に例外が漏れない', errors)

    tab('edges')
    bar('s80unfix')
    ok(not listing()['fixed'] and pg.locator('#s80fixed').count() == 0, '確定を解除')
    tab('edges')
    pick_version('v1.0')
    ok(ops() == first_ops, 'バージョンの切替で内容が入れ替わる')
    ok(pg.evaluate('()=>!selected33&&!connect33&&!assetFilter31&&!assetChange31'), '選択とフィルターを残さない')
    ok('バージョン2で追加した確認' not in pg.evaluate('()=>document.querySelector("#assetPage312").textContent'), '前のバージョンの図を残さない')
    pick_version('v2.0')
    ok(ops() == second_ops, 'バージョンを戻す')
    ok(not errors, 'ページエラーがない', errors)
    browser.close()

print(f'OK systems80ui checks={checks}')
