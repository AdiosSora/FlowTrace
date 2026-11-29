"""試験実施の左一覧は、長い題名でも横にあふれず全文を確認できる。"""
from ft78 import session, goto

SNAP = """() => {
    const d = JSON.parse(JSON.stringify(D));
    delete d.resume25;
    if (d.project42) delete d.project42.resume;
    return JSON.stringify(d);
}"""


def main():
    with session(width=1425, height=890) as (pg, check):
        pg.evaluate('buildFlowTraceSample()')
        goto(pg, 'run')
        for long_title in (False, True):
            if long_title:
                pg.evaluate("""() => {
                    ordered()[5].c.action = '長い題名の確認：' + '観察メモの表に残した花の色と開花日の並びを読み返して確かめる'.repeat(4) + 'VeryLongIdentifier'.repeat(8);
                    render();
                }""")
            # 再表示後を基準にして、表示・選択でデータが変わらないことも調べる。
            goto(pg, 'run')
            before = pg.evaluate(SNAP)
            label = '長い題名' if long_title else '既存の題名'
            for width in (1425, 880):
                pg.set_viewport_size({'width': width, 'height': 890})
                pg.locator('.r73-row').nth(5).click()
                pg.wait_for_timeout(300)
                sizes = pg.evaluate("""() => [...document.querySelectorAll('.r73-list,.r73-rows,.r73-row')].map(e => ({
                    name: e.className, scroll: e.scrollWidth, client: e.clientWidth
                }))""")
                check(all(s['scroll'] <= s['client'] for s in sizes), f'{width}px・{label}: 左一覧と各行が横にあふれない {sizes}')
                name = pg.locator('.r73-row').nth(5).locator('.r73-name')
                check(name.get_attribute('title') == name.inner_text() and bool(name.inner_text()), f'{width}px・{label}: S1-06 の全文を title で確認できる')
                visible = name.evaluate('''e => {
                    const r = e.getBoundingClientRect(), row = e.closest('.r73-row').getBoundingClientRect();
                    return {inside:r.left >= row.left && r.right <= row.right,
                            height:r.height, line:parseFloat(getComputedStyle(e).lineHeight)};
                }''')
                check(visible['inside'] and visible['height'] > visible['line'], f'{width}px・{label}: S1-06 の題名が枠内で複数行に折り返される {visible}')
            check(pg.evaluate(SNAP) == before, f'{label}: 画面幅と試験の選択で保存データが変わらない')


if __name__ == '__main__':
    main()
