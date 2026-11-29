"""品質確認の遷移・影響のラベル、名称中の区切り文字、CSVと保存データの互換を確認する。"""
import csv
import io

from ft78 import session


SNAPSHOT = '''()=>{let d=clone(D);delete d.resume25;
if(d.project42)delete d.project42.resume;return JSON.stringify(d)}'''


def main():
    with session(width=1425, height=890) as (pg, check):
        pg.evaluate('''()=>{
            // 一覧の最初の遷移の、遷移元の名称を差し替える
            let m=model31(), n=m.nodes.find(x=>x.id===m.edges[0].from), c=m.changes[0];
            n.target='画面 / 名称 ／ <b>そのまま</b>';
            n.feature='機能 / 名称 → 確定';
            c.name='改修 / 名称 ／ 計算方式';
            c.impacts=[{node:n.id,kind:'直接影響',reason:'表示確認'}];
            save();
        }''')
        pg.wait_for_timeout(200)
        before = pg.evaluate(SNAPSHOT)
        pg.evaluate('ux52.showReview("all")')
        pg.locator('#review52 .reviewTitle52').first.wait_for()
        source = pg.locator('.reviewRow54[data-kind="遷移"]').first
        check(source.locator('.reviewLabel52').all_text_contents() == [
            '画面 / 名称 ／ <b>そのまま</b>', '機能 / 名称 → 確定', '開花メモ編集画面'],
            '名称中の /・／・→ は分割せず、画面・機能・遷移先をラベル表示')
        check(source.locator('strong > b').count() == 0, '名称をHTMLとして解釈しない')
        check(source.locator('.reviewArrow52').all_text_contents() == ['→'], '遷移方向を維持')
        for kind in ['影響対象', '影響候補']:
            rows = pg.locator(f'.reviewRow54[data-kind="{kind}"]')
            check(rows.count() > 0 and all(
                row.locator('.reviewLabel52').count() == 3 and
                row.locator('.reviewLabel52').first.text_content() == '改修 / 名称 ／ 計算方式'
                for row in rows.all()), kind + 'は改修・画面・機能をラベル表示')
        check(pg.locator('.reviewRow54[data-kind="業務フロー"] strong').inner_text() ==
              '地点の花を記録してアルバムにまとめる', '業務フロー名を維持')

        for key in ['issues', '未設計', 'diff', 'all']:
            pg.locator(f'[data-filter53="{key}"]').click()
            check(pg.locator('#review52 .reviewTitle52').count() > 0, key + 'でもラベルを表示')
        check(pg.evaluate(SNAPSHOT) == before, '一覧の表示・フィルターで保存データを変更しない')

        # CSV は表示用ラベルを含めず、従来の対象名・列・件数を保つ。
        expected = pg.evaluate('ux52.assess().defs.map(x=>[x.kind,x.name])')
        pg.evaluate('window.csv41=null;dl=(name,data)=>{window.csv41={name,data}}')
        pg.get_by_role('button', name='品質確認CSVを出力', exact=True).click()
        data = pg.evaluate('csv41.data')
        records = list(csv.reader(io.StringIO(data.lstrip('\ufeff'))))
        check(records[0] == ['種別', '対象', '関連操作数', '一致・順序確認数', '必要数', '評価'] and
              [r[:2] for r in records[1:1 + len(expected)]] == expected and
              all(len(r) == 6 for r in records), '品質確認CSVの形式と名称を維持')

        # 長い名称はラベル内とラベル間で折り返し、操作ボタンを押し出さない。
        pg.evaluate('model31().nodes[0].target="長い画面名称 / ".repeat(25);setPage("home42")')
        pg.evaluate('ux52.showReview("all")')
        pg.locator('#review52 .reviewTitle52').first.wait_for()
        for width in [1425, 880]:
            pg.set_viewport_size({'width': width, 'height': 890})
            pg.wait_for_timeout(100)
            check(pg.evaluate('''()=>{
                let row=document.querySelector('.reviewRow54[data-kind="遷移"]'),
                    info=row.querySelector('.reviewInfo54').getBoundingClientRect(),
                    labels=[...row.querySelectorAll('.reviewLabel52')];
                return labels.every(el=>{let b=el.getBoundingClientRect();
                    return b.left>=info.left-1&&b.right<=info.right+1&&
                        getComputedStyle(el).backgroundColor!=='rgba(0, 0, 0, 0)'})&&
                    row.scrollWidth<=row.clientWidth+1&&
                    document.documentElement.scrollWidth<=innerWidth+1;
            }'''), f'幅{width}pxで背景と折り返しを維持し、行が横にはみ出さない')
        pg.evaluate('document.documentElement.dataset.theme62="dark"')
        check(pg.locator('.reviewLabel52').first.evaluate('''el=>{
            let s=getComputedStyle(el);
            let probe=document.createElement('span');probe.style.background='var(--soft)';
            document.body.append(probe);let bg=getComputedStyle(probe).backgroundColor;probe.remove();
            return s.backgroundColor===bg&&s.color!==s.backgroundColor;
        }'''), '暗い配色でも既存の配色に従う')
        pg.evaluate('document.documentElement.dataset.theme62="light"')
        pg.locator('.reviewRow54[data-kind="遷移"]').first.get_by_role(
            'button', name='定義を開く', exact=True).click()
        check(pg.evaluate('page==="assets"&&assetTab31==="edges"'), '定義を開く操作を維持')


if __name__ == '__main__':
    main()
