"""v0.78 磨き込み: すべてのモーダルを Z 字配置にし、Esc・Ctrl+Enter・入力破棄の確認を備える。"""
from ft78 import session, goto

OPEN = '''() => {
  window.__saved = 0;
  modal('テスト用', '<label>名前<input name="n" value="a"></label>', '保存', () => { window.__saved += 1; dlg.close(); });
  const foot = dlg.querySelector('.foot');
  foot.insertAdjacentHTML('afterbegin', '<button type="button" class="danger" data-act="del78">削除</button>');
  ux78.arrange();
}'''

POS = '''() => {
  const r = el => el.getBoundingClientRect();
  const f = dlg.querySelector('form').getBoundingClientRect();
  const q = s => dlg.querySelector(s);
  const t = q('.head h2'), x = q('.head [data-act=close]');
  const d = q('[data-role78=delete]'), c = q('.foot [data-role78=cancel]'), ok = q('[data-role78=ok]');
  return {
    titleLeft: r(t).left - f.left, closeRight: f.right - r(x).right, closeTop: r(x).top - f.top,
    delLeft: r(d).left - f.left, delBottom: f.bottom - r(d).bottom,
    okRight: f.right - r(ok).right, cancelBeforeOk: r(c).right <= r(ok).left,
    okBg: getComputedStyle(ok).backgroundColor
  };
}'''


def main():
    with session() as (pg, check):
        pg.evaluate(OPEN)
        p = pg.evaluate(POS)
        check(p['titleLeft'] < 40, f'題名は左上 {p["titleLeft"]}')
        check(p['closeRight'] < 40 and p['closeTop'] < 40, f'×は右上 {p["closeRight"]},{p["closeTop"]}')
        check(p['delLeft'] < 40, f'削除は左下 {p["delLeft"]}')
        check(p['okRight'] < 40, f'主操作は右下の端 {p["okRight"]}')
        check(p['cancelBeforeOk'], 'キャンセルは主操作の左')
        check(p['okBg'].startswith('rgb(47, 1') and p['okBg'].endswith('181)'), f'主操作に色が付く {p["okBg"]}')
        pg.keyboard.press('Escape')
        pg.wait_for_timeout(200)
        check(pg.evaluate('dlg.open') is False, '未入力なら Esc ですぐ閉じる')
        pg.evaluate(OPEN)
        pg.fill('#dialogform input[name=n]', 'b')
        pg.keyboard.press('Escape')
        pg.wait_for_timeout(200)
        check(pg.evaluate('dlg.open'), '入力があると Esc では閉じない')
        check(pg.locator('.discard78').count() == 1, '画面内で破棄の確認が出る')
        pg.click('.discardKeep78')
        check(pg.evaluate('dlg.open') and pg.locator('.discard78').count() == 0, '編集に戻れる')
        pg.click('.head [data-act=close]')
        check(pg.locator('.discard78').count() == 1, '×でも確認が出る')
        pg.click('.discardGo78')
        pg.wait_for_timeout(200)
        check(pg.evaluate('dlg.open') is False, '破棄すると閉じる')
        pg.evaluate(OPEN)
        pg.fill('#dialogform input[name=n]', 'c')
        pg.keyboard.press('Control+Enter')
        pg.wait_for_timeout(200)
        check(pg.evaluate('window.__saved') == 1 and pg.evaluate('dlg.open') is False, 'Ctrl+Enter で保存される')


if __name__ == '__main__':
    main()