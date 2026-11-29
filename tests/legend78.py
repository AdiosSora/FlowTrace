"""v0.78 磨き込み: 改修影響範囲の図に凡例を常に出し、色の付いた所に説明を付ける。"""
from ft78 import session, goto


def main():
    with session() as (pg, check):
        goto(pg, 'assets', 'edges')
        pg.wait_for_timeout(300)
        check(pg.locator('.impactLegend78').count() == 0, '影響表示でないときは凡例を出さない')
        has = pg.evaluate("()=>model31().changes.length")
        check(has > 0, f'試験用の改修がある {has}')
        pg.evaluate("()=>{document.querySelector('.graphMenu44').open=true}")
        pg.select_option('#graphMode43', 'impact')
        pg.wait_for_timeout(400)
        check(pg.locator('.impactLegend78').count() == 1, '影響表示で凡例が出る')
        text = pg.locator('.impactLegend78').inner_text()
        check('今回の改修で変わる所' in text and '黄＝間接影響' in text, f'凡例の文言 {text}')
        box = pg.locator('.impactLegendBody78').bounding_box()
        check(box is not None and box['width'] > 100, '凡例は見える')
        tips = pg.evaluate("()=>[...document.querySelectorAll('.diagram31 g[data-impact43] > title.impactTip78')].map(t=>t.textContent)")
        marked = pg.evaluate("()=>document.querySelectorAll('.diagram31 g[data-impact43]').length")
        check(marked > 0 and len(tips) == marked, f'色の付いた所すべてに説明がある {len(tips)}/{marked}')
        check(all('今回の改修で変わる所' in t for t in tips), '説明の文言')
        pg.select_option('#graphMode43', 'all')
        pg.wait_for_timeout(400)
        check(pg.locator('.impactLegend78').count() == 0, '全体表示に戻すと凡例は消える')
        check(pg.locator('title.impactTip78').count() == 0, '説明も消える')


if __name__ == '__main__':
    main()