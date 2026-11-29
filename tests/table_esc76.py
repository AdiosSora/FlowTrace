from ft78 import session

OPEN = '''() => {
  if (dlg.open) dlg.close();
  setPage('design');
  const q = ordered()[0];
  q.c.steps23 = null;
  render();
  $('tableButton41').click();
}'''


def field(pg):
    return pg.locator('#tableBody41 tr').first.locator('textarea').first


def main():
    with session() as (pg, check):
        pg.evaluate(OPEN)
        before = pg.evaluate('ordered()[0].c.action')
        field(pg).click()
        pg.keyboard.type('追記')
        pg.keyboard.press('Escape')
        pg.wait_for_timeout(200)
        check(pg.evaluate('dlg.open') and pg.locator('#discard41').is_visible(), '入力欄で変更したまま Esc を押すと破棄の確認が出る')
        check('追記' in field(pg).input_value() and field(pg).input_value() != before, '確認中も入力した文が残る')
        pg.keyboard.press('Escape')
        pg.wait_for_timeout(200)
        check(pg.evaluate('dlg.open') and not pg.locator('#discard41').is_visible(), '確認中の Esc で編集に戻る')
        check(field(pg).evaluate('f => f === document.activeElement'), '編集に戻ると入力欄へ戻る')
        pg.keyboard.press('Escape')
        pg.wait_for_timeout(500)
        check(pg.evaluate('dlg.open') and pg.locator('#discard41').is_visible(), '続けて Esc を押しても閉じずに確認が出る')
        pg.locator('#discard41 button', has_text='破棄する').click()
        pg.wait_for_timeout(200)
        check(not pg.evaluate('dlg.open') and pg.evaluate('ordered()[0].c.action') == before, '破棄すると閉じて元データは変わらない')

        pg.evaluate(OPEN)
        field(pg).click()
        pg.keyboard.press('Escape')
        pg.wait_for_timeout(200)
        check(not pg.evaluate('dlg.open'), '変更が無ければ入力欄で Esc を押すとそのまま閉じる')

        pg.evaluate(OPEN)
        field(pg).click()
        field(pg).dispatch_event('compositionstart')
        pg.keyboard.press('Escape')
        pg.wait_for_timeout(200)
        check(pg.evaluate('dlg.open') and not pg.locator('#discard41').is_visible(), '変換中の Esc では閉じない')
        field(pg).dispatch_event('compositionend')
        pg.keyboard.press('Escape')
        pg.wait_for_timeout(200)
        check(not pg.evaluate('dlg.open'), '変換が終われば Esc で閉じる')


if __name__ == '__main__':
    main()
