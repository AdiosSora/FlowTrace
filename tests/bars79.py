"""v0.79: 図の操作バーは図の下の帯にあり、図や凡例に重ならず、低い高さで横にはみ出さず、凡例が切れず、操作が全部押せる。"""
from pathlib import Path

from ft78 import session, goto

ROOT = Path(__file__).resolve().parents[1]
SIZES = ((1425, 890), (1100, 760), (1920, 1080))

MEASURE = '''([barSel, viewSel, rows])=>{
  const R=e=>e.getBoundingClientRect();
  const bar=document.querySelector(barSel), view=document.querySelector(viewSel), b=R(bar), v=R(view);
  const items=[...bar.querySelectorAll('button,summary')].filter(e=>!e.closest('.menuBody44,.ts-dropdown')&&R(e).height>0);
  const covered=items.filter(e=>{const r=R(e);const hit=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return !hit||!(e===hit||e.contains(hit))});
  const nameless=items.filter(e=>!(e.getAttribute('aria-label')||e.textContent.trim()||e.title));
  const legend=document.querySelector('.diagramCanvas32>.legend34');
  const shownLegend=legend&&legend.getClientRects().length&&legend.closest('.diagramCanvas32').contains(view)?legend:null;
  return {legendShown:!!shownLegend,over:v.bottom-b.top, height:b.height, spill:bar.scrollWidth-bar.clientWidth, right:b.right-innerWidth,
    items:items.length, tall:items.map(e=>R(e).height).filter(h=>h>32).length,
    covered:covered.map(e=>e.id||e.textContent.trim()), nameless:nameless.length, maxHeight:rows*38+8,
    legendCut:shownLegend?shownLegend.scrollWidth-shownLegend.clientWidth:0,
    legendOver:shownLegend?b.bottom-R(shownLegend).top:0,
    legendBottom:shownLegend?R(shownLegend).bottom-innerHeight:0};
}'''


def verify(pg, check, label, bar, view, rows):
    m = pg.evaluate(MEASURE, [bar, view, rows])
    check(m['over'] <= 1, f'{label}: 操作バーが図に重ならない {m["over"]}')
    check(m['height'] <= m['maxHeight'], f'{label}: 操作バーは{rows}段まで {m["height"]}')
    check(m['spill'] <= 1 and m['right'] <= 0, f'{label}: 横にはみ出さない {m["spill"]} {m["right"]}')
    check(m['items'] >= 4 and m['tall'] == 0, f'{label}: ボタンは高さ32px以下 {m["items"]} {m["tall"]}')
    check(not m['covered'], f'{label}: どのボタンも隠れず押せる {m["covered"]}')
    check(m['nameless'] == 0, f'{label}: どのボタンにも名前がある {m["nameless"]}')
    check(legend_fits(m), f'{label}: 凡例が切れず重ならない {m}')
    return m


def legend_fits(m):
    return m['legendCut'] <= 1 and m['legendOver'] <= 1 and m['legendBottom'] <= 0


def main():
    for width, height in SIZES:
        narrow = width < 1300
        with session(width, height, demo=False) as (pg, check):
            pg.evaluate('buildFlowTraceSample()')
            goto(pg, 'assets', 'edges')
            pg.wait_for_selector('.grouped40[data-layout40=ready] svg', timeout=20000)
            pg.wait_for_timeout(1200)
            m = verify(pg, check, f'{width} 画面遷移図', '.floatingTools54', '.diagramCanvas32>.diagram31', 1)
            check(not m['legendShown'], f'{width} 画面遷移図: 警告が無いときは凡例を出さない')
            # 配線失敗の警告だけは凡例の場所に出る。出たときも切れず、操作バーに重ならないことを確かめる。
            pg.evaluate('''()=>{const w=document.createElement('span');w.className='routeWarn34';
              w.textContent='2件は配線できませんでした。遷移一覧または関連経路探索で確認してください。';
              document.querySelector('.diagramCanvas32>.legend34').append(w)}''')
            pg.wait_for_timeout(600)
            m = pg.evaluate(MEASURE, ['.floatingTools54', '.diagramCanvas32>.diagram31', 1])
            check(m['legendShown'] and legend_fits(m) and m['over'] <= 1 and not m['covered'], f'{width} 画面遷移図: 配線の警告は切れず重ならない {m}')
            pg.evaluate("document.querySelector('.diagramCanvas32>.legend34>.routeWarn34').remove()")
            pg.wait_for_timeout(300)
            mini = pg.evaluate('''()=>{const m=document.querySelector('#mini43'),r=m.getBoundingClientRect();
              return {open:m.open,width:r.width,height:r.height,name:m.querySelector('summary').title}}''')
            check(not mini['open'] and mini['width'] <= 32 and mini['height'] <= 32 and mini['name'], f'{width} 画面遷移図: 閉じたミニマップは小さく名前がある {mini}')
            pg.click('#mini43>summary')
            pg.wait_for_timeout(300)
            check(pg.locator('#mini43 canvas').is_visible(), f'{width} 画面遷移図: ミニマップを開くと全体図が出る')
            pg.click('#mini43>summary')
            for menu in ('.editMenu44', '.connectMenu75', '.graphMenu44', '.assetAction45', '.graphUtility53'):
                summary = pg.locator(f'.floatingTools54 {menu}>summary')
                summary.click()
                pg.wait_for_timeout(250)
                inside = pg.evaluate('''s=>{const m=[...document.querySelector(s).children].find(c=>c.tagName!=='SUMMARY');
                  const r=m.getBoundingClientRect();return r.height>0&&r.top>=0&&r.left>=0&&r.right<=innerWidth+1&&r.bottom<=innerHeight+1}''', f'.floatingTools54 {menu}')
                check(inside, f'{width} 画面遷移図: {menu} のメニューが画面内に開く')
                summary.click()
                pg.wait_for_timeout(200)
            goto(pg, 'assets', 'flows')
            pg.wait_for_timeout(1500)
            verify(pg, check, f'{width} 業務遷移図', '.flowTools44', '#lane31', 2 if narrow else 1)
            goto(pg, 'assets', 'db49')
            pg.wait_for_timeout(600)
            pg.locator('#dbEr49 input[type=file]').set_input_files(str(ROOT / 'samples' / 'sample.a5er'))
            pg.locator('.erCanvas49 [data-er49]').first.wait_for()
            pg.wait_for_timeout(1200)
            verify(pg, check, f'{width} ER図', '.erTools57', '.erCanvas49', 1)


if __name__ == '__main__':
    main()
