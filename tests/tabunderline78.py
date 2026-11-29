"""v0.78 段階1: 上のタブの下線は、今開いているタブだけに付く。

試験サマリーを開いたあと、「設計・品質確認」に下線が残る不具合の回帰試験。
原因は、他のタブを押したときに「設計・品質確認」の aria-pressed を false に戻していなかったこと。
"""
from pathlib import Path
import shutil
import sys
from playwright.sync_api import sync_playwright
from ui_source import load_ui

R = Path(__file__).resolve().parents[1]
UI = R / 'src/TestEvidenceStudio/ui'
HEAD = ('<head><script>const mem75=new Map();Object.defineProperty(window,"localStorage",{value:{getItem:k=>mem75.has(k)?mem75.get(k):null,'
        'setItem:(k,v)=>mem75.set(k,String(v)),removeItem:k=>mem75.delete(k)}});</script>')
UNDERLINE = 'el=>getComputedStyle(el).boxShadow!=="none"'
TABS = ['試験サマリー', 'シナリオの流れ', '設計・品質確認']
failures = []


def check(cond, what):
    print(('OK  ' if cond else 'NG  ') + what, flush=True)
    if not cond:
        failures.append(what)


def tab(pg, name):
    return pg.locator('#summaryTabs48').get_by_role('button', name=name, exact=True)


def underlined(pg):
    return [n for n in TABS if tab(pg, n).evaluate(UNDERLINE)]


def main():
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
        pg = b.new_page(viewport={'width': 1440, 'height': 900})
        pg.set_default_timeout(8000)
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.set_content(load_ui(UI / 'index.html').replace('<head>', HEAD, 1))
        pg.evaluate((R / 'mock/patch/demo_fixture.js').read_text(encoding='utf-8'))
        pg.evaluate('setPage("summary")')
        pg.wait_for_timeout(300)
        for name in TABS:
            tab(pg, name).click()
            pg.wait_for_timeout(300)
            check(underlined(pg) == [name], f'{name} を開くと下線はそのタブだけ（{underlined(pg)}）')
        tab(pg, '試験サマリー').click()
        pg.wait_for_timeout(300)
        check(underlined(pg) == ['試験サマリー'], f'設計・品質確認から試験サマリーへ戻っても下線は1つ（{underlined(pg)}）')
        check(not errors, f'JS エラーなし {errors}')
        b.close()
    if failures:
        print(f'\n失敗 {len(failures)} 件')
        sys.exit(1)
    print('\nすべて成功')


if __name__ == '__main__':
    main()
