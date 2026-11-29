"""v0.78 磨き込み: 破棄の確認中は元のフォームを止め、説明の関連付け・Tab の閉じ込め・Esc での戻りを備える。"""
from ft78 import session

OPEN = '''() => {
  window.__saved = 0;
  modal('テスト用', '<label>名前<input name="n" value="a"></label>', '保存', () => { window.__saved += 1; dlg.close(); });
  ux78.arrange();
  const pop = document.createElement('div');
  pop.className = 'candidatePop62';
  pop.innerHTML = '<input class="popIn">';
  dlg.append(pop);
}'''

STATE = '''() => {
  const box = dlg.querySelector('.discard78');
  const active = document.activeElement;
  return {
    inert: [...dlg.querySelector('form').children].filter(c => c !== box).every(c => c.inert),
    named: box && document.getElementById(box.getAttribute('aria-labelledby'))?.textContent,
    inBox: !!box && box.contains(active),
    activeName: active && (active.name || active.className)
  };
}'''


def main():
    with session() as (pg, check):
        pg.evaluate(OPEN)
        pg.fill('#dialogform input[name=n]', 'b')
        pg.keyboard.press('Escape')
        pg.wait_for_timeout(200)
        s = pg.evaluate(STATE)
        check(s['inert'], '確認中は元のフォームが止まる')
        check(bool(s['named']) and '破棄' in s['named'], f'確認に名前が付く {s["named"]}')
        pg.keyboard.press('Control+Enter')
        pg.wait_for_timeout(200)
        check(pg.evaluate('window.__saved') == 0 and pg.evaluate('dlg.open'), '確認中の Ctrl+Enter では保存されない')
        pg.evaluate('dlg.querySelector(".discardGo78").focus()')
        check(pg.evaluate('''() => {
          const ev = new KeyboardEvent('keydown', { key: 'Enter', ctrlKey: true, bubbles: true, cancelable: true });
          dlg.querySelector('.discardGo78').dispatchEvent(ev);
          return ev.defaultPrevented;
        }'''), '破棄ボタンにフォーカスがあっても Ctrl+Enter の既定動作が取り消される')
        check(pg.evaluate('dlg.open') and pg.locator('.discard78').count() == 1, '破棄ボタンで Ctrl+Enter を押しても破棄されない')
        pg.evaluate('dlg.querySelector(".discardKeep78").focus()')
        pg.keyboard.press('Control+s')
        pg.wait_for_timeout(200)
        check(pg.evaluate('window.__saved') == 0 and pg.evaluate('dlg.open'), '確認中の Ctrl+S では保存されない')
        check(pg.evaluate('dlg.querySelector(".candidatePop62").inert'), '確認中はフォーム外の候補検索も止まる')
        for _ in range(5):
            pg.keyboard.press('Tab')
            check(pg.evaluate(STATE)['inBox'], 'Tab で確認の外へ出ない')
        pg.keyboard.press('Shift+Tab')
        check(pg.evaluate(STATE)['inBox'], 'Shift+Tab でも確認の外へ出ない')
        pg.keyboard.press('Escape')
        pg.wait_for_timeout(200)
        check(pg.locator('.discard78').count() == 0 and pg.evaluate('dlg.open'), 'Esc で確認だけが閉じる')
        check(pg.evaluate('document.activeElement.name') == 'n', '元のフォームへフォーカスが戻る')
        check(pg.evaluate('[...dlg.querySelector("form").children].every(c => !c.inert)'), '元のフォームが再び操作できる')
        check(pg.evaluate('!dlg.querySelector(".candidatePop62").inert'), '戻れば候補検索も再び操作できる')
        pg.keyboard.press('Control+Enter')
        pg.wait_for_timeout(200)
        check(pg.evaluate('window.__saved') == 1, '戻れば Ctrl+Enter で保存される')


if __name__ == '__main__':
    main()
