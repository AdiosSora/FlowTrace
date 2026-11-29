"""v0.73 試験実施画面（新レイアウト）と試験番号の専用試験。

確認すること
- 新しい画面が既定で表示され、従来の画面と相互に切り替えられる
- 試験番号が「シナリオ番号＋実施順」（S1-01…）、証跡が「試験番号＋2桁」（S1-02-01）
- 最初の証跡で番号が確定し、確定後に順番を入れ替えても番号が変わらない
- 撮影 → OK（キー 1）→ 次の確認 → NG（既存の理由ダイアログ）→ 次へ（キー J）が既存の処理で動く
- 「次にやる1手」の強調が 撮影 → 判定 → 次へ と移る
- 1440×900 と 1280×720 で操作バーが画面内に収まる
- JS エラー 0、外部通信 0
"""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright
from ui_source import load_ui

R = Path(__file__).resolve().parents[1]
OUT = R / 'tests/run73'
OUT.mkdir(exist_ok=True)
MEM = ('<head><script>const mem73=new Map();Object.defineProperty(window,"localStorage",'
       '{value:{getItem:k=>mem73.get(k)??null,setItem:(k,v)=>mem73.set(k,String(v)),removeItem:k=>mem73.delete(k)}});</script>')


def key(pg, k):
    pg.keyboard.press(k)
    pg.wait_for_timeout(150)


def primary(pg):
    return pg.eval_on_selector_all('.r73-act .primary', 'bs=>bs.map(b=>b.dataset.act||"")')


with sync_playwright() as p:
    b = p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
    pg = b.new_page(viewport={'width': 1440, 'height': 900})
    pg.set_default_timeout(8000)
    errors, req = [], []
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.on('request', lambda r: req.append(r.url) if r.url.startswith(('http://', 'https://')) else None)
    pg.context.set_offline(True)
    pg.set_content(load_ui(R / 'src/TestEvidenceStudio/ui/index.html').replace('<head>', MEM, 1))
    pg.evaluate((R / 'mock/patch/demo_fixture.js').read_text(encoding='utf-8'))
    pg.evaluate('motion58.set("off");selection=ordered()[1].c.id;setPage("run")')
    pg.locator('#run73').wait_for()

    # 番号：実施順の連番。確定前
    metas = pg.eval_on_selector_all('.r73-row .r73-meta', 'ms=>ms.map(m=>m.textContent.split("・")[0])')
    assert metas == [f'S1-{i:02d}' for i in range(1, len(metas) + 1)], metas
    assert pg.text_content('.r73-here') == 'S1-02'
    assert pg.evaluate('S().lock73') in (None, False)
    assert primary(pg) == ['capture26'], primary(pg)
    pg.screenshot(path=str(OUT / '01_start_1440.png'))

    # 撮影 → 番号確定・証跡番号
    pg.click('.r73-act [data-act=capture26]')
    pg.wait_for_function('currentCase().shots.length===1')
    pg.wait_for_timeout(300)
    if pg.evaluate("!$('editorOverlay').hidden"):
        pg.evaluate("$('editorCancel')?.click()")
    assert pg.evaluate('S().lock73') is True
    assert pg.evaluate('ordered().map(q=>q.c.no73).join()') == ','.join(f'S1-{i:02d}' for i in range(1, len(metas) + 1))
    assert pg.text_content('.r73-cap').startswith('S1-02-01')
    assert 'r73-j' in pg.get_attribute('.r73-judge [data-result="OK"]', 'class') and 'focus' in pg.get_attribute('.r73-judge [data-result="OK"]', 'class')

    # OK（キー 1）→ 既存の判定処理
    pg.locator('.r73-scroll').click(position={'x': 5, 'y': 5})
    key(pg, '1')
    assert pg.evaluate('currentCase().expected[0].result') == 'OK'

    # 次の確認 → NG は既存の理由ダイアログを通る
    pg.evaluate("action({dataset:{act:'check26',index:'1'}})")
    pg.wait_for_timeout(150)
    pg.click('.r73-judge [data-result="NG"]')
    pg.locator('#dlg[open]').wait_for()
    pg.fill('#dlg [name=reason]', '文言が仕様と違う')
    pg.locator('#dlg button', has_text='判定を登録').click()
    pg.wait_for_function('currentCase().expected[1].result==="NG"')
    assert '文言が仕様と違う' in pg.text_content('.r73-checks')
    assert primary(pg) == ['next'], primary(pg)
    assert pg.get_attribute('.r73-row[aria-current=true] .r73-st', 'class').endswith('ng')

    # 次へ（キー J）
    key(pg, 'j')
    assert pg.text_content('.r73-here') == 'S1-03'

    # 確定後に順番を入れ替えても番号は変わらない
    pg.evaluate("(()=>{let s=S();let r=ordered().map(q=>q.c.id);[r[2],r[3]]=[r[3],r[2]];s.order=r;render()})()")
    after = pg.evaluate('ordered().map(q=>testNo73(q.c))')
    assert after[2] == 'S1-04' and after[3] == 'S1-03', after

    # 絞り込みと検索
    pg.click('[data-r73f=ng]')
    assert pg.locator('.r73-row').count() >= 1
    pg.click('[data-r73f=all]')
    pg.fill('#r73q', '写真')
    assert pg.evaluate("document.activeElement.id") == 'r73q'
    pg.fill('#r73q', '')

    # 従来の画面との切り替え
    pg.click('[data-r73menu=set]')
    pg.click('[data-r73legacy="1"]')
    assert not pg.evaluate("document.body.classList.contains('run73-on')")
    assert pg.locator('.work26, .executionFlow54').count() >= 1
    pg.click('#r73Switch')
    pg.locator('#run73').wait_for()

    # 操作バーが画面内に収まる
    for w, h in [(1440, 900), (1280, 720)]:
        pg.set_viewport_size({'width': w, 'height': h})
        pg.wait_for_timeout(200)
        fit = pg.evaluate("""()=>{let a=document.querySelector('.r73-act').getBoundingClientRect();
          let bs=[...document.querySelectorAll('.r73-act > .r73-grp button')].map(b=>b.getBoundingClientRect());
          return a.bottom<=innerHeight+1 && bs.every(r=>r.right<=a.right+1 && r.bottom<=innerHeight+1)}""")
        assert fit, (w, h)
        pg.screenshot(path=str(OUT / f'02_bar_{w}x{h}.png'))

    assert not errors, errors
    assert not req, req
    b.close()
print('run73 PASS')
