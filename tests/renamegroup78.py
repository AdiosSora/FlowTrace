"""v0.78 磨き込み: 名称変更の対象を、グループも含めて識別する（別グループの同名画面へ編集欄が移らない）。"""
from ft78 import session

BUILD = '''(order) => {
  document.querySelector('.definitionTree53')?.remove();
  const root = document.createElement('div');
  root.className = 'definitionTree53';
  root.style.cssText = 'position:fixed;left:0;top:0;z-index:9999;background:#fff';
  order.forEach(g => {
    const row = document.createElement('div');
    row.className = 'treeGroup53';
    row.innerHTML = '<button type="button" class="treeEntry53" data-tooltip64="グループ：' + g + '（1対象）">' + g + '</button>';
    const s = document.createElement('button');
    s.type = 'button';
    s.className = 'treeScreen53';
    s.dataset.tooltip64 = '画面 / 共通画面';
    s.textContent = '共通画面';
    root.append(row, s);
  });
  document.body.append(root);
}'''

KEEP = '''() => window.addEventListener('blur', e => {
  if (e.target.classList?.contains('treeRename78')) e.stopImmediatePropagation();
}, true)'''

OWNER = '''() => {
  const input = document.querySelector('.treeRename78');
  let row = input && input.previousElementSibling;
  while (row && !row.classList.contains('treeGroup53')) row = row.previousElementSibling;
  return row ? row.querySelector('.treeEntry53').textContent : null;
}'''


def main():
    with session() as (pg, check):
        pg.evaluate(BUILD, ['A', 'B'])
        pg.evaluate(KEEP)
        pg.locator('.treeScreen53').nth(1).focus()
        pg.keyboard.press('F2')
        check(pg.evaluate(OWNER) == 'B', '2 番目のグループの画面で入力欄が出る')
        pg.evaluate(BUILD, ['A', 'B'])
        pg.wait_for_timeout(300)
        check(pg.locator('.treeRename78').count() == 1, '描き直し後も入力欄が残る')
        check(pg.evaluate(OWNER) == 'B', f'同名の画面でも編集中のグループの画面に戻る {pg.evaluate(OWNER)}')
        pg.evaluate(BUILD, ['A', 'C'])
        pg.wait_for_timeout(300)
        check(pg.locator('.treeRename78').count() == 0, '対象が消えたら別グループへ移らず終了する')


if __name__ == '__main__':
    main()
