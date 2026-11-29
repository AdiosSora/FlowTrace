"""v0.79: 画面遷移図の箱で種別の札・題名・接続点が重ならず、線の説明が読める大きさで箱に被らない。"""
from ft78 import session, goto

MEASURE = '''()=>{
  const R=e=>e.getBoundingClientRect(), hit=(a,b,t)=>a.left<b.right-t&&b.left<a.right-t&&a.top<b.bottom-t&&b.top<a.bottom-t;
  const svg=document.querySelector('.grouped40 svg');
  const all=s=>[...svg.querySelectorAll(s)];
  const titles=all('.nodeTitle79'), chips=all('.nodeChip78'), dots=all('circle.titleInput44,.titleInput44 circle'), pills=all('.ft-trg-bg');
  const boxes=chips.map(c=>c.parentElement.querySelector(':scope>rect'));
  const pairs=(a,b,t)=>a.reduce((n,x)=>n+b.filter(y=>hit(R(x),R(y),t)).length,0);
  return {titles:titles.length,chips:chips.length,dots:dots.length,pills:pills.length,
    chipTitle:pairs(titles,chips,0),dotTitle:pairs(titles,dots,0),pillBox:pairs(pills,boxes,2),
    font:Math.min(...all('.ft-trg-label').map(t=>parseFloat(getComputedStyle(t).fontSize))),
    spill:all('.ft-trg').filter(g=>R(g.querySelector('.ft-trg-label')).right>R(g.querySelector('.ft-trg-bg')).right-2).length};
}'''


def main():
    for width, height in ((1425, 890), (1100, 760), (1920, 1080)):
        with session(width, height, demo=False) as (pg, check):
            pg.evaluate('buildFlowTraceSample()')
            goto(pg, 'assets', 'edges')
            pg.wait_for_selector('.grouped40[data-layout40=ready] svg .ft-trg', timeout=20000)
            pg.wait_for_timeout(800)
            m = pg.evaluate(MEASURE)
            check(min(m['titles'], m['chips'], m['dots'], m['pills']) >= 5, f'{width}: 測る対象がある {m}')
            check(m['chipTitle'] == 0, f'{width}: 種別の札が題名に被らない {m["chipTitle"]}')
            check(m['dotTitle'] == 0, f'{width}: 接続点が題名に被らない {m["dotTitle"]}')
            check(m['font'] >= 15, f'{width}: 線の説明の文字が15px以上 {m["font"]}')
            check(m['spill'] == 0, f'{width}: 線の説明の文字が丸枠に収まる {m["spill"]}')
            check(m['pillBox'] == 0, f'{width}: 線の説明が箱に被らない {m["pillBox"]}')


if __name__ == '__main__':
    main()
