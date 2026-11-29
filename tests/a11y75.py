"""v0.75 段階7: アクセシビリティの自動検査（axe-core 4.14.1）。

確かめること
1. 明るい配色の主な場面（ホーム・定義・シナリオ設計・試験実施・品質確認・入出力・設定・
   コマンドパレット・ダイアログ）で、WCAG 2.2 AA までの規則に当たる指摘が0件。
2. 暗い配色では、文字の濃さの比（color-contrast）以外の指摘が0件。
   color-contrast は配色の作り直しが要るため、v0.75 の時点の件数（DARK_CONTRAST_MAX）より増えないことだけを見る。
3. 検査のあいだに保存データ D が変わらない。

axe-core は試験だけで使う。アプリには入れない（tests/vendor/PROVENANCE.md）。
"""
from pathlib import Path
import shutil
import sys
from playwright.sync_api import sync_playwright
from ui_source import load_ui

R = Path(__file__).resolve().parents[1]
UI = R / 'src/TestEvidenceStudio/ui'
AXE = R / 'tests/vendor/axe-core-4.14.1.min.js'
HEAD = ('<head><script>const mem75=new Map();Object.defineProperty(window,"localStorage",{value:{getItem:k=>mem75.has(k)?mem75.get(k):null,'
        'setItem:(k,v)=>mem75.set(k,String(v)),removeItem:k=>mem75.delete(k)}});</script>')
SNAP_D = '(()=>{let x=JSON.parse(JSON.stringify(D));delete x.resume25;if(x.project42)delete x.project42.resume;return JSON.stringify(x)})()'
TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']
CLOSE = ('dlg.open&&dlg.close();document.querySelectorAll(".flowBuilderOverlay71").forEach(n=>n.remove());'
         'let bp=document.getElementById("basketPanel42");if(bp)bp.hidden=true;'
         'let ck=document.getElementById("cmdkBackdrop71");if(ck)ck.hidden=true')
# 場面の名前と、その場面にするための JS
SCENES = [
    ('ホーム', 'setPage("home42")'),
    ('定義', 'setPage("assets")'),
    ('シナリオ設計', 'setPage("design")'),
    ('試験実施', 'setPage("run")'),
    ('品質確認', 'setPage("summary")'),
    ('入出力', 'setPage("io")'),
    ('設定', 'setPage("settings")'),
    ('コマンドパレット', 'setPage("run");document.dispatchEvent(new KeyboardEvent("keydown",{key:"k",ctrlKey:true,bubbles:true}))'),
    ('遷移の登録', 'setPage("assets");D.basket42=[];ux42.addCandidates(model31().edges.slice(0,2).map(e=>ux42.makeRoute([e.id])));ux42.registration(ux42.basket())'),
]
RUN_FILL_SETTLED = '!document.getAnimations().some(a=>a.playState==="running"&&a.effect?.target?.classList?.contains("ft-run-fill"))'
# 暗い配色の color-contrast の件数（v0.75 の時点）。直したら下げる
# 件数は見本（demo_fixture.js）の行数で変わる。今の見本は品質確認の「未設計」の行が 1 つ多く、同じ画面コードで測り直して 88
DARK_CONTRAST_MAX = 88

failures = []


def check(cond, what):
    print(('OK  ' if cond else 'NG  ') + what, flush=True)
    if not cond:
        failures.append(what)


def run_axe(pg):
    return pg.evaluate('''async t=>{let r=await axe.run(document,{runOnly:{type:'tag',values:t},resultTypes:['violations']});
      return r.violations.map(v=>({id:v.id,nodes:v.nodes.map(n=>n.target.join(' '))}))}''', TAGS)


def scan(pg, dark):
    pg.evaluate('t=>document.documentElement.dataset.theme62=t', 'dark' if dark else '')
    contrast = 0
    for name, js in SCENES:
        pg.evaluate(CLOSE)
        pg.evaluate(js)
        pg.wait_for_timeout(400)
        pg.wait_for_function(RUN_FILL_SETTLED, timeout=3000)
        if name == 'コマンドパレット':
            check(pg.evaluate('document.getElementById("cmdkBackdrop71")?.hidden===false'), 'コマンドパレットが開いている')
        if name == '遷移の登録':
            check(pg.evaluate('dlg.open'), '遷移の登録のダイアログが開いている')
        found = run_axe(pg)
        other = [v for v in found if not (dark and v['id'] == 'color-contrast')]
        contrast += sum(len(v['nodes']) for v in found if v['id'] == 'color-contrast')
        detail = '; '.join(f"{v['id']} {v['nodes'][:2]}" for v in other)
        check(not other, f'{"暗い" if dark else "明るい"}配色・{name}: 指摘0件 {detail}')
    return contrast


def main():
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
        pg = b.new_page(viewport={'width': 1440, 'height': 900})
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.set_content(load_ui(UI / 'index.html').replace('<head>', HEAD, 1))
        pg.evaluate((R / 'mock/patch/demo_fixture.js').read_text(encoding='utf-8'))
        pg.evaluate(AXE.read_text(encoding='utf-8'))
        pg.evaluate(CLOSE)
        before = pg.evaluate(SNAP_D)
        scan(pg, False)
        contrast = scan(pg, True)
        check(contrast <= DARK_CONTRAST_MAX, f'暗い配色の color-contrast は {contrast} 件（上限 {DARK_CONTRAST_MAX}）')
        pg.evaluate(CLOSE)
        # コマンドパレットの読み上げの属性と、全角で打っても探せること（NFKC）
        pg.evaluate('t=>document.documentElement.dataset.theme62=t', '')
        pg.evaluate('setPage("run")')
        pg.keyboard.press('Control+k')
        pg.locator('#cmdkInput71').wait_for()
        aria = pg.evaluate('''()=>{let i=document.getElementById("cmdkInput71"),l=document.getElementById("cmdkList71"),o=l.querySelectorAll("[role=option]");
          return {role:i.getAttribute("role"),controls:i.getAttribute("aria-controls"),list:l.getAttribute("role"),options:o.length,
          active:i.getAttribute("aria-activedescendant")===(l.querySelector("[aria-selected=true]")||{}).id}}''')
        check(aria['role'] == 'combobox' and aria['controls'] == 'cmdkList71' and aria['list'] == 'listbox' and aria['options'] > 0 and aria['active'],
              f'コマンドパレットが combobox と listbox の組になっている {aria}')
        try:
            pg.wait_for_function('document.activeElement&&document.activeElement.id==="cmdkInput71"', timeout=3000)
            focused = True
        except Exception:
            focused = False
        check(focused, 'Ctrl+K のあと入力欄にフォーカスが移る')
        pg.keyboard.press('ArrowDown')
        check(pg.evaluate('document.getElementById("cmdkInput71").getAttribute("aria-activedescendant")==="cmdkOpt71-1"'), '↓で選んだ候補が aria-activedescendant に入る')
        no = pg.evaluate('testNo73(ordered(S())[0].c,S())')
        wide = no.translate({c: c + 0xFEE0 for c in range(0x21, 0x7F)})
        pg.locator('#cmdkInput71').fill(wide)
        pg.wait_for_timeout(200)
        first = pg.locator('#cmdkList71 [role=option]').first.inner_text()
        check(no in first, f'全角の「{wide}」で試験 {no} が見つかる: {first[:40]}')
        pg.keyboard.press('Escape')
        # 遷移の登録の場面はかごに候補を入れるので、かごとその更新日時（updatedAt71）は比べる対象から外す
        drop = 'delete x.basket42;delete x.updatedAt71;'
        after = pg.evaluate(SNAP_D.replace('delete x.resume25;', 'delete x.resume25;' + drop))
        base = pg.evaluate('(b=>{let x=JSON.parse(b);' + drop + 'return JSON.stringify(x)})', before)
        check(after == base, '検査のあいだに D が変わらない（かごを除く）')
        check(not errors, f'ページのエラーなし {errors[:3]}')
        b.close()
    if failures:
        print('FAILED', len(failures))
        sys.exit(1)
    print('PASS a11y75')


if __name__ == '__main__':
    main()
