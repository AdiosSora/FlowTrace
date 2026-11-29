"""v0.78 磨き込み: 機能行の「…」メニューは、点の絵と文字の「⋯」が重なって二つに見えていたので、一つにする。"""
from ft78 import session, goto


def main():
    with session() as (pg, check):
        goto(pg, 'assets', 'nodes')
        pg.locator('.treeEntry53').first.click()
        pg.wait_for_timeout(400)
        pg.locator('.treeScreen53').first.click()
        pg.wait_for_timeout(500)
        summary = pg.locator('.definitionDetail53 .hierRow48 .menu53 > summary').first
        check(summary.count() == 1, '機能行に「…」メニューがある')
        icons = summary.evaluate('s=>[...s.querySelectorAll("svg")].filter(v=>getComputedStyle(v).display!=="none").length')
        check(icons == 0, f'点の絵は表示されない {icons}')
        text = summary.evaluate('s=>s.textContent.trim()')
        check(text.count('⋯') == 1, f'文字の「⋯」が一つだけ {text!r}')
        check(summary.get_attribute('aria-label') == '機能の追加操作', '読み上げ名は残っている')


if __name__ == '__main__':
    main()