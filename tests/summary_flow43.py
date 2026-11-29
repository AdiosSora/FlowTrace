"""シナリオの流れには集計を重ねず、試験サマリーへ戻すと集計を表示する。"""
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from ui_source import load_ui

R = Path(__file__).resolve().parents[1]
HEAD = ('<head><script>const mem43=new Map();Object.defineProperty(window,"localStorage",{value:{'
        'getItem:k=>mem43.get(k)||null,setItem:(k,v)=>mem43.set(k,String(v)),'
        'removeItem:k=>mem43.delete(k)}});</script>')


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            pg = browser.new_page(viewport={'width': 1425, 'height': 890})
            errors = []
            pg.on('pageerror', lambda e: errors.append(str(e)))
            pg.set_content(load_ui(R / 'src/TestEvidenceStudio/ui/index.html').replace('<head>', HEAD, 1))
            pg.evaluate((R / 'mock/patch/demo_fixture.js').read_text(encoding='utf-8'))
            pg.evaluate('''()=>{const e=flat(S())[0].c.expected;
                Object.assign(e[0],{result:'OK',at:new Date(2026,10,28,10).toISOString()});
                const other=structuredClone(S());other.id='summary43-other';other.no=2;
                for(const q of flat(other))q.c.id+='-other';D.scenarios.push(other)}''')
            pg.evaluate('setPage("summary")')
            tabs = pg.locator('#summaryTabs48')
            chart = pg.locator('.chart75')
            issues = pg.locator('details').filter(has=pg.locator('.issues23'))
            progress = pg.locator('#main .progress25')
            flow = pg.locator('section.panel:has(.tabs)')
            for judged in [True, False]:
                if not judged:
                    pg.evaluate('''()=>{for(const s of D.scenarios)for(const q of flat(s))
                        for(const e of q.c.expected){delete e.result;delete e.at}render()}''')
                tabs.get_by_role('button', name='試験サマリー', exact=True).click()
                expect(chart).to_be_visible()
                expect(issues).to_be_visible()
                expect(progress).to_be_visible()
                if not judged:
                    expect(chart.locator('.chart75Empty')).to_be_visible()
                before = pg.evaluate('JSON.stringify(D)')
                for scope in [False, True]:
                    tabs.get_by_role('button', name='シナリオの流れ', exact=True).click()
                    expect(chart).to_be_hidden()
                    expect(issues).to_be_hidden()
                    expect(progress).to_be_hidden()
                    expect(flow).to_be_visible()
                    for name in ['実際の画面遷移', 'シナリオの流れ']:
                        flow.get_by_role('button', name=name, exact=True).click()
                        expect(flow.locator('.pad.stack')).to_be_visible()
                        expect(chart).to_be_hidden()
                        expect(issues).to_be_hidden()
                    pg.locator('#allScope').set_checked(scope)
                    expect(chart).to_be_hidden()
                    expect(issues).to_be_hidden()
                    tabs.get_by_role('button', name='設計・品質確認', exact=True).click()
                    expect(pg.locator('#review52')).to_be_visible()
                    expect(flow).to_be_hidden()
                    tabs.get_by_role('button', name='試験サマリー', exact=True).click()
                    expect(chart).to_be_visible()
                    expect(issues).to_be_visible()
                    expect(progress).to_be_visible()
                    if judged:
                        total = pg.evaluate('(all?D.scenarios:[S()]).flatMap(flat).flatMap(q=>q.c.expected).length')
                        assert pg.evaluate('chart75.plot.data[4].at(-1)') == total
                assert pg.evaluate('JSON.stringify(D)') == before
                print(f'PASS 流れと集計を分離・タブ往復・全シナリオ切替・データ保持（判定あり={judged}）')
            issues.locator('[data-act=openRun23]').first.click()
            expect(pg.locator('.run73')).to_be_visible()
            assert not errors, errors
            print('PASS 要確認から実施へ移動・JSエラーなし')
        finally:
            browser.close()


if __name__ == '__main__':
    main()
