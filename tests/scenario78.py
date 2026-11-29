"""v0.78 磨き込み: 戻る・進むの右のシナリオ名を、文字の幅に合わせ、狭いときは省き、全文を載せる。"""
from ft78 import session, goto

READ = '''() => {
  const s = document.getElementById('scenario');
  const r = s.getBoundingClientRect();
  const left = s.parentElement.getBoundingClientRect();
  const c = document.createElement('canvas').getContext('2d');
  const cs = getComputedStyle(s);
  c.font = cs.fontStyle + ' ' + cs.fontWeight + ' ' + cs.fontSize + ' ' + cs.fontFamily;
  return { w: r.width, right: r.right, leftRight: left.right, title: s.title,
           text: s.selectedOptions[0].textContent.trim(), textW: c.measureText(s.selectedOptions[0].textContent.trim()).width,
           ov: cs.textOverflow };
}'''


def main():
    with session() as (pg, check):
        goto(pg, 'design')
        pg.set_viewport_size({'width': 1400, 'height': 700})
        pg.wait_for_timeout(300)
        a = pg.evaluate(READ)
        check(a['title'] == a['text'] and a['title'], f'マウスを載せると全文が出る {a["title"]}')
        check(a['w'] >= min(a['textW'] + 20, 420), f'広いときは文字が切れない {a["w"]} / {a["textW"]}')
        check(a['w'] <= 421, f'広がりすぎない {a["w"]}')
        pg.evaluate("""() => { const s = document.getElementById('scenario');
          s.selectedOptions[0].textContent = 'No.1　とても長いシナリオ名とても長いシナリオ名とても長いシナリオ名とても長いシナリオ名とても長い'; }""")
        pg.set_viewport_size({'width': 720, 'height': 700})
        pg.wait_for_timeout(400)
        b = pg.evaluate(READ)
        check(b['right'] <= b['leftRight'] + 1, f'狭くても枠からはみ出さない {b["right"]} / {b["leftRight"]}')
        check(b['ov'] == 'ellipsis', f'狭いときは「…」で省く {b["ov"]}')
        check(b['title'] == b['text'], '省かれても全文が title に入る')


if __name__ == '__main__':
    main()