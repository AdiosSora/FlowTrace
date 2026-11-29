"""v0.78 磨き込み: 左の木の名称変更を、ダイアログではなくその場の入力欄で行う。"""
from ft78 import session, goto

GROUPS = '()=>[...document.querySelectorAll(".treeEntry53")].map(b=>b.textContent.trim())'
SCREENS = '()=>[...document.querySelectorAll(".treeScreen53")].map(b=>b.dataset.tooltip64)'


def main():
    with session() as (pg, check):
        goto(pg, 'assets', 'nodes')
        names = pg.evaluate(GROUPS)
        first = names[0]
        box = pg.locator('.treeEntry53').first.bounding_box()
        x, y = box['x'] + 60, box['y'] + box['height'] / 2
        pg.mouse.click(x, y)
        pg.wait_for_timeout(250)
        pg.mouse.click(x, y, click_count=2)
        pg.wait_for_timeout(250)
        check(pg.locator('.treeRename78').count() == 1, 'ダブルクリックでその場の入力欄が出る')
        check(not pg.evaluate('document.querySelector("#dlg").open'), 'ダイアログは開かない')
        pg.keyboard.press('Escape')
        pg.wait_for_timeout(150)
        check(pg.locator('.treeRename78').count() == 0, 'Esc で入力欄が消える')
        check(pg.evaluate(GROUPS)[0] == first, 'Esc では名前が変わらない')
        pg.locator('.treeEntry53').first.focus()
        pg.keyboard.press('F2')
        check(pg.locator('.treeRename78').count() == 1, 'F2 でも入力欄が出る')
        pg.keyboard.press('Control+A')
        pg.keyboard.type('観察の記録改')
        pg.keyboard.press('Enter')
        pg.wait_for_timeout(400)
        check('観察の記録改' in pg.evaluate(GROUPS), f'Enter で名前が変わる {pg.evaluate(GROUPS)}')
        check(pg.locator('.treeRename78').count() == 0, '確定後に入力欄は残らない')
        check(not pg.evaluate('document.querySelector("#dlg").open'), '確定してもダイアログは開かない')
        pg.locator('.treeExpand53[aria-expanded="false"]').first.click()
        pg.wait_for_timeout(200)
        before = pg.evaluate(SCREENS)
        check(len(before) > 0, '画面の項目が出る')
        pg.locator('.treeScreen53').first.focus()
        pg.keyboard.press('F2')
        pg.keyboard.press('Control+A')
        pg.keyboard.type('新画面名')
        pg.keyboard.press('Enter')
        pg.wait_for_timeout(400)
        after = pg.evaluate(SCREENS)
        check(any('新画面名' in s for s in after), f'画面名も変わる {after}')


if __name__ == '__main__':
    main()