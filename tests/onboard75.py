"""v0.75 段階5: 初回ガイドのアニメーション（scripts/onboard75.js）を確かめる。

確かめること
1. 初めてホームを開くと「はじめての方へ」の案内が出て、定義・設計・実施・集計の4つが並ぶ。
2. 動きがあるときは、4つが順に出て線が左から伸びる（アニメーションが付く）。
3. 「動きを減らす」（動きの量「無効」）では、動かさずに全部を並べて見せる。
4. ほかの画面では出ない。
5. 「あとで見る」で閉じると端末に記録し、次からは出ない。
6. 「画面を見ながら操作ガイドを始める」で、操作ガイド（driver.js）が始まる。
7. 「表示の初期化」で、また出る。
8. 案内を出しても閉じても、プロジェクトのデータ D は変わらない。JS エラーなし。
"""
from pathlib import Path
import shutil
import sys
from playwright.sync_api import sync_playwright
from ui_source import load_ui

R = Path(__file__).resolve().parents[1]
UI = R / 'src/TestEvidenceStudio/ui'
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else None
HEAD = ('<head><script>const mem75=new Map();Object.defineProperty(window,"localStorage",{value:{getItem:k=>mem75.has(k)?mem75.get(k):null,'
        'setItem:(k,v)=>mem75.set(k,String(v)),removeItem:k=>mem75.delete(k)}});</script>')

# 画面を移ると、以前からある2つの記録が書き換わる。最後に開いた画面（D.project42.resume）と、
# 実施の画面での保存が残す「続きから再開」の位置（D.resume25）。操作ガイドも画面を移るので、
# この2つは比べる対象から外し、ほかの全部が変わらないことを確かめる。
DATA = '(()=>{const {resume25,...rest}=structuredClone(D);if(rest.project42)delete rest.project42.resume;return JSON.stringify(rest)})()'

failures = []


def check(cond, what):
    print(('OK  ' if cond else 'NG  ') + what, flush=True)
    if not cond:
        failures.append(what)


def go(pg, name):
    pg.evaluate(f'setPage("{name}")')
    pg.wait_for_timeout(300)


def main():
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
        pg = b.new_page(viewport={'width': 1440, 'height': 900})
        pg.set_default_timeout(8000)
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.set_content(load_ui(UI / 'index.html').replace('<head>', HEAD, 1))
        pg.evaluate((R / 'mock/patch/demo_fixture.js').read_text(encoding='utf-8'))
        pg.evaluate('motion58.set("standard")')
        go(pg, 'run')
        go(pg, 'home42')
        go(pg, 'home42')
        before = pg.evaluate(DATA)

        # 1. 案内
        card = pg.locator('#main .onboard75')
        check(card.is_visible(), '1. 初めてホームを開くと案内が出る')
        steps = pg.evaluate('[...document.querySelectorAll(".onboard75Steps b")].map(b=>b.textContent.replace(/^\\d/,""))')
        check(steps == ['定義', '設計', '実施', '集計'], f'1. 4つの作業が並ぶ（{steps}）')
        check(pg.evaluate('document.querySelector(".onboard75").nextElementSibling?.classList.contains("home42")'), '1. ホームの内容の上に出る')

        # 2. 動き
        anim = pg.evaluate('[...document.querySelectorAll(".onboard75Steps li")].map(li=>[getComputedStyle(li).animationName,getComputedStyle(li).animationDelay])')
        line = pg.evaluate('getComputedStyle(document.querySelector(".onboard75Steps"),"::after").animationName')
        check(card.get_attribute('data-motion75') == 'on' and all(a == 'onboard75In' for a, _ in anim) and [d for _, d in anim] == ['0s', '0.6s', '1.2s', '1.8s'] and line == 'onboard75Line',
              f'2. 4つが順に出て線が伸びる（{anim}、{line}）')
        if OUT:
            pg.wait_for_timeout(2600)
            card.screenshot(path=str(OUT / 'onboard75.png'))

        # 3. 動きを減らす
        pg.evaluate('motion58.set("off")')
        pg.evaluate('document.querySelector(".onboard75").remove();onboard75.mount()')
        pg.wait_for_timeout(100)
        still = pg.evaluate('[...document.querySelectorAll(".onboard75Steps li")].map(li=>getComputedStyle(li).animationName)')
        check(card.get_attribute('data-motion75') == 'off' and set(still) == {'none'}, f'3. 動きが「無効」なら動かさない（{still}）')
        pg.emulate_media(reduced_motion='reduce')
        pg.evaluate('motion58.set("rich");document.querySelector(".onboard75").remove();onboard75.mount()')
        pg.wait_for_timeout(100)
        still = pg.evaluate('[...document.querySelectorAll(".onboard75Steps li")].map(li=>getComputedStyle(li).animationName)')
        check(set(still) == {'none'}, f'3. OS の「動きを減らす」でも動かさない（{still}）')
        pg.emulate_media(reduced_motion='no-preference')
        pg.evaluate('motion58.set("standard")')

        # 4. ほかの画面
        go(pg, 'summary')
        check(pg.locator('.onboard75').count() == 0, '4. ほかの画面では出ない')
        go(pg, 'home42')
        check(pg.locator('.onboard75').count() == 1, '4. ホームに戻るとまた出る（まだ閉じていない）')

        # 5. 閉じる
        pg.locator('.onboard75Act [data-onboard75=close]').click()
        pg.wait_for_timeout(200)
        check(pg.locator('.onboard75').count() == 0 and pg.evaluate('localStorage.getItem("ux75.onboard")') == 'done', '5. 「あとで見る」で閉じて端末に記録する')
        go(pg, 'summary')  # 実施の画面は開くたびに「続きから再開」の時刻を記録するので、ここでは経由しない
        go(pg, 'home42')
        check(pg.locator('.onboard75').count() == 0, '5. 次からは出ない')

        # 7. 表示の初期化
        # 「表示・操作設定」のボタンから呼ぶ（段階5では呼ぶ所がなかった）
        pg.locator('#settings').click()
        pg.locator('#prefs43').click()
        pg.locator('#dlg [data-reset75]').click()
        pg.wait_for_timeout(100)
        check(pg.evaluate('localStorage.getItem("ux75.onboard")') is None, '7. 「表示・操作設定」の「表示の初期化」で記録が消える')
        pg.evaluate('dlg.open&&dlg.close()')
        go(pg, 'home42')
        check(pg.locator('.onboard75').count() == 1, '7. 表示の初期化でまた出る')

        # 6. 操作ガイド
        pg.locator('[data-onboard75=tour]').click()
        pg.locator('.driver-popover').wait_for()
        check(pg.locator('.onboard75').count() == 0 and pg.evaluate('localStorage.getItem("ux75.onboard")') == 'done', '6. 操作ガイドが始まり、案内は閉じる')
        pg.locator('.driver-popover-close-btn').click()
        pg.locator('.driver-popover').wait_for(state='detached')

        # 8. D
        go(pg, 'home42')
        check(pg.evaluate(DATA) == before, '8. 案内を出しても閉じても D は変わらない')
        check(not errors, f'8. JS エラーなし {errors}')
        b.close()
    if failures:
        print(f'\n失敗 {len(failures)} 件')
        sys.exit(1)
    print('\nすべて成功')


if __name__ == '__main__':
    main()
