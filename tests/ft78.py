from contextlib import contextmanager
from pathlib import Path
import shutil
import sys
from playwright.sync_api import sync_playwright
from ui_source import load_ui

R = Path(__file__).resolve().parents[1]
UI = R / 'src/TestEvidenceStudio/ui'
HEAD = ('<head><script>const mem75=new Map();Object.defineProperty(window,"localStorage",{value:{getItem:k=>mem75.has(k)?mem75.get(k):null,'
        'setItem:(k,v)=>mem75.set(k,String(v)),removeItem:k=>mem75.delete(k)}});</script>')


class Checker:
    def __init__(self):
        self.failures = []

    def __call__(self, cond, what):
        print(('OK  ' if cond else 'NG  ') + what, flush=True)
        if not cond:
            self.failures.append(what)


@contextmanager
def session(width=1440, height=900, dark=False, demo=True):
    check = Checker()
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
        ctx = b.new_context(viewport={'width': width, 'height': height}, color_scheme='dark' if dark else 'light')
        pg = ctx.new_page()
        pg.set_default_timeout(8000)
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.set_content(load_ui(UI / 'index.html').replace('<head>', HEAD, 1))
        if demo:
            pg.evaluate((R / 'mock/patch/demo_fixture.js').read_text(encoding='utf-8'))
        try:
            yield pg, check
            check(not errors, f'JS エラーなし {errors}')
        finally:
            b.close()
    if check.failures:
        print(f'\n失敗 {len(check.failures)} 件')
        sys.exit(1)
    print('\nすべて成功')


def goto(pg, page, tab=None):
    pg.evaluate(f'setPage("{page}")')
    if tab:
        pg.evaluate(f'assetTab31="{tab}";render()')
    pg.wait_for_timeout(300)
