import shutil
import sys
from playwright.sync_api import sync_playwright
from ft78 import UI
from transport75 import HOST
from ui_source import load_ui

TOAST = "(document.getElementById('notice')||{}).textContent||''"
failures = []


def check(cond, what):
    print(('OK  ' if cond else 'NG  ') + what, flush=True)
    if not cond:
        failures.append(what)


def main():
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
        first = pg.evaluate('Math.max(0,...window.__sent.filter(m=>m.type==="save").map(m=>m.rev))')
        pg.evaluate('''r => __host({type:"saved",rev:r,keys:{},at:new Date().toISOString()})''', first)
        pg.wait_for_timeout(200)

        def sent():
            return pg.evaluate('window.__sent.filter(m=>m.type==="save").map(m=>m.rev)')

        def reply(kind, r):
            pg.evaluate('''([kind, r]) => __host(kind === "saved" ? {type:"saved",rev:r,keys:{},at:new Date().toISOString()}
              : {type:"saveError",rev:r,message:"ディスクに書けません"})''', [kind, r])
            pg.wait_for_timeout(200)

        pg.evaluate("() => { document.getElementById('notice').innerHTML=''; save(); notifySaved75('一つ目を保存しました') }")
        a = sent()[-1]
        pg.evaluate("() => { save(); notifySaved75('二つ目を保存しました') }")
        pg.wait_for_timeout(3400)
        b2 = sent()[-1]
        check(b2 > a, f'応答が来ないまま待ち時間を過ぎると次の保存も送る {a} -> {b2}')
        reply('saved', b2)
        check('二つ目を保存しました' in pg.evaluate(TOAST), '新しい保存の成功を出す')
        reply('saveError', a)
        text = pg.evaluate(TOAST)
        check('保存失敗' not in text and '二つ目を保存しました' in text, f'古い保存の失敗が新しい保存の成功を覆わない {text!r}')
        check(pg.evaluate('storageError') is False, '古い保存の失敗で保存失敗の状態にしない')

        pg.evaluate("() => { document.getElementById('notice').innerHTML=''; save(); notifySaved75('三つ目を保存しました') }")
        c = sent()[-1]
        reply('saveError', c)
        text = pg.evaluate(TOAST)
        check('保存失敗' in text and '三つ目を保存しました' not in text, f'新しい保存の失敗はこれまでどおり出す {text!r}')
        check(pg.evaluate('storageError') is True, '新しい保存の失敗では保存失敗の状態にする')

        pg.evaluate("() => { document.getElementById('notice').innerHTML=''; save(); notifySaved75('四つ目を保存しました') }")
        d = sent()[-1]
        pg.evaluate("() => { save(); notifySaved75('五つ目を保存しました') }")
        pg.wait_for_timeout(3400)
        e = sent()[-1]
        check(e > d, f'待ち時間を過ぎると次の保存も送る {d} -> {e}')
        reply('saveError', e)
        reply('saved', d)
        text = pg.evaluate(TOAST)
        check('保存失敗' in text and '四つ目を保存しました' not in text and '五つ目を保存しました' not in text, f'新しい保存の失敗の後に届いた古い保存の成功は失敗の通知を覆わない {text!r}')
        check(pg.evaluate('storageError') is True, '新しい保存の失敗の後に届いた古い保存の成功で保存失敗の状態を解除しない')

        pg.evaluate("() => { document.getElementById('notice').innerHTML=''; save(); notifySaved75('六つ目を保存しました') }")
        f = sent()[-1]
        reply('saved', f)
        text = pg.evaluate(TOAST)
        check('六つ目を保存しました' in text, f'失敗より新しい保存の成功は出す {text!r}')
        check(pg.evaluate('storageError') is False, '失敗より新しい保存の成功で保存失敗の状態を解除する')

        pg.evaluate("() => { document.getElementById('notice').innerHTML=''; save(); notifySaved75('七つ目を保存しました') }")
        g = sent()[-1]
        pg.evaluate("() => { save(); notifySaved75('八つ目を保存しました') }")
        pg.wait_for_timeout(3400)
        h = sent()[-1]
        reply('saved', g)
        reply('saveError', h)
        text = pg.evaluate(TOAST)
        check('保存失敗' in text and '八つ目を保存しました' not in text, f'古い保存の成功の後に届いた新しい保存の失敗は出す {text!r}')
        check(pg.evaluate('storageError') is True, '古い保存の成功の後に届いた新しい保存の失敗で保存失敗の状態にする')

        k = sent()[-1]
        pg.evaluate('() => { save() }')
        reply('saved', sent()[-1])
        pg.evaluate('() => { setPage("assets"); D.basket42=[]; ux42.addCandidates(model31().edges.slice(0,1).map(e=>ux42.makeRoute([e.id]))); ux42.registration(ux42.basket()) }')
        pg.locator('#dialogform button[type=submit]').click()
        pg.wait_for_timeout(300)
        r = sent()[-1]
        check(r > k, f'登録で保存を送る {k} -> {r}')
        pg.evaluate("() => { document.querySelectorAll('.sonnerItem71').forEach(x=>x.remove()); save() }")
        pg.wait_for_timeout(3400)
        r2 = sent()[-1]
        reply('saveError', r2)
        reply('saved', r)
        text = pg.evaluate("[...document.querySelectorAll('.sonnerItem71')].map(x=>x.textContent).join('|')")
        check('登録の保存に失敗しました' in text and '試験登録を保存しました' not in text, f'新しい保存の失敗の後に届いた古い登録の成功は登録の成功を出さない {text!r}')
        check(pg.locator('#dialogform button[type=submit]').count() == 0 or pg.locator('#dialogform button[type=submit]').is_enabled(), '新しい保存の失敗で登録の待ちが終わる')
        check(not errors, f'JS エラーなし {errors}')
        b.close()
    if failures:
        print(f'\n失敗 {len(failures)} 件')
        sys.exit(1)
    print('\nすべて成功')


if __name__ == '__main__':
    main()
