"""v0.75 段階4: 実行の工程を Preact + htm + signals の部品で描くことを確かめる。

確かめること
1. 同梱の Preact・signals・htm が読み込まれ、window.ui75 がある。
2. 検索欄に打つと一覧が絞られ、欄のフォーカスとカーソル位置はそのまま（欄を作り直さない）。
3. 絞り込みの切り替え・メニューの開閉は render() を呼ばない（signals で該当する部品だけが描き直される）。
4. 前提・テストデータの <details> を開いたまま描き直しても、閉じない。
5. Escape でメニューが閉じる。
6. JS エラーなし。
"""
from pathlib import Path
import shutil
import sys
from playwright.sync_api import sync_playwright
from ui_source import load_ui

R = Path(__file__).resolve().parents[1]
UI = R / 'src/TestEvidenceStudio/ui'
MEM = ('<head><script>const mem75=new Map();Object.defineProperty(window,"localStorage",{value:{getItem:k=>mem75.get(k)||null,'
       'setItem:(k,v)=>mem75.set(k,v),removeItem:k=>mem75.delete(k)}});</script>')

failures = []


def check(cond, what):
    print(('OK  ' if cond else 'NG  ') + what, flush=True)
    if not cond:
        failures.append(what)


def builder(pg):
    """業務フローのビジュアル作成（F-2・F-3）"""
    pg.evaluate('(()=>{let b=document.getElementById("basketPanel42");if(b)b.hidden=true;setPage("assets")})()')
    pg.wait_for_timeout(300)
    pg.evaluate('[...document.querySelectorAll(".assetTabs31 button")].find(b=>/業務遷移図|業務フロー/.test(b.textContent)).click()')
    pg.wait_for_timeout(400)
    pg.click('#openFlowBuilder71')
    pg.wait_for_selector('.flowBuilderOverlay71 .fbFeatBtn71')
    pg.wait_for_timeout(800)  # 開くときの動きが終わってから測る
    btns = '.flowBuilderOverlay71 .fbLeft71 .fbFeatBtn71'
    n = pg.evaluate('document.querySelectorAll("%s").length' % btns)
    before = pg.evaluate('()=>[...document.querySelectorAll("%s")].map(b=>Math.round(b.getBoundingClientRect().top))' % btns)
    first = pg.evaluate_handle('document.querySelectorAll("%s")[1]' % btns)
    # 続けて3回押す。間で位置を測り直さない（人が同じ場所を続けて押すのと同じ）
    boxes = [pg.locator(btns).nth(i).bounding_box() for i in range(min(3, n))]
    for bx in boxes:
        pg.mouse.click(bx['x'] + bx['width'] / 2, bx['y'] + bx['height'] / 2)
    pg.wait_for_timeout(800)
    after = pg.evaluate('()=>[...document.querySelectorAll("%s")].map(b=>Math.round(b.getBoundingClientRect().top))' % btns)
    count = pg.evaluate('document.querySelectorAll(".flowBuilderOverlay71 .fbStepCard71").length')
    check(count == len(boxes), f'F-2. 左の一覧のボタンを続けて{len(boxes)}回押すと、{len(boxes)}つとも手順に入る（{count} 件）')
    check(before == after and pg.evaluate('e=>e.isConnected', first), f'     手順を足しても左の一覧は動かず、要素も作り直さない（{before[:4]} → {after[:4]}、{pg.evaluate("e=>e.isConnected", first)}）')

    # F-3: 遷移の候補から足す。def の操作文は1つ前（遷移元）の手順へ入り、足した手順には遷移先の既定の文が入る
    info = pg.evaluate('''()=>{let m=model31();let e=m.edges.find(e=>e.def?.action&&m.nodes.some(n=>n.id===e.from)&&m.nodes.some(n=>n.id===e.to));
        if(!e)return null;let from=m.nodes.find(n=>n.id===e.from);return {from:from.id,action:e.def.action,to:e.to}}''')
    check(info is not None, 'F-3. 操作文を持つ遷移が見本にある')
    if info:
        # 手順を空にして、遷移元の画面を1つ足す（消した手順が出ていく動きの間も要素が残るので、動きを止めて行う）
        pg.evaluate('motion58.set("off")')
        while pg.evaluate('document.querySelectorAll(".flowBuilderOverlay71 .fbStepCard71").length'):
            pg.evaluate('[...document.querySelector(".flowBuilderOverlay71 .fbStepCard71").querySelectorAll("button")].find(b=>b.textContent.includes("削除")).click()')
        pg.evaluate('id=>{let b=[...document.querySelectorAll(".flowBuilderOverlay71 .fbLeft71 .fbFeatBtn71")];let m=model31(),n=m.nodes.find(n=>n.id===id);b.find(x=>x.title===`${n.target} / ${n.feature} を業務フローへ追加`).click()}', info['from'])
        pg.wait_for_selector('.flowBuilderOverlay71 .fbSuggest71 button')
        pg.locator('.flowBuilderOverlay71 .fbSuggest71 button').first.click()
        vals = pg.evaluate('''()=>[...document.querySelectorAll(".flowBuilderOverlay71 .fbStepCard71")].map(c=>{let i=c.querySelectorAll(".fbStepFields71 input");return {target:i[1].value,feature:i[2].value,action:i[3].value}})''')
        ok = len(vals) == 2 and vals[0]['action'] == info['action'] and vals[1]['action'] == f'{vals[1]["target"]}で「{vals[1]["feature"]}」を実行する'
        check(ok, f'     遷移の操作文「{info["action"]}」は遷移元の手順へ入り、足した手順は遷移先の文になる {vals}')
        check(pg.evaluate('!!document.querySelector(".flowBuilderOverlay71 .fbTimeline71 > .fbSuggest71:last-child")'), 'F-2. 遷移の候補は手順の一覧の末尾に出る')
    pg.evaluate('motion58.set("standard")')
    pg.keyboard.press('Escape')


def main():
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
        pg = b.new_page(viewport={'width': 1440, 'height': 900})
        pg.set_default_timeout(8000)
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.set_content(load_ui(UI / 'index.html').replace('<head>', MEM, 1))
        pg.evaluate((R / 'mock/patch/demo_fixture.js').read_text(encoding='utf-8'))
        check(pg.evaluate('!!(window.preact && window.preactSignals && window.htm && window.ui75?.raw)'), '1. Preact・signals・htm と ui75 が読み込まれる')

        pg.evaluate('()=>{setPage("run")}')
        pg.wait_for_selector('#r73rows [data-k75]')
        # render() の呼び出しを数える（ここより後の差し替えなので、数えるだけで動きは変えない）
        pg.evaluate('()=>{window.__r75=0;const o=render;render=function(...a){window.__r75++;return o.apply(this,a)}}')

        total = pg.evaluate('document.querySelectorAll("#r73rows .r73-row").length')
        name = pg.evaluate('document.querySelector("#r73rows .r73-row:not([aria-current=true]) .r73-name")?.textContent||""')
        word = name
        inp = pg.evaluate_handle('document.getElementById("r73q")')
        pg.click('#r73q')
        pg.keyboard.type(word)
        try:  # 一覧の描き直しは打鍵より少し遅れる
            pg.wait_for_function('document.querySelectorAll("#r73rows .r73-row").length<%d' % total, timeout=3000)
        except Exception:
            pass  # 絞られないままなら下の check が NG にする
        after = pg.evaluate('''()=>({n:document.querySelectorAll("#r73rows .r73-row").length,same:document.getElementById("r73q")===window.__inp,
            focus:document.activeElement?.id,pos:document.getElementById("r73q").selectionStart,value:document.getElementById("r73q").value})''')
        same = pg.evaluate('e=>e===document.getElementById("r73q")', inp)
        check(total >= 2 and after['n'] < total, f'2. 検索で一覧が絞られる（{total} 件 → {after["n"]} 件、「{word}」）')
        check(same and after['focus'] == 'r73q' and after['pos'] == len(word) and after['value'] == word,
              f'   検索欄は同じ要素のまま、フォーカスとカーソル位置も保つ（位置 {after["pos"]}）')
        pg.fill('#r73q', '')
        pg.wait_for_function('document.querySelectorAll("#r73rows .r73-row").length===%d' % total)

        pg.click('.r73-chip[data-r73f="todo"]')
        chip = pg.evaluate('()=>({p:document.querySelector(".r73-chip[data-r73f=todo]").getAttribute("aria-pressed"),r:window.__r75})')
        check(chip['p'] == 'true' and chip['r'] == 0, f'3. 絞り込みの切り替えは render() を呼ばない（呼んだ回数 {chip["r"]}）')
        pg.click('.r73-chip[data-r73f="all"]')

        pg.click('[data-r73menu="ev"]')
        menu = pg.evaluate('()=>({open:!!document.querySelector(".r73-menu"),r:window.__r75})')
        check(menu['open'] and menu['r'] == 0, f'   メニューを開いても render() を呼ばない（呼んだ回数 {menu["r"]}）')
        pg.keyboard.press('Escape')
        check(pg.evaluate('!document.querySelector(".r73-menu")'), '5. Escape でメニューが閉じる')

        pg.evaluate('()=>{document.querySelector("details.r73-pre").open=true;render()}')
        check(pg.evaluate('document.querySelector("details.r73-pre").open'), '4. 前提・テストデータを開いたまま描き直しても閉じない')

        builder(pg)
        check(errors == [], 'JS エラーなし ' + (str(errors[:3]) if errors else ''))
        b.close()
    print('view75', 'OK' if not failures else f'NG {len(failures)} 件')
    sys.exit(1 if failures else 0)


if __name__ == '__main__':
    main()
