"""v0.78 磨き込み: 品質管理の工程ボタンは、見せる内容（未実施と NG）を名前にし、説明を添える。"""
from ft78 import session


def main():
    with session() as (pg, check):
        s = pg.locator('#ftSteps .ft-step[data-page="summary"]')
        check(s.count() == 1, '品質管理の工程ボタンがある')
        label = s.locator('.ft-label').inner_text()
        check(label == '未実施・NG', f'名前は見せる内容 {label}')
        check('未実施と NG' in s.get_attribute('title'), f'説明が添えられる {s.get_attribute("title")}')
        check(pg.evaluate('()=>[...document.querySelectorAll("#ftSteps .ft-step")].every(b=>b.getBoundingClientRect().right<=document.querySelector("#ftSteps").getBoundingClientRect().right+1)'), '名前が長くなっても工程の帯に収まる')


if __name__ == '__main__':
    main()
