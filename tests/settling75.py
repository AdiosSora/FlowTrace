"""切り替えの残像を長く残して、試験が描画の完了を待つことを確かめる。"""
from playwright.sync_api import TimeoutError
from ft78 import session
from style_compare75 import settled
from ui_source import wait_ui_idle


def main():
    with session() as (pg, check):
        pg.evaluate('''() => {
          const original = Element.prototype.animate;
          Element.prototype.animate = function(frames, options) {
            return original.call(this, frames,
              options?.duration === 220 ? {...options, duration: 1200} : options);
          };
          motion58.set('standard');setPage('assets');assetMenu31('nodes');
        }''')
        wait_ui_idle(pg)
        pg.get_by_role('searchbox', name='定義ツリーを検索').fill('開花メモ編集')
        pg.locator('.treeScreen53').filter(has_text='開花メモ編集画面').click()
        pg.locator('.definitionTabs54').wait_for()
        wait_ui_idle(pg)
        for tab in ('edges', 'cases', 'features'):
            pg.locator(f'[data-tab54={tab}]').click()
            pg.evaluate('() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))')
            if tab == 'cases':
                check(pg.locator('.definitionRelated54').count() == 2,
                      '関連遷移から関連試験へ切り替える途中は、本体と残像の2件がある')
            wait_ui_idle(pg)
            check(pg.locator('.definitionRelated54').count() == 1,
                  f'{tab}: 完了待ちの後は本体だけになる')
            if tab != 'features':
                check(pg.locator('.definitionRelated54').is_visible(), f'{tab}: 関連データが見える')

        # 最初の2枚が同じでも、遅延中の動きは終わっていない。
        pg.set_content('''<style>#content::before {content: "確認"; color: red}</style>
          <div id="content">本体</div><div class="ft-slide-ghost">残像</div>''')
        pg.evaluate('''() => {
          const ghost = document.querySelector('.ft-slide-ghost');
          const a = window.testMotion75 = ghost.animate([{opacity: 1}, {opacity: 0}], {duration: 100, delay: 1200});
          a.playbackRate = 0;
          a.finished.then(() => ghost.remove());
        }''')
        pg.set_default_timeout(200)
        try:
            settled(pg)
        except TimeoutError:
            check(True, '残像が動き始める前の静止中も、完了とは扱わない')
        else:
            check(False, '残像が残っていれば完了待ちはタイムアウトする')
        pg.set_default_timeout(8000)
        pg.evaluate('testMotion75.playbackRate=1;testMotion75.finish();delete window.testMotion75')
        before = settled(pg)
        check(not pg.locator('.ft-slide-ghost').count(), '比較時には残像が消えている')
        pg.evaluate('document.querySelector("#content").style.color = "blue"')
        colored = settled(pg)
        check(before != colored, '本体の計算後スタイルの違いを検出する')
        pg.add_style_tag(content='#content::before {color: green}')
        pseudo = settled(pg)
        check(colored != pseudo, '疑似要素の計算後スタイルの違いを検出する')
        pg.evaluate('document.querySelector("#content").append(document.createElement("span"))')
        added = settled(pg)
        check(set(pseudo) != set(added), '要素が1件増えた違いを検出する')


if __name__ == '__main__':
    main()
