"""v0.78 磨き込み: ミニマップの塊を、本体の手順カードと同じ種類の色で塗る。"""
from ft78 import session, goto


def main():
    for dark in (False, True):
        with session(dark=dark) as (pg, check):
            goto(pg, 'assets', 'flows')
            pg.evaluate('flow75.set({map:true})')
            pg.wait_for_timeout(500)
            rows = pg.evaluate('''()=>{
              const cards=[...document.querySelectorAll(".lanes31>.screenVisit40")].map(c=>c.querySelector("[data-kind71]"));
              const tiles=[...document.querySelectorAll(".flow75Map i")];
              return tiles.map((t,i)=>[t.dataset.kind78||"",getComputedStyle(t).backgroundColor,cards[i]?cards[i].dataset.kind71:"",cards[i]?getComputedStyle(cards[i]).getPropertyValue("--kindColor71").trim():""]);
            }''')
            label = '暗い' if dark else '明るい'
            check(len(rows) >= 4, f'{label}: 塊が複数ある {len(rows)}')
            check(all(r[0] == r[2] and r[0] for r in rows), f'{label}: 塊の種類が手順カードと同じ {[r[0] for r in rows]}')
            check(len({r[1] for r in rows}) >= 3, f'{label}: 種類ごとに色が違う {len({r[1] for r in rows})}')
            check(all(r[1] != 'rgb(157, 180, 204)' for r in rows), f'{label}: 以前の単色ではない')


if __name__ == '__main__':
    main()