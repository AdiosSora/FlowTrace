"""v0.78 磨き込み: 下のバーのボタンを約2割低くし、左端の矢印でその場で畳む。"""
from ft78 import session, goto

INFO = '''(sel) => {
  const bar = document.querySelector(sel);
  const r = bar.getBoundingClientRect();
  const first = bar.firstElementChild;
  const vis = [...bar.querySelectorAll('button')].filter(b => b.offsetHeight > 0 && !b.classList.contains('barToggle78'));
  return {
    firstIsToggle: first.classList.contains('barToggle78'),
    toggleLeft: first.getBoundingClientRect().left - r.left,
    barLeft: r.left, barTop: r.top, barH: r.height,
    visible: vis.length,
    heights: vis.map(b => b.offsetHeight),
    fonts: vis.map(b => getComputedStyle(b).fontSize),
    orig: vis.map(b => Number(b.dataset.h78 || 0)),
    folds: vis.filter(b => (b.textContent || '').trim() === '収納').length,
    exp: first.getAttribute('aria-expanded')
  };
}'''


def main():
    with session() as (pg, check):
        for page, tab, sel in (('assets', 'edges', '.floatingTools54'), ('assets', 'flows', '.flowTools44')):
            goto(pg, page, tab)
            pg.wait_for_timeout(300)
            a = pg.evaluate(INFO, sel)
            check(a['firstIsToggle'], f'{tab}: 矢印が先頭にある')
            check(a['toggleLeft'] <= 12, f'{tab}: 矢印はバーの左端 {a["toggleLeft"]}')
            check(a['folds'] == 0, f'{tab}: 旧「収納」ボタンは出ない')
            ratios = [h / o for h, o in zip(a['heights'], a['orig']) if o]
            check(ratios and all(0.75 <= r <= 0.85 for r in ratios), f'{tab}: ボタンの高さは約8割 {ratios[:4]}')
            check(len(set(a['fonts'])) <= 3 and all(float(f[:-2]) >= 11 for f in a['fonts'] if f != '0px'), f'{tab}: 文字の大きさは変えない {set(a["fonts"])}')
            pg.locator(sel + ' .barToggle78').click()
            pg.wait_for_timeout(300)
            b = pg.evaluate(INFO, sel)
            check(b['visible'] == 0, f'{tab}: 畳むと他のボタンが消える {b["visible"]}')
            check(b['exp'] == 'false', f'{tab}: 畳むと矢印の状態が変わる')
            check(abs(b['barLeft'] - a['barLeft']) < 1 and abs(b['barTop'] + b['barH'] - a['barTop'] - a['barH']) < 1, f'{tab}: バーはその場に残る {a["barLeft"]},{a["barTop"]},{a["barH"]} / {b["barLeft"]},{b["barTop"]},{b["barH"]}')
            check(abs(b['toggleLeft'] - a['toggleLeft']) < 1, f'{tab}: 矢印の位置は動かない')
            pg.locator(sel + ' .barToggle78').click()
            pg.wait_for_timeout(300)
            c = pg.evaluate(INFO, sel)
            check(c['visible'] == a['visible'], f'{tab}: 開くと元のボタンが戻る {c["visible"]}/{a["visible"]}')


if __name__ == '__main__':
    main()