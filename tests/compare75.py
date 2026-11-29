"""v0.75 段階5: 証跡の比較スライダー（scripts/compare75.js）を確かめる。

確かめること
1. 再試験の履歴がある試験では、試験実施画面の「この試験の操作」に「前回の証跡と比べる」が出る（履歴がなければ出ない）。
2. 再試験エビデンス比較に、比べ方の切り替え（左右に並べる・重ねて比べる・違いを強調）があり、初めは左右に並べる。
3. 重ねて比べる: 前回と今回の画像を重ね、つまみの位置から右に今回を見せる。
4. 違いを強調: 今回の画像を差の合成で重ねる。
5. 比べ方は端末に残り、次に開いたときも同じ。片方の画像を選ばないと、重ねられない旨を出す。
6. 比べ方を変えても、プロジェクトのデータ D は変わらない。
7. JS エラーなし。
"""
from pathlib import Path
import shutil
import sys
from playwright.sync_api import sync_playwright
from ui_source import load_ui

R = Path(__file__).resolve().parents[1]
UI = R / 'src/TestEvidenceStudio/ui'
HEAD = ('<head><script>const mem75=new Map();Object.defineProperty(window,"localStorage",{value:{getItem:k=>mem75.has(k)?mem75.get(k):null,'
        'setItem:(k,v)=>mem75.set(k,String(v)),removeItem:k=>mem75.delete(k)}});</script>')
# 前回（赤）と今回（緑）の証跡を作り、前回を履歴に入れる（retakeNew と同じ形）
SETUP = """()=>{const mk=col=>{const cv=document.createElement('canvas');cv.width=320;cv.height=200;const g=cv.getContext('2d');
  g.fillStyle='#fff';g.fillRect(0,0,320,200);g.fillStyle=col;g.fillRect(40,40,120,80);return cv.toDataURL('image/png')};
  const c=currentCase(),shot=(n,col)=>({id:'cmp75-'+n,n,seq:n,kind:'image',imageData:mk(col),annotations:[],at:new Date().toISOString()});
  const z1=shot(1,'#c00');c.history.push({run:1,expected:c.expected.map(e=>({...e,result:'NG',links:[z1.id]})),shots:[z1],pairs:[],result:'NG'});
  const z2=shot(2,'#0a0');c.run=2;c.serial=2;c.shots=[z2];c.expected[0].links=[z2.id];render()}"""

failures = []


def check(cond, what):
    print(('OK  ' if cond else 'NG  ') + what, flush=True)
    if not cond:
        failures.append(what)


def open_dialog(pg):
    pg.locator('[data-r73menu=test]').click()
    pg.locator('.r73-menu [data-act=retest29]').click()
    pg.wait_for_function('!document.getElementById("oldPreview29")?.hidden && !document.getElementById("newPreview29")?.hidden', timeout=15000)
    pg.wait_for_timeout(200)


def pressed(pg):
    return pg.evaluate('[...document.querySelectorAll(".cmp75Bar [data-cmp75]")].filter(b=>b.getAttribute("aria-pressed")==="true").map(b=>b.dataset.cmp75)')


def main():
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
        pg = b.new_page(viewport={'width': 1440, 'height': 900})
        pg.set_default_timeout(8000)
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.set_content(load_ui(UI / 'index.html').replace('<head>', HEAD, 1))
        pg.evaluate((R / 'mock/patch/demo_fixture.js').read_text(encoding='utf-8'))
        pg.evaluate('setPage("run")')
        pg.wait_for_timeout(300)

        # 1. メニュー
        pg.locator('[data-r73menu=test]').click()
        check(pg.locator('.r73-menu [data-act=retest29]').count() == 0, '1. 履歴がなければ「前回の証跡と比べる」は出ない')
        pg.locator('[data-r73menu=test]').click()
        pg.evaluate(SETUP)
        pg.evaluate('setPage("run")')
        pg.wait_for_timeout(300)
        before = pg.evaluate('JSON.stringify(D)')
        open_dialog(pg)
        check(pg.locator('#dlg .previewGrid29').count() == 1, '1. 「前回の証跡と比べる」で再試験エビデンス比較が開く')

        # 2. 切り替え
        check(pg.locator('.cmp75Bar [data-cmp75]').count() == 3, '2. 比べ方の切り替えが3つある')
        check(pressed(pg) == ['side'], f'2. 初めは左右に並べる（{pressed(pg)}）')
        check(pg.locator('#oldPreview29').is_visible() and not pg.locator('.cmp75Stage').is_visible(), '2. 左右に並べる表示は今までどおり')

        # 3. 重ねて比べる
        pg.locator('[data-cmp75=slide]').click()
        check(pressed(pg) == ['slide'] and not pg.locator('#oldPreview29').is_visible() and pg.locator('.cmp75Stage').is_visible(), '3. 重ねて比べる表示に変わる')
        check(pg.locator('#oldImage29').is_visible() and pg.locator('#newImage29').is_visible(), '3. 重ねて比べる間も画像を選び直せる')
        srcs = pg.evaluate('[".cmp75Old",".cmp75New","#oldPreview29","#newPreview29"].map(s=>document.querySelector(s).getAttribute("src"))')
        check(srcs[0] == srcs[2] and srcs[1] == srcs[3] and srcs[0] != srcs[1], '3. 前回と今回の画像を重ねる')
        clip = pg.evaluate('getComputedStyle(document.querySelector(".cmp75New")).clipPath')
        check('50%' in clip, f'3. 初めは中央から右に今回を見せる（{clip}）')
        pg.locator('.cmp75Range').fill('20')
        clip = pg.evaluate('getComputedStyle(document.querySelector(".cmp75New")).clipPath')
        handle = pg.evaluate('(()=>{const v=document.querySelector(".cmp75View").getBoundingClientRect(),h=document.querySelector(".cmp75Handle").getBoundingClientRect();return Math.round((h.left+1-v.left)/v.width*100)})()')
        check('20%' in clip and abs(handle - 20) <= 1, f'3. つまみを動かすと境目が動く（{clip}、線 {handle}%）')
        pg.locator('.cmp75Range').focus()
        pg.keyboard.press('ArrowRight')
        check(pg.evaluate('document.querySelector(".cmp75Range").value') == '21', '3. キーボードでも境目を動かせる')

        # 4. 違いを強調
        pg.locator('[data-cmp75=diff]').click()
        blend = pg.evaluate('getComputedStyle(document.querySelector(".cmp75New")).mixBlendMode')
        clip = pg.evaluate('getComputedStyle(document.querySelector(".cmp75New")).clipPath')
        check(blend == 'difference' and clip == 'none' and not pg.locator('.cmp75Range').is_visible(), f'4. 差の合成で重ねる（{blend}、{clip}）')

        # 5. 端末に残る・片方だけのとき
        check(pg.evaluate('localStorage.getItem("ux75.compareMode")') == 'diff', '5. 比べ方が端末に残る')
        pg.evaluate('document.getElementById("dlg").close()')
        open_dialog(pg)
        check(pressed(pg) == ['diff'] and pg.locator('.cmp75Stage').is_visible(), '5. 次に開いたときも同じ比べ方')
        pg.select_option('#oldImage29', '')
        pg.wait_for_timeout(400)
        check(pg.locator('.cmp75Empty').is_visible() and not pg.locator('.cmp75View').is_visible(), '5. 片方の画像を選ばないと、重ねられない旨を出す')
        pg.evaluate('document.getElementById("dlg").close()')

        # 6. D
        check(pg.evaluate('JSON.stringify(D)') == before, '6. 比べ方を変えても D は変わらない')
        check(not errors, f'7. JS エラーなし {errors}')
        b.close()
    if failures:
        print(f'\n失敗 {len(failures)} 件')
        sys.exit(1)
    print('\nすべて成功')


if __name__ == '__main__':
    main()
