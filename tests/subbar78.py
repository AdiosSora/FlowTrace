"""v0.78 磨き込み: シナリオのバー（#sub）をヘッダーの真下に貼り付け、すき間を無くす。"""
from ft78 import session, goto

READ = '''() => {
  const top = document.querySelector('header.top').getBoundingClientRect();
  const sub = document.getElementById('sub').getBoundingClientRect();
  return { headBottom: top.bottom, subTop: sub.top };
}'''


def main():
    with session() as (pg, check):
        for page in ('design', 'run', 'organize', 'home42'):
            goto(pg, page)
            pg.evaluate('document.body.style.minHeight="4000px"')
            pg.evaluate('window.scrollTo(0, 600)')
            pg.wait_for_timeout(200)
            r = pg.evaluate(READ)
            check(abs(r['subTop'] - r['headBottom']) < 0.5, f'{page}: スクロール後もバーはヘッダーの真下 {r}')
        pg.set_viewport_size({'width': 1000, 'height': 700})
        pg.wait_for_timeout(200)
        r = pg.evaluate(READ)
        check(abs(r['subTop'] - r['headBottom']) < 0.5, f'幅を変えてもすき間がない {r}')


if __name__ == '__main__':
    main()