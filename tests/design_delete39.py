"""操作詳細から直接削除し、既存の確認・保存・ごみ箱復元を使う。"""
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
from ui_source import load_ui

ROOT = Path(__file__).resolve().parents[1]
HEAD = '''<head><script>
window.__host={saved:null,listeners:[]};
window.chrome=window.chrome||{};
Object.defineProperty(window.chrome,"webview",{configurable:true,value:{
addEventListener:(t,f)=>{if(t==="message")__host.listeners.push(f)},
removeEventListener(){},
postMessage:m=>{
 if(m.type==="ready")setTimeout(()=>__host.emit({type:"load",state:null,folder:"delete39",shortcuts:{}}),20);
 if(m.type==="save"){__host.saved=JSON.stringify(m.state);setTimeout(()=>__host.emit({type:"saved",rev:m.rev,keys:{},at:new Date().toISOString()}),20)}
},postMessageWithAdditionalObjects(){}}});
__host.emit=d=>{for(const f of __host.listeners)f({data:d})};
</script>'''
failures = []


def check(ok, label):
    print(('PASS ' if ok else 'FAIL ') + label, flush=True)
    if not ok:
        failures.append(label)


with sync_playwright() as p:
    browser = p.chromium.launch()
    try:
        pg = browser.new_page(viewport={'width': 1425, 'height': 890})
        pg.set_default_timeout(6000)
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.set_content(load_ui(ROOT / 'src/TestEvidenceStudio/ui/index.html').replace('<head>', HEAD, 1))
        pg.wait_for_timeout(600)
        pg.evaluate((ROOT / 'mock/patch/demo_fixture.js').read_text(encoding='utf-8'))
        pg.wait_for_timeout(600)
        pg.evaluate('setPage("design")')
        rows = pg.locator('.flowList30 .designPick54')
        rows.nth(2).click()
        pg.evaluate('''() => {
            setPage('run');registerShot(null,false);
            currentCase().expected[0].result='OK';save();setPage('design');
        }''')
        pg.wait_for_timeout(400)
        selected = pg.evaluate('selection')
        check(pg.evaluate('currentCase().shots.length === 1 && currentCase().expected[0].result === "OK"'),
              '判定・証跡がある操作で確認する')
        before = pg.evaluate('JSON.stringify(D)')
        order = pg.evaluate('ordered().map(q=>q.c.id)')
        payload = pg.evaluate('JSON.stringify(find(selection).node)')
        button = pg.locator('.designDetail54 [data-act=deleteDesign54]')
        check(button.count() == 1 and button.is_visible(), '選んだ操作の削除ボタンが直接1つ表示される')
        check(button.inner_text().strip() == '操作を削除', '既存の用語「操作を削除」を表示する')
        check(button.get_attribute('data-id') == selected, '削除対象が選んだ操作に切り替わる')
        check(pg.locator('.designDetail54 .designMore54,.designDetail54 summary').count() == 0,
              '三点リーダー・その他・開閉マークのメニューを表示しない')
        check(button.locator('svg').count() == 1, '削除のアイコンは1つだけ')

        button.click()
        pg.locator('#dlg[open]').wait_for()
        check(pg.locator('#dlg h2').inner_text() == 'ごみ箱へ移動', '既存の削除確認を開く')
        check(pg.evaluate('JSON.stringify(D)') == before, '確認を開いただけではデータを変えない')
        pg.locator('#dlg').get_by_role('button', name='キャンセル', exact=True).click()
        check(pg.evaluate('JSON.stringify(D)') == before, 'キャンセルで操作・判定・証跡を残す')

        button.focus()
        pg.keyboard.press('Enter')
        pg.locator('#dlg[open]').wait_for()
        pg.locator('#dlg button[type=submit]').click()
        pg.wait_for_function('id=>!ordered().some(q=>q.c.id===id)', arg=selected)
        pg.wait_for_function('id=>__host.saved && !JSON.parse(__host.saved).scenarios.find(s=>s.id===sid).order.includes(id)', arg=selected)
        check(pg.evaluate('ordered().map(q=>q.c.id)') == [i for i in order if i != selected],
              '選んだ操作だけを一覧から除く')
        check(pg.evaluate('JSON.stringify(trash17().at(-1).payload)') == payload,
              '操作・判定・証跡を既存形式のごみ箱に残す')
        pg.evaluate('__host.emit({type:"load",state:JSON.parse(__host.saved),folder:"delete39",shortcuts:{}})')
        pg.wait_for_timeout(600)
        pg.evaluate('setPage("design")')
        check(pg.evaluate('ordered().map(q=>q.c.id)') == [i for i in order if i != selected],
              '保存データを開き直しても削除が残る')
        pg.evaluate('trashDialog17()')
        pg.locator('#dlg [data-act=restore17]').first.click()
        pg.wait_for_function('id=>ordered().some(q=>q.c.id===id)', arg=selected)
        check(pg.evaluate('ordered().map(q=>q.c.id)') == order, 'ごみ箱から元の順へ復元できる')
        check(pg.evaluate('id=>JSON.stringify(find(id).node)', selected) == payload,
              '復元した操作・判定・証跡は元のまま')
        check(not errors, f'JSエラーなし {errors}')
    finally:
        browser.close()

sys.exit(1 if failures else 0)
