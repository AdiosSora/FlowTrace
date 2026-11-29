"""v0.78 磨き込み: ホームの未設計・NG・証跡不足の数字を大きくし、0 でないものだけ色を付ける。"""
from ft78 import session, goto


def style(pg, selector, prop):
    return pg.locator(selector).first.evaluate(f'el=>getComputedStyle(el).{prop}')


def main():
    with session() as (pg, check):
        goto(pg, 'home42')
        metrics = pg.locator('.homeMetric53')
        check(metrics.count() == 3, '集計の枠が3つある')
        sizes = pg.locator('.homeMetric53 strong').evaluate_all('els=>els.map(e=>parseFloat(getComputedStyle(e).fontSize))')
        check(all(s >= 36 for s in sizes), f'数字は36px以上 {sizes}')
        heads = pg.locator('.homeMetric53 small').evaluate_all('els=>els.map(e=>parseFloat(getComputedStyle(e).fontSize))')
        check(all(h >= 15 for h in heads), f'見出しは15px以上 {heads}')
        states = pg.locator('.homeMetric53').evaluate_all('els=>els.map(e=>[e.dataset.kind78,e.dataset.state78])')
        check(states[0] == ['design', 'on'], f'未設計は5件で色が付く {states}')
        check(states[1] == ['ng', 'zero'], f'NG は0件で色が付かない {states}')
        colors = pg.locator('.homeMetric53 strong').evaluate_all('els=>els.map(e=>getComputedStyle(e).color)')
        check(colors[0] != colors[1], f'0 でない数字だけ色が違う {colors}')
        pg.evaluate('document.querySelectorAll(".homeMetric53")[1].querySelector("strong").textContent="3";ux78.queue()')
        pg.wait_for_timeout(200)
        states = pg.locator('.homeMetric53').evaluate_all('els=>els.map(e=>[e.dataset.kind78,e.dataset.state78])')
        check(states[1] == ['ng', 'on'], f'NG が増えると色が付く {states}')
        ng = pg.locator('.homeMetric53 strong').nth(1).evaluate('el=>getComputedStyle(el).color')
        check(ng == 'rgb(180, 35, 50)', f'NG の色は赤 {ng}')


if __name__ == '__main__':
    main()
