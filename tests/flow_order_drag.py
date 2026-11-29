from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
from ui_source import load_ui

R = Path(__file__).resolve().parents[1]
UI = R / 'src/TestEvidenceStudio/ui'
HEAD = '''<head><script>window.__host={saved:null,initial:null,listeners:[]};
window.chrome=window.chrome||{};
Object.defineProperty(window.chrome,"webview",{configurable:true,value:{addEventListener:(t,f)=>{if(t==="message")__host.listeners.push(f)},removeEventListener(){},
postMessage:m=>{const x=JSON.parse(JSON.stringify(m));
 if(x.type==="ready")setTimeout(()=>__host.emit({type:"load",state:__host.initial,folder:"order-test",shortcuts:{}}),20);
 if(x.type==="save"){__host.saved=JSON.stringify(x.state);setTimeout(()=>__host.emit({type:"saved",rev:x.rev,keys:{},at:new Date().toISOString()}),40)}},
postMessageWithAdditionalObjects(){}}});
__host.emit=d=>{for(const f of __host.listeners)f({data:d})};</script>'''

failures = []


def check(ok, label, detail=''):
    print(('PASS ' if ok else 'FAIL ') + label + ('' if ok else f' {detail}'), flush=True)
    if not ok:
        failures.append(label)


def order(pg):
    return pg.evaluate('ordered().map(q=>q.c.id)')


def saved_order(pg):
    return pg.evaluate('JSON.parse(__host.saved).scenarios.find(s=>s.id===sid).order')


def reopen(pg):
    pg.evaluate('__host.emit({type:"load",state:JSON.parse(__host.saved),folder:"order-test",shortcuts:{}})')
    pg.wait_for_timeout(600)
    pg.evaluate('setPage("design")')
    pg.locator('.flowList30 [data-flow30]').first.wait_for()
    pg.wait_for_timeout(600)


def moved(items, src, dst):
    out = list(items)
    out.insert(dst, out.pop(src))
    return out


def open_design(browser, errors):
    pg = browser.new_page(viewport={'width': 1440, 'height': 900})
    pg.set_default_timeout(6000)
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.on('dialog', lambda d: d.accept())
    pg.set_content(load_ui(UI / 'index.html').replace('<head>', HEAD, 1))
    pg.wait_for_timeout(600)
    pg.evaluate((R / 'mock/patch/demo_fixture.js').read_text(encoding='utf-8'))
    pg.wait_for_timeout(900)
    pg.evaluate('setPage("design")')
    pg.locator('.flowList30 [data-flow30]').first.wait_for()
    pg.wait_for_timeout(600)
    return pg


def drag_card(pg, grip, src, dst):
    rows = pg.locator('.flowList30 [data-flow30]')
    a = rows.nth(src).locator(grip).first.bounding_box()
    t = rows.nth(dst).bounding_box()
    x = a['x'] + a['width'] / 2
    pg.mouse.move(x, a['y'] + a['height'] / 2)
    pg.mouse.down()
    pg.mouse.move(x + 10, a['y'] + a['height'] / 2 + 12, steps=5)
    pg.mouse.move(x, t['y'] + t['height'] * (0.8 if dst > src else 0.2), steps=20)
    pg.wait_for_timeout(300)
    pg.mouse.up()
    pg.wait_for_timeout(900)


with sync_playwright() as p:
    browser = p.chromium.launch()
    errors = []

    for grip, label in (('.designPick54 span b', 'カード本体'), ('.stepNumber30', '操作順の番号'), ('.dragHandle54', 'つまみ')):
        pg = open_design(browser, errors)
        for src, dst in ((0, 2), (4, 1)):
            before = order(pg)
            want = moved(before, src, dst)
            drag_card(pg, grip, src, dst)
            got = order(pg)
            check(got == want, f'一覧: {label}をつかんで {src + 1}番目を{dst + 1}番目へ', (before, got))
            if got != want:
                break
            check(saved_order(pg) == want, f'一覧: {label} の順が保存される')
            reopen(pg)
            check(order(pg) == want, f'一覧: {label} の順が開き直し後も残る')
        pg.close()

    pg = open_design(browser, errors)
    before = order(pg)
    pg.locator('.flowList30 .designPick54').nth(3).click()
    pg.wait_for_timeout(600)
    check(pg.evaluate('selection') == before[3] and order(pg) == before, '一覧: クリックは順を変えずに選択する')
    pg.close()

    # ネイティブのドラッグ開始が阻まれても、実際のマウス操作で移動・保存する。
    # 確定したバージョンでもシナリオの並べ替えは上下ボタンと同じように許可する。
    for fixed in (False, True):
        pg = open_design(browser, errors)
        pg.evaluate('''() => {
            systems80.createVersion(null, null, '並べ替え確認');
            ordered()[0].c.expected[0].result = 'OK';
            setPage('run');
            setPage('design');
        }''')
        if fixed:
            pg.evaluate('systems80.fix(systems80.list().active.system, systems80.list().active.version);render()')
        pg.wait_for_timeout(600)
        check(pg.evaluate('!!S().lock73'), '着手済みの試験番号を確定してから並べ替える')
        definitions = pg.evaluate('JSON.stringify([systems80.bundle().map(k=>D[k]),D.systems80])')
        cases = pg.evaluate('JSON.stringify(flat(S()).map(q=>[q.num,q.c]))')
        pg.evaluate('''() => {
            window.__nativeDrags = 0;
            document.addEventListener('dragstart', e => {
                if (e.target.closest('[data-flow30]')) { __nativeDrags++; e.preventDefault(); }
            }, true);
        }''')
        label = '確定中のバージョン' if fixed else '編集中のバージョン'
        for src, dst in ((0, 2), (4, 1)):
            before = order(pg)
            want = moved(before, src, dst)
            drag_card(pg, '.dragHandle54', src, dst)
            check(order(pg) == want, f'{label}: ネイティブのドラッグ開始なしで並べ替える')
            check(saved_order(pg) == want, f'{label}: ドラッグの順が保存される')
            notices = pg.evaluate('[...document.querySelectorAll("#sonner71,#notice")].map(e=>e.innerText).join(" ")')
            check('順番を変更しました（項番はそのまま）' in notices, f'{label}: 上下ボタンと同じ通知が出る')
            reopen(pg)
            check(order(pg) == want, f'{label}: ドラッグの順が開き直し後も残る')
        before = order(pg)
        selected = pg.evaluate('selection')
        src = before.index(selected)
        pg.locator('.designDetail54 [data-act=moveOrder][data-dir="1"]').click()
        pg.wait_for_timeout(900)
        want = moved(before, src, src + 1)
        check(order(pg) == want and saved_order(pg) == want, f'{label}: 下ボタンも同じように並べ替えて保存する')
        check(pg.evaluate('JSON.stringify(flat(S()).map(q=>[q.num,q.c]))') == cases, f'{label}: 項番・確定した試験番号・判定・証跡を変えない')
        check(pg.evaluate('JSON.stringify([systems80.bundle().map(k=>D[k]),D.systems80])') == definitions, f'{label}: バージョンと定義を変えない')
        check(pg.evaluate('__nativeDrags') == 0, f'{label}: ネイティブのドラッグ開始に依存しない')
        pg.close()

    pg = open_design(browser, errors)
    for src, dst, picked, label in ((0, 2, (), '下へ'), (3, 1, (), '上へ'), (0, 1, (), '1つ下へ'), (0, 3, (0, 1), '選択した2件を下へ')):
        before = order(pg)
        if picked:
            want = [k for k in before if k not in (before[0], before[1])]
            want[want.index(before[dst]) + 1:want.index(before[dst]) + 1] = [before[0], before[1]]
        else:
            want = moved(before, src, dst)
        pg.keyboard.press('Shift+T')
        rows = pg.locator('tr[data-row41]')
        rows.first.wait_for()
        for i in picked:
            rows.nth(i).locator('input[type=checkbox]').first.check()
        rows.nth(src).locator('.dragHandle41').drag_to(rows.nth(dst))
        pg.wait_for_timeout(300)
        draft = pg.evaluate('[...document.querySelectorAll("tr[data-row41]")].map(e=>e.dataset.row41)')
        check(draft == want, f'表編集: ドラッグで{label}', (before, draft))
        pg.locator('dialog[open] button', has_text='保存').last.click()
        pg.wait_for_timeout(800)
        check(saved_order(pg) == want, f'表編集: {label} の順が保存される')
        reopen(pg)
        check(order(pg) == want, f'表編集: {label} の順が開き直し後も残る')
    pg.close()

    check(not errors, 'ページの例外がない', errors[:3])
    browser.close()

print(f'失敗 {len(failures)} 件', failures)
sys.exit(1 if failures else 0)
