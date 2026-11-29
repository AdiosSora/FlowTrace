from ft78 import session

OPEN = '''() => {
  setPage('design');
  const q = ordered()[0];
  q.c.steps23 = null;
  render();
  $('tableButton41').click();
}'''


def main():
    with session() as (pg, check):
        pg.evaluate(OPEN)
        field = pg.locator('#tableBody41 tr').first.locator('textarea').first
        field.fill('変更テスト')
        field.press('Tab')
        pg.keyboard.press('Escape')
        pg.wait_for_timeout(200)
        check(pg.locator('#discard41').is_visible() and pg.locator('.discard78').count() == 0, 'Esc で確認が 1 つだけ出る')
        pg.keyboard.press('Escape')
        pg.wait_for_timeout(200)
        check(pg.evaluate('dlg.open') and not pg.locator('#discard41').is_visible() and pg.locator('.discard78').count() == 0,
              '確認中の Esc で編集に戻る')
        pg.locator('[data-act=close]').first.click()
        pg.wait_for_timeout(200)
        check(pg.locator('#discard41').is_visible() and pg.locator('.discard78').count() == 0, '閉じるボタンでも確認が 1 つだけ出る')
        for combo in ('Control+s', 'Control+Enter'):
            pg.keyboard.press(combo)
            pg.wait_for_timeout(200)
            check(pg.evaluate('dlg.open') and pg.locator('#discard41').is_visible(), f'確認中の {combo} で保存されない')


if __name__ == '__main__':
    main()
