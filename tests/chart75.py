"""v0.75 段階5: 進み具合のグラフ（scripts/chart75.js、uPlot）を確かめる。

確かめること
1. uPlot 1.6.32 が同梱から読み込まれる。
2. 判定が1件もないときは、グラフの代わりに案内を出す。
3. 試験サマリーに「判定の進み具合」が出て、日ごとの合計（判定済み・OK・NG）と確認の総数が正しい。
4. 全シナリオに切り替えると、対象が広がった数で描き直す。
5. 判定を入れて画面を描き直すと、グラフも新しい数になる。
6. 画面幅を変えると、グラフの幅も合う。
7. グラフを出しても、プロジェクトのデータ D は変わらない。JS エラーなし。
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
# 判定をすべて消し、決めた日付で OK・NG を入れ直す（今のシナリオの最初の3つの確認を、3日に分けて入れる）
CLEAR = """()=>{for(const s of D.scenarios)for(const q of flat(s))for(const e of q.c.expected){delete e.result;delete e.at}}"""
SETUP = """()=>{const e=flat(S()).flatMap(q=>q.c.expected);
  const at=(d,h)=>new Date(2026,10,d,h).toISOString();
  Object.assign(e[0],{result:'OK',at:at(20,10)});Object.assign(e[1],{result:'NG',at:at(20,15)});Object.assign(e[2],{result:'OK',at:at(22,9)});
  if(e[3])Object.assign(e[3],{result:'OK',at:at(25,11)});
  // 全シナリオの確かめのため、今のシナリオを写したものを足す（判定は1件だけ入れる）
  if(D.scenarios.length<2){const c=structuredClone(S());c.id='chart75-s2';c.name='比較用';for(const q of flat(c))for(const x of q.c.expected){delete x.result;delete x.at}D.scenarios.push(c)}
  const other=D.scenarios.find(s=>s!==S());if(other){const o=flat(other).flatMap(q=>q.c.expected);if(o[0])Object.assign(o[0],{result:'NG',at:at(21,9)})}
  return {here:e.length,all:D.scenarios.flatMap(flat).flatMap(q=>q.c.expected).length,other:!!other}}"""

failures = []


def check(cond, what):
    print(('OK  ' if cond else 'NG  ') + what, flush=True)
    if not cond:
        failures.append(what)


def plot_data(pg):
    return pg.evaluate('chart75.plot ? chart75.plot.data.map(a=>[...a]) : null')


def main():
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
        pg = b.new_page(viewport={'width': 1440, 'height': 900})
        pg.set_default_timeout(8000)
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.set_content(load_ui(UI / 'index.html').replace('<head>', HEAD, 1))
        pg.evaluate((R / 'mock/patch/demo_fixture.js').read_text(encoding='utf-8'))
        check(pg.evaluate('typeof uPlot==="function" && /v1\\.6\\.32/.test(document.documentElement.innerHTML)'), '1. uPlot 1.6.32 が同梱から読み込まれる')

        # 2. 判定なし
        pg.evaluate(CLEAR)
        pg.evaluate('setPage("summary")')
        pg.wait_for_timeout(300)
        check(pg.locator('.chart75 .chart75Empty').is_visible() and pg.locator('.chart75 .uplot').count() == 0, '2. 判定がないときは案内を出す')

        # 3. 日ごとの合計
        n = pg.evaluate(SETUP)
        pg.evaluate('setPage("summary")')
        pg.wait_for_timeout(300)
        pg.evaluate('setPage("summary")')
        pg.wait_for_timeout(300)
        before = pg.evaluate('JSON.stringify(D)')
        check(pg.locator('.chart75').is_visible() and pg.locator('.chart75 h2').inner_text() == '判定の進み具合' and pg.locator('.chart75 .uplot canvas').count() >= 1, '3. 試験サマリーにグラフが出る')
        d = plot_data(pg)
        days = [pg.evaluate(f'(()=>{{const t=new Date({x}*1000);return t.getMonth()+1+"/"+t.getDate()}})()') for x in d[0]]
        check(days == ['11/20', '11/22', '11/25'][:len(d[0])] and d[1] == [2, 3, 4][:len(d[0])], f'3. 日ごとの判定済みの合計（{days} {d[1]}）')
        check(d[2] == [1, 2, 3] and d[3] == [1, 1, 1] and set(d[4]) == {n['here']}, f'3. OK・NG の合計と確認の総数（{d[2]} {d[3]} {set(d[4])}）')
        check('4/' + str(n['here']) in pg.locator('.chart75Sum').inner_text(), f'3. 合計を文でも出す（{pg.locator(".chart75Sum").inner_text()}）')
        if OUT:
            pg.locator('.chart75').screenshot(path=str(OUT / 'chart75.png'))

        # 4. 全シナリオ
        if n['other']:
            pg.evaluate('all=true;render()')  # 品質状況の表示では見出しの切り替えが隠れるので、画面の変数で切り替える
            pg.wait_for_timeout(400)
            d = plot_data(pg)
            check(len(d[0]) == 4 and d[1] == [2, 3, 4, 5] and set(d[4]) == {n['all']}, f'4. 全シナリオでは対象が広がる（{d[1]} {set(d[4])}）')
            pg.evaluate('all=false;render()')
            pg.wait_for_timeout(400)
        else:
            check(True, '4. （シナリオが1つなので省略）')

        # 7. D は変わらない（全シナリオの切り替えは画面の設定）
        check(pg.evaluate('JSON.stringify(D)') == before, '7. グラフを出しても D は変わらない')

        # 5. 判定を足す
        pg.evaluate("()=>{const e=flat(S()).flatMap(q=>q.c.expected).find(e=>!e.result);Object.assign(e,{result:'NG',at:new Date(2026,10,25,16).toISOString()});render()}")
        pg.wait_for_timeout(300)
        d = plot_data(pg)
        check(d[1][-1] == 5 and d[3][-1] == 2, f'5. 判定を足すとグラフも新しい数になる（{d[1]} {d[3]}）')

        # 6. 幅
        w1 = pg.evaluate('chart75.plot.width')
        pg.set_viewport_size({'width': 1000, 'height': 900})
        pg.wait_for_timeout(500)
        w2 = pg.evaluate('chart75.plot.width')
        box = pg.evaluate('document.querySelector(".chart75Plot").clientWidth')
        check(w2 < w1 and abs(w2 - box) <= 2, f'6. 画面幅に合わせる（{w1} → {w2}、枠 {box}）')

        check(not errors, f'7. JS エラーなし {errors}')
        b.close()
    if failures:
        print(f'\n失敗 {len(failures)} 件')
        sys.exit(1)
    print('\nすべて成功')


if __name__ == '__main__':
    main()
