"""v0.78 磨き込み: 左の木の画面・DB・バッチ・外部のアイコンを種類の色で塗り、形は変えない。"""
from ft78 import session, goto

LIGHT = {'screen': 'rgb(47, 111, 181)', 'db': 'rgb(46, 138, 87)', 'batch': 'rgb(192, 113, 26)', 'api': 'rgb(123, 85, 184)'}
DARK = {'screen': 'rgb(106, 166, 232)', 'db': 'rgb(98, 194, 140)', 'batch': 'rgb(235, 161, 85)', 'api': 'rgb(179, 148, 234)'}

COLORS = '''() => {
  const out = {};
  document.querySelectorAll('.treeScreen53').forEach(b => {
    const kind = b.getAttribute('data-icon63');
    const svg = b.querySelector('svg');
    if (svg && !out[kind]) out[kind] = getComputedStyle(svg).color;
  });
  return out;
}'''

def open_all_groups(pg):
    for _ in range(8):
        closed = pg.locator('.treeExpand53[aria-expanded="false"]')
        if closed.count() == 0:
            break
        closed.first.click()
        pg.wait_for_timeout(150)

def main():
    for dark, table in ((False, LIGHT), (True, DARK)):
        with session(dark=dark) as (pg, check):
            goto(pg, 'assets', 'nodes')
            open_all_groups(pg)
            colors = pg.evaluate(COLORS)
            label = '暗い' if dark else '明るい'
            check(len(colors) >= 2, f'{label}テーマ: 木に種類の違う項目が2種類以上ある {list(colors)}')
            for kind, color in colors.items():
                if kind in table:
                    check(color == table[kind], f'{label}テーマ: {kind} のアイコンは種類の色 {color}')
            shapes = pg.evaluate('()=>[...document.querySelectorAll(".treeScreen53 svg")].map(s=>s.innerHTML.length>0)')
            check(all(shapes) and len(shapes) > 0, 'アイコンの形（SVG の中身）は残っている')


if __name__ == '__main__':
    main()
