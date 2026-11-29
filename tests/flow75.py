"""v0.75 段階5: 業務遷移図の見通し（F-1、scripts/flow75.js）を確かめる。

確かめること
1. 「業務遷移図」の見出しの行に、並べ方の切り替え（縦に流す・横に流す・列を詰める・ミニマップ）がある。
2. 列を詰める: 担当の列の幅が狭くなり、もう一度押すと元の指定に戻る。
3. 横に流す: 担当が行、手順が列になり、線は横向きに描き直される。縦に戻すと元の指定と線に戻る。
4. ミニマップ: 縮図に手順の数だけ四角があり、押すとその位置へ移る。
5. 操作順の一覧では切り替えを隠す。
6. 設定は端末（localStorage）に残り、プロジェクトのデータ D は変わらない。「表示の初期化」で初めに戻る。
7. JS エラーなし。
"""
from pathlib import Path
import json
import shutil
import sys
from playwright.sync_api import sync_playwright
from ui_source import load_ui

R = Path(__file__).resolve().parents[1]
UI = R / 'src/TestEvidenceStudio/ui'
HEAD = ('<head><script>const mem75=new Map();Object.defineProperty(window,"localStorage",{value:{getItem:k=>mem75.has(k)?mem75.get(k):null,'
        'setItem:(k,v)=>mem75.set(k,String(v)),removeItem:k=>mem75.delete(k)}});</script>')

failures = []


def check(cond, what):
    print(('OK  ' if cond else 'NG  ') + what, flush=True)
    if not cond:
        failures.append(what)


def grid_style(pg):
    return pg.evaluate('document.querySelector("#lane31 .lanes31").getAttribute("style")')


def paths(pg):
    return pg.evaluate('[...document.querySelectorAll("#lane31 .visitLink40 path")].map(p=>p.getAttribute("d"))')


def press(pg, key):
    pg.locator(f'.flow75Bar [data-flow75={key}]').click()
    pg.wait_for_timeout(250)


def main():
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
        pg = b.new_page(viewport={'width': 1440, 'height': 900})
        pg.set_default_timeout(8000)
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.set_content(load_ui(UI / 'index.html').replace('<head>', HEAD, 1))
        pg.evaluate((R / 'mock/patch/demo_fixture.js').read_text(encoding='utf-8'))
        pg.evaluate('setPage("assets");assetMenu31("flows")')
        pg.wait_for_timeout(600)
        # 最後に開いた画面（resume）は、次に画面を移ったときに記録されるので、もう一度移ってから基準を取る
        pg.evaluate('setPage("assets");assetMenu31("flows")')
        pg.wait_for_timeout(300)
        before = pg.evaluate('JSON.stringify(D)')

        # 1. 切り替え
        check(pg.locator('.head .flow75Bar').count() == 1, '1. 見出しの行に切り替えがある')
        pressed = pg.evaluate('Object.fromEntries([...document.querySelectorAll(".flow75Bar [data-flow75]")].map(b=>[b.dataset.flow75,b.getAttribute("aria-pressed")]))')
        check(pressed == {'down': 'true', 'across': 'false', 'narrow': 'false', 'map': 'false'}, f'1. 初めは縦に流す表示（{pressed}）')
        orig, orig_paths = grid_style(pg), paths(pg)
        n = pg.evaluate('document.querySelectorAll("#lane31 .lanes31>b").length') - 1
        check(n >= 2 and len(orig_paths) >= 1, f'1. 担当 {n} 列、線 {len(orig_paths)} 本')

        # 2. 列を詰める
        press(pg, 'narrow')
        check('190px' in grid_style(pg) and pg.locator('[data-flow75=narrow][aria-pressed=true]').count() == 1, '2. 列を詰めると列の幅が狭くなる')
        press(pg, 'narrow')
        check(grid_style(pg) == orig, '2. もう一度押すと元の指定に戻る')

        # 3. 横に流す
        press(pg, 'across')
        check(pg.evaluate('document.getElementById("lane31").dataset.flow75') == 'across', '3. 横に流す表示になる')
        rows = pg.evaluate('[...document.querySelectorAll("#lane31 .lanes31>.screenVisit40")].map(c=>[c.style.gridRow,c.style.gridColumn])')
        cols = [int(c) for _, c in rows]
        check(all(int(r) >= 2 for r, _ in rows) and cols == sorted(cols) and len(set(cols)) == len(cols), f'3. 手順は左から右へ、担当の行に並ぶ（{rows}）')
        boxes = pg.evaluate('[...document.querySelectorAll("#lane31 .lanes31>.screenVisit40")].map(c=>c.getBoundingClientRect().left)')
        check(boxes == sorted(boxes) and boxes[0] < boxes[-1], '3. 画面上でも左から右へ並ぶ')
        vbs = pg.evaluate('[...document.querySelectorAll("#lane31 .visitLink40 svg")].map(s=>s.getAttribute("viewBox"))')
        check(all(v == '0 0 30 100' for v in vbs) and all(d.startswith('M0 ') for d in paths(pg)), '3. 線が横向きに描き直される')
        check(pg.evaluate('document.querySelectorAll("#lane31 .visitLink40")[0].getBoundingClientRect().height') > 100, '3. 線が担当の行の高さまで伸びる')
        press(pg, 'down')
        check(grid_style(pg) == orig and paths(pg) == orig_paths, '3. 縦に戻すと元の指定と線に戻る')

        # 4. ミニマップ
        press(pg, 'map')
        check(pg.locator('#lane31 .flow75Map').count() == 1, '4. ミニマップが出る')
        cards = pg.evaluate('document.querySelectorAll("#lane31 .lanes31>.screenVisit40").length')
        check(pg.locator('.flow75Map i').count() == cards, f'4. 縮図に手順の数（{cards}）だけ四角')
        box = pg.locator('.flow75Map').bounding_box()
        pg.mouse.click(box['x'] + box['width'] / 2, box['y'] + box['height'] - 3)
        pg.wait_for_timeout(300)
        top = pg.evaluate('document.querySelector("#lane31 .laneScroll31").scrollTop')
        view = pg.evaluate('parseFloat(document.querySelector(".flow75View").style.top)')
        check(top > 0 and view > 0, f'4. 押した位置へ移り、見えている範囲の枠も動く（scrollTop={top}, 枠={view}）')
        press(pg, 'map')
        check(pg.locator('.flow75Map').count() == 0, '4. もう一度押すと消える')

        # 5. 操作順の一覧
        pg.evaluate('()=>{const l=document.getElementById("lane31");l.dataset.flow55="list"}')
        pg.wait_for_timeout(250)
        check(not pg.locator('.flow75Bar').is_visible(), '5. 操作順の一覧では切り替えを隠す')
        pg.evaluate('()=>{const l=document.getElementById("lane31");l.dataset.flow55="lanes"}')
        pg.wait_for_timeout(250)
        check(pg.locator('.flow75Bar').is_visible(), '5. 担当別の図に戻すと出る')

        # 6. 設定と D
        press(pg, 'across')
        saved = json.loads(pg.evaluate('localStorage.getItem("ux75.flowLayout")') or '{}')
        check(saved.get('across') is True, f'6. 設定が端末に残る（{saved}）')
        pg.evaluate('setPage("assets");assetMenu31("flows")')
        pg.wait_for_timeout(500)
        check(pg.evaluate('document.getElementById("lane31").dataset.flow75') == 'across', '6. 描き直しても横に流す表示のまま')
        after = pg.evaluate('JSON.stringify(D)')
        check(after == before, '6. 並べ方を変えても D は変わらない')
        pg.evaluate('resetViews60()')
        pg.wait_for_timeout(300)
        check(pg.evaluate('localStorage.getItem("ux75.flowLayout")') is None and pg.evaluate('flow75.prefs.across') is False, '6. 表示の初期化で初めに戻る')

        check(not errors, f'7. JS エラーなし {errors}')
        b.close()
    if failures:
        print(f'\n失敗 {len(failures)} 件')
        sys.exit(1)
    print('\nすべて成功')


if __name__ == '__main__':
    main()
