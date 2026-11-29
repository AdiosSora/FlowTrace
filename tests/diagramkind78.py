"""v0.78 磨き込み: 画面遷移図の箱の種類札を、左の木と同じ種類の色にし、アイコンを大きくする。"""
from ft78 import session, goto

LIGHT = {'screen': 'rgb(47, 111, 181)', 'db': 'rgb(46, 138, 87)'}
DARK = {'screen': 'rgb(106, 166, 232)', 'db': 'rgb(98, 194, 140)'}

READ = '''() => {
  const out = {};
  document.querySelectorAll('.diagram31 g[data-kind78]').forEach(g => {
    const kind = g.dataset.kind78;
    if (out[kind]) return;
    const icon = g.querySelector('.nodeIcon78');
    const chip = g.querySelector('.nodeChip78');
    out[kind] = {
      icon: getComputedStyle(icon).color,
      size: parseFloat(icon.getAttribute('height')),
      stroke: getComputedStyle(chip).stroke,
    };
  });
  return out;
}'''


def main():
    for dark, table in ((False, LIGHT), (True, DARK)):
        label = '暗い' if dark else '明るい'
        with session(dark=dark) as (pg, check):
            goto(pg, 'assets', 'edges')
            kinds = pg.evaluate(READ)
            check('screen' in kinds and 'db' in kinds, f'{label}テーマ: 画面と DB の箱に種類が付く {list(kinds)}')
            for kind, color in table.items():
                if kind in kinds:
                    check(kinds[kind]['icon'] == color, f'{label}テーマ: {kind} のアイコンは木と同じ色 {kinds[kind]["icon"]}')
                    check(kinds[kind]['stroke'] == color, f'{label}テーマ: {kind} の札の枠は同じ色')
                    check(kinds[kind]['size'] >= 18, f'{label}テーマ: {kind} のアイコンは図の中で18px（旧11px文字の約1.6倍） {kinds[kind]["size"]}')
            texts = pg.evaluate('()=>[...document.querySelectorAll(".diagram31 .nodeChipText78")].map(t=>t.textContent)')
            check('画面' in texts and 'DB' in texts, f'札の文字は残っている {texts}')


if __name__ == '__main__':
    main()