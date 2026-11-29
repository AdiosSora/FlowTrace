"""v0.79: 定義の画面で戻るボタンが左上にあり、戻るだけの下の帯が無く、戻る・進むの矢印が二重にならない。"""
from ft78 import session, goto

SIZES = ((1425, 890), (1100, 760), (1920, 1080))
TABS = ('nodes', 'edges', 'flows', 'changes', 'db49')

BACK = '''()=>{
  const R=e=>e.getBoundingClientRect(), form=document.querySelector('#assetForm312');
  const exit=form.querySelector('[data-act=assetExit312]'), title=form.querySelector('.assetTitle312'), foot=form.querySelector(':scope>.foot');
  const back=document.querySelector('#navBack34');
  const head=form.querySelector(':scope>.head'), shown=document.querySelector('#ftPageTitle'), brand=document.querySelector('header.top .ft-brand');
  return {inHead:!!exit?.closest('.head'), edge:exit?R(exit).left-R(form).left:999, top:exit?R(exit).top-R(head).top:999,
    formTitleWidth:R(title).width, sameTitle:shown?.textContent.trim()===title.textContent.trim(),
    headerTitle:!!shown&&R(shown).width>1&&R(shown).left>=R(brand).right,
    footHeight:foot?R(foot).height:0, arrows:back.querySelectorAll('svg').length, text:back.textContent.trim()};
}'''


def main():
    for width, height in SIZES:
        with session(width, height, demo=False) as (pg, check):
            pg.evaluate('buildFlowTraceSample()')
            for tab in TABS:
                goto(pg, 'assets', tab)
                pg.wait_for_timeout(900)
                m = pg.evaluate(BACK)
                check(m['inHead'] and m['edge'] <= 24 and 0 <= m['top'] <= 12, f'{width} {tab}: 戻るは見出しの左上 {m}')
                check(m['formTitleWidth'] <= 1 and m['sameTitle'] and m['headerTitle'], f'{width} {tab}: 題名はヘッダーの FlowTrace の右に1つ {m}')
                check(m['footHeight'] == 0, f'{width} {tab}: 戻るだけの下の帯が無い {m["footHeight"]}')
                check(m['arrows'] == 1 and m['text'] == '', f'{width} {tab}: 戻るの矢印は1つ {m["arrows"]} {m["text"]!r}')
            pg.click('#assetForm312 [data-act=assetExit312]')
            pg.wait_for_timeout(500)
            check(pg.evaluate('page') in ('design', 'run'), f'{width}: 左上の戻るで作業画面へ戻る')


if __name__ == '__main__':
    main()
