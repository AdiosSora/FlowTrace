"""v0.78 磨き込み: 業務遷移図の何もない所をドラッグすると横に動き、部品や操作の上では動かさない。"""
from ft78 import session, goto


def main():
    with session(width=900, height=700) as (pg, check):
        goto(pg, 'assets', 'flows')
        pg.evaluate('flow75.set({across:true})')
        pg.wait_for_timeout(500)
        scroll = pg.locator('.laneScroll31')
        check(scroll.evaluate('s=>s.scrollWidth>s.clientWidth'), '図が横にあふれている')
        check(scroll.evaluate('s=>getComputedStyle(s).cursor') == 'grab', '何もない所の指は掴む形')
        empty = pg.locator('.laneEmpty31').first
        box = empty.bounding_box()
        x, y = box['x'] + box['width'] / 2, box['y'] + box['height'] / 2
        pg.mouse.move(x, y)
        pg.mouse.down()
        pg.mouse.move(x - 120, y, steps=6)
        during = scroll.evaluate('s=>[s.scrollLeft,s.classList.contains("panning78")]')
        pg.mouse.up()
        check(during[0] >= 100, f'左へ引くと右へ動く {during}')
        check(during[1], '動かしている間は掴んだ形')
        check(not scroll.evaluate('s=>s.classList.contains("panning78")'), '離すと戻る')
        before = scroll.evaluate('s=>s.scrollLeft')
        card = pg.locator('.lanes31>.screenVisit40').first.bounding_box()
        pg.mouse.move(card['x'] + 20, card['y'] + 20)
        pg.mouse.down()
        pg.mouse.move(card['x'] + 20 - 100, card['y'] + 20, steps=6)
        pg.mouse.up()
        check(scroll.evaluate('s=>s.scrollLeft') == before, '部品の上からの操作では動かさない')
        pg.evaluate('document.querySelector(".laneScroll31").scrollLeft=0')
        btn = pg.locator('.flow75Bar button').first.bounding_box()
        pg.mouse.move(btn['x'] + 5, btn['y'] + 5)
        pg.mouse.down()
        pg.mouse.move(btn['x'] - 100, btn['y'] + 5, steps=6)
        pg.mouse.up()
        check(scroll.evaluate('s=>s.scrollLeft') == 0, '操作の上からは動かさない')


if __name__ == '__main__':
    main()