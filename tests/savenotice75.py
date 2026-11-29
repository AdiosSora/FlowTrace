import re
import shutil
import sys
from playwright.sync_api import sync_playwright
from ft78 import UI, session
from transport75 import HOST
from ui_source import load_ui

NOT_AFTER_SAVE = {'notify(HOST?\'Excelを保存しました\'', 'notify(r.status===\'completed\'?\'保存しました\'', 'notify(\'試験登録を保存しました\')'}
OTHER_OWNER = {'ux71_nextgen.js'}
DIRECT = re.compile(r'(?<![\w.])notify\([^()]*?\'[^\'()]*保存しました[^\']*\'\)?')
TOAST = "(document.getElementById('notice')||{}).textContent||''"
failures = []


def check(cond, what):
    print(('OK  ' if cond else 'NG  ') + what, flush=True)
    if not cond:
        failures.append(what)


def direct_notices():
    found = []
    for f in sorted((UI / 'scripts').rglob('*.js')):
        if f.name in OTHER_OWNER:
            continue
        for m in DIRECT.finditer(f.read_text(encoding='utf-8-sig')):
            if not any(m.group(0).startswith(a) for a in NOT_AFTER_SAVE):
                found.append(f'{f.name}: {m.group(0)}')
    return found


DONE = {'saveNode': '変更を保存しました', 'saveCase': '変更を保存しました', 'scenario': 'シナリオを保存しました'}


def press(pg, act):
    pg.evaluate('''act => { document.getElementById('notice').innerHTML = '';
      selection = act === 'saveNode' ? S().actors[0].id : ordered()[0].c.id; page = 'design'; render();
      if (act === 'scenario') newScenario(true);
      else document.getElementById('main').innerHTML = (act === 'saveNode' ? nodeEdit : caseEdit)(find(selection)); }''', act)
    pg.locator('#dlg [type=submit]' if act == 'scenario' else f'#main [data-act={act}]').first.click()
    pg.wait_for_timeout(400)

def host_checks():
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
        pg = b.new_page(viewport={'width': 1440, 'height': 900})
        pg.set_default_timeout(8000)
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        html = load_ui(UI / 'index.html').replace('<head>', HOST, 1)
        pg.route('**/*', lambda r: r.abort())
        pg.route('https://tes.local/**', lambda r: r.fulfill(status=200, content_type='text/html; charset=utf-8', body=html))
        pg.goto('https://tes.local/index.html')
        pg.wait_for_function('window.__sent.some(m=>m.type==="ready")')
        pg.evaluate('''() => __host({type:"load",state:buildFlowTraceSample(),folder:"C:/x",shortcuts:"",imageRefs:true,backupFolder:"",backupStatus:""})''')
        pg.wait_for_timeout(500)

        def answer(kind, upto):
            pg.evaluate('''([kind, upto]) => __host(kind === "saved" ? {type:"saved",rev:upto,keys:{},at:new Date().toISOString()}
              : {type:"saveError",rev:upto,message:"ディスクに書けません"})''', [kind, upto])
            pg.wait_for_timeout(150)

        def last_rev():
            return pg.evaluate('Math.max(0,...window.__sent.filter(m=>m.type==="save").map(m=>m.rev))')

        answer('saved', 10 ** 6)
        for act, done in DONE.items():
            for kind in ['saveError', 'saved']:
                before = last_rev()
                press(pg, act)
                check(done not in pg.evaluate(TOAST), f'{act}: 応答の前は成功を出さない')
                sent = last_rev()
                check(sent > before, f'{act}: 保存を送る {before} -> {sent}')
                answer(kind, 10 ** 6)
                text = pg.evaluate(TOAST)
                if kind == 'saved':
                    check(done in text, f'{act}: 保存できたら成功を出す {text!r}')
                else:
                    check('保存失敗' in text and done not in text, f'{act}: 保存に失敗したら失敗を出す {text!r}')
        check(not errors, f'JS エラーなし {errors}')
        b.close()


def browser_checks():
    with session() as (pg, ok):
        for act, done in DONE.items():
            press(pg, act)
            text = pg.evaluate(TOAST)
            ok(done in text, f'ブラウザー版 {act}: 保存できたら成功を出す {text!r}')
        pg.evaluate('() => { localStorage.setItem = () => { throw new Error("quota") } }')
        for act, done in DONE.items():
            press(pg, act)
            text = pg.evaluate(TOAST)
            ok('保存不可' in text and done not in text, f'ブラウザー版 {act}: 失敗の表示を成功で上書きしない {text!r}')


def main():
    found = direct_notices()
    check(not found, f'保存の結果を待たずに「保存しました」を出す直書きが無い {found}')
    host_checks()
    browser_checks()
    if failures:
        print(f'\n失敗 {len(failures)} 件')
        sys.exit(1)


if __name__ == '__main__':
    main()
