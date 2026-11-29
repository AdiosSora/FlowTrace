"""システム選択とバージョンメニューの操作・保存互換性。"""
from pathlib import Path
from playwright.sync_api import sync_playwright
from ui_source import load_ui

ROOT = Path(__file__).resolve().parents[1]
SOURCE = (ROOT / 'tests/systems80.py').read_text(encoding='utf-8')
HEAD = SOURCE[SOURCE.index("HEAD = '''") + 10:SOURCE.index("'''\nVOLATILE")]
checks = 0


def check(value, label):
    global checks
    assert value, label
    checks += 1
    print('PASS ' + label, flush=True)


with sync_playwright() as p:
    browser = p.chromium.launch()
    pg = browser.new_page(viewport={'width': 1425, 'height': 890})
    pg.set_default_timeout(6000)
    errors = []
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.on('dialog', lambda d: d.accept())
    pg.set_content(load_ui(ROOT / 'src/TestEvidenceStudio/ui/index.html').replace('<head>', HEAD, 1))
    pg.wait_for_timeout(600)
    pg.evaluate((ROOT / 'mock/patch/demo_fixture.js').read_text(encoding='utf-8'))
    pg.wait_for_timeout(900)
    pg.evaluate("setPage('design');render();assetMenu31('nodes')")
    pg.wait_for_timeout(200)
    snap = 'JSON.stringify(D)'
    before = pg.evaluate(snap)
    check(pg.locator('#s80system option').count() == 1, '未移行でもシステムはプルダウン')
    pg.locator('#s80menuButton').focus()
    pg.keyboard.press('Enter')
    check(pg.locator('#s80menu').is_visible(), 'Enterで開く')
    check(pg.locator('#s80menu [role=menuitem]').count() == 1, '未移行では新規作成だけを案内')
    pg.keyboard.press('Escape')
    check(pg.locator('#s80menu').is_hidden() and pg.locator('#s80menuButton').evaluate('e=>e===document.activeElement'), 'Escで閉じてフォーカスを戻す')
    check(pg.evaluate(snap) == before and not pg.evaluate('!!D.systems80'), '表示とメニュー操作では移行・保存しない')

    ids = pg.evaluate('''()=>{
      let other=systems80.addSystem('標本庫 <確認> & システム');
      let l=systems80.list(),sys=l.active.system,original=l.active.version;
      let editing=systems80.createVersion(other,null,'旧版の名前');
      let fixed=systems80.createVersion(other,null,'確定済み');
      systems80.fix(other,fixed);assetMenu31('nodes');
      return {other,sys,original,editing,fixed}
    }''')
    pg.wait_for_timeout(200)
    check(pg.locator('#s80system option').nth(1).inner_text() == '標本庫 <確認> & システム', 'システム名の記号をそのまま表示')
    before = pg.evaluate(snap)
    pg.locator('#s80menuButton').focus()
    pg.keyboard.press('ArrowDown')
    items = pg.locator('#s80menu [role=menuitem]')
    check(items.count() == 4 and items.nth(0).evaluate('e=>e===document.activeElement'), '4操作を1メニューに集約し矢印で開く')
    check(items.all_inner_texts() == ['このバージョンから新しいバージョン', 'バージョンを比較', 'バージョンを確定', 'バージョンの一覧・連携'], '操作の用語をそろえる')
    pg.keyboard.press('ArrowUp')
    check(items.nth(3).evaluate('e=>e===document.activeElement'), '上矢印で末尾に循環')
    pg.keyboard.press('Home')
    check(items.nth(0).evaluate('e=>e===document.activeElement'), 'Homeで先頭')
    pg.keyboard.press('End')
    check(items.nth(3).evaluate('e=>e===document.activeElement'), 'Endで末尾')
    pg.keyboard.press('Tab')
    check(pg.locator('#s80menu').is_hidden(), 'Tabで閉じる')
    pg.locator('#s80menuButton').click()
    pg.locator('#s80system').click()
    pg.keyboard.press('Escape')
    check(pg.locator('#s80menu').is_hidden(), '外側クリックで閉じる')
    check(pg.evaluate(snap) == before, 'メニューの開閉では保存データを変えない')
    pg.locator('#s80menuButton').focus()
    pg.keyboard.press('ArrowUp')
    pg.keyboard.press('Enter')
    check(pg.locator('#s80panel').is_visible() and pg.locator('#s80menu').is_hidden(), 'キーボードで一覧を開きメニューを閉じる')
    pg.locator('#s80panel [data-act=s80panel]').click()
    pg.locator('#s80menuButton').focus()
    pg.keyboard.press('Space')
    pg.keyboard.press('Space')
    check(pg.locator('#dlg[open] [name=label]').input_value() == 'v2.0', 'Spaceで作成画面を開き従来の初期名を保つ')
    pg.locator('#dlg [data-act=close]').first.click()

    pg.evaluate('assetDirty312=true')
    pg.select_option('#s80system', ids['other'])
    check(pg.locator('#s80system').input_value() == ids['sys'] and pg.evaluate('systems80.list().active.system') == ids['sys'], '未保存時は切り替えず選択表示も戻す')
    pg.evaluate('assetDirty312=false')
    shared = pg.evaluate('JSON.stringify(D.scenarios)')
    pg.select_option('#s80system', ids['other'])
    check(pg.evaluate('systems80.list().active.version') == ids['editing'], '最後の編集中バージョンを開く')
    check(pg.locator('#s80version option:checked').inner_text() == '旧版の名前（編集中）', '保存済みの名前は置換せず表示する')
    check(pg.evaluate('JSON.stringify(D.scenarios)') == shared, '共有の試験・証跡を保つ')
    pg.wait_for_timeout(250)
    saved = pg.evaluate('JSON.parse(__host.saved)')
    pg.evaluate('s=>__host.emit({type:"load",state:s,folder:"C:/tmp/systems80",shortcuts:{}})', saved)
    pg.wait_for_timeout(700)
    check(pg.evaluate('systems80.list().active.version') == ids['editing'], '保存して再読込しても選択を保つ')
    check(pg.evaluate('systems80.list().systems[0].versions[0].label') == 'v1.0', '初期名v1.0の互換を保つ')

    pg.evaluate("assetMenu31('nodes')")
    pg.select_option('#s80version', ids['fixed'])
    check('確定したバージョンです' in pg.locator('#s80fixed').inner_text(), '確定中の常設案内を保つ')
    pg.locator('#s80menuButton').click()
    check('確定を解除' in pg.locator('#s80menu').inner_text(), '確定中はメニューから解除できる')
    pg.keyboard.press('Escape')
    pg.evaluate('systems80ui.canEdit()')
    check('新しいバージョンを作ってください' in pg.locator('#sonner71').inner_text(), '編集開始時の案内も新しい用語で維持')
    pg.evaluate('''sys=>{for(let v of systems80.list().systems.find(s=>s.id===sys).versions)
      if(v.state!=='fixed')systems80.fix(sys,v.id)}''', ids['other'])
    pg.select_option('#s80system', ids['sys'])
    pg.select_option('#s80system', ids['other'])
    check(pg.evaluate('systems80.list().active.version') == ids['fixed'], 'すべて確定なら最後のバージョンを開く')
    pg.evaluate('''()=>{while(systems80.list().systems.length<100)
      systems80.addSystem('システム'+systems80.list().systems.length);assetMenu31('nodes')}''')
    check(pg.locator('#s80system option').count() == 100 and pg.locator('#s80bar [data-act=s80system]').count() == 0, '上限100システムでも選択肢に収まりボタンは増えない')
    check(pg.locator('#s80bar').evaluate('e=>e.scrollWidth===e.clientWidth'), '100システムでも帯を横にはみ出さない')
    legacy = pg.evaluate('''()=>{
      let def={actor:'利用者',target:'旧版の画面',action:'旧版の操作',expected:['旧版の結果']};
      let model={nodes:[{id:'n1',target:'旧版の画面'}],edges:[{id:'e1',from:'n1',to:'n1',def}],flows:[]};
      let input={system:'sy1',base:'v1',target:'v2',diff:{added:[{key:'e:e1',kind:'edge',id:'e1',name:'操作'}],changed:[],removed:[]},baseData:{assets31:{nodes:[],edges:[],flows:[]}},targetData:{assets31:model},
        existing:[{key80:'diff:e:e1@sy1/v2',fp80:'d6d8098f',op80:'d14e0103',scenario80:'s1'}]};
      let c=candidates80(input)[0];return {key:c.key,fp:c.definition.fingerprint,created:c.created}
    }''')
    # d3c48d9 の候補生成・照合値。保存済みの文言に「版」があっても同じ候補になる。
    check(legacy['key'] == 'diff:e:e1@sy1/v2' and legacy['fp'] == 'd6d8098f', '変更前の候補キーと指紋に一致する')
    check(legacy['created'], '変更前に保存した試験を作成済みとして照合できる')
    check(not errors, 'JavaScript例外なし: ' + str(errors))
    browser.close()

print(f'OK system_menu35 checks={checks}')
