"""v0.78 磨き込み: 試験実施中はタイトルバー全体を朱色にし、左に「試験実施中」と出す。終わると元に戻る。"""
import base64
from ft78 import session, goto

READ = '''() => {
  const t = document.querySelector('header.top');
  const b = t.querySelector('.runBadge78');
  const brand = t.querySelector('.ft-brand').getBoundingClientRect();
  const fill = t.querySelector(':scope > .ft-run-fill'), fs = getComputedStyle(fill), fr = fill.getBoundingClientRect(), tr = t.getBoundingClientRect();
  return { fill: fs.backgroundColor, clip: fs.clipPath, visibility: fs.visibility,
           covers: Math.abs(fr.left - tr.left) < 1.5 && Math.abs(fr.right - tr.right) < 1.5 && Math.abs(fr.top - tr.top) < 1.5 && Math.abs(fr.bottom - tr.bottom) < 1.5,
           bg: getComputedStyle(t).backgroundColor, badge: b ? b.textContent : null,
           badgeLeft: b ? b.getBoundingClientRect().left : -1, brandRight: brand.right,
           badgeCount: t.querySelectorAll('.runBadge78').length, brandColor: getComputedStyle(t.querySelector('.ft-brand')).color };
}'''


def pixels(pg):
    points = pg.evaluate('''() => { const t = document.querySelector('header.top'), r = t.getBoundingClientRect(), y = Math.floor(r.top) + 2, out = [];
      for (let x = Math.ceil(r.left) + 2; x < r.right - 2; x += 8) if (document.elementFromPoint(x, y) === t) out.push([x, y]);
      return out.filter((_, i) => i % Math.max(1, Math.floor(out.length / 6)) === 0); }''')
    out = []
    for x, y in points:
        png = pg.screenshot(clip={'x': x, 'y': y, 'width': 1, 'height': 1})
        out.append(pg.evaluate('''async src => { const img = new Image(); img.src = src; await img.decode();
          const cv = document.createElement('canvas'); cv.width = cv.height = 1; const g = cv.getContext('2d'); g.drawImage(img, 0, 0);
          return `rgb(${[...g.getImageData(0, 0, 1, 1).data].slice(0, 3).join(', ')})`; }''', 'data:image/png;base64,' + base64.b64encode(png).decode()))
    return out

def main():
    for dark, color in ((False, 'rgb(185, 58, 10)'), (True, 'rgb(255, 122, 69)')):
        label = '暗い' if dark else '明るい'
        with session(dark=dark) as (pg, check):
            goto(pg, 'design')
            before = pg.evaluate(READ)
            check(before['badge'] is None, f'{label}: 実施中でなければ表示が無い')
            goto(pg, 'run')
            pg.wait_for_timeout(300)
            r = pg.evaluate(READ)
            check(r['fill'] == color and r['visibility'] == 'visible' and r['clip'].startswith('inset(0px') and '100%' not in r['clip'] and r['covers'],
                  f'{label}: タイトルバー全体が朱色の重ね {r["fill"]} {r["clip"]} {r["visibility"]} {r["covers"]}')
            seen = pixels(pg)
            check(len(seen) >= 3 and set(seen) == {color}, f'{label}: 画面の画素も朱色 {seen}')
            check(r['badge'] and '試験実施中' in r['badge'], f'{label}: 「試験実施中」が出る {r["badge"]}')
            check(r['badgeLeft'] >= r['brandRight'] - 1 and r['badgeLeft'] < 300, f'{label}: 左側に出る {r["badgeLeft"]}')
            check(r['badgeCount'] == 1, f'{label}: 重複しない')
            check(r['brandColor'] == 'rgb(255, 255, 255)', f'{label}: 文字は白 {r["brandColor"]}')
            goto(pg, 'design')
            pg.wait_for_timeout(300)
            after = pg.evaluate(READ)
            check(after['bg'] == before['bg'] and after['badge'] is None and after['visibility'] == 'hidden', f'{label}: 終わると元の色に戻る {after["bg"]} {after["visibility"]}')
            seen = pixels(pg)
            check(len(seen) >= 3 and color not in seen, f'{label}: 終わると画素に朱色が残らない {seen}')
            pg.evaluate('()=>window.scrollTo(0,0)')


if __name__ == '__main__':
    main()