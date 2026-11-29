"""v0.75 段階4: 画面遷移図のツールバーとメニュー（D-2・D-8・D-9）を確かめる。

確かめること
D-2. 幅 800・900・1000 の閲覧・編集・試験設計の各モードで、ツールバーが1段に収まる。
     文字を隠したボタンにも名前（aria-label か title）が残る。
D-9. メニューが「配置」「線を引く」に分かれ、画面・機能の登録は「登録・出力」、100%表示と幅の初期化は「図オプション」にある。
D-8. 編集モードで、機能の右の○から別の画面へドラッグすると、遷移の登録画面が開き、遷移元と遷移先が入る。
     閲覧モードでは同じ操作をしても登録画面は開かない。
JS エラーなし。
"""
from pathlib import Path
import shutil
import sys
from playwright.sync_api import sync_playwright
from ui_source import load_ui

R = Path(__file__).resolve().parents[1]
UI = R / 'src/TestEvidenceStudio/ui'
MEM = ('<head><script>const mem75=new Map();Object.defineProperty(window,"localStorage",{value:{getItem:k=>mem75.get(k)||null,'
       'setItem:(k,v)=>mem75.set(k,v),removeItem:k=>mem75.delete(k)}});</script>')
ONE_ROW_MAX_PX = 70

failures = []


def check(cond, what):
    print(('OK  ' if cond else 'NG  ') + what, flush=True)
    if not cond:
        failures.append(what)


def open_diagram(b, width, errors):
    pg = b.new_page(viewport={'width': width, 'height': 800})
    pg.set_default_timeout(20000)
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.set_content(load_ui(UI / 'index.html').replace('<head>', MEM, 1))
    pg.evaluate((R / 'mock/patch/demo_fixture.js').read_text(encoding='utf-8'))
    pg.evaluate("()=>{let b=document.getElementById('basketPanel42');if(b)b.hidden=true;setPage('assets');assetMenu31('edges')}")
    pg.wait_for_selector('.grouped40[data-layout40=ready]')
    pg.wait_for_timeout(500)
    return pg


def set_mode(pg, mode):
    pg.evaluate("m=>document.querySelector(`.graphModes53 [data-mode53=${m}]`).click()", mode)
    pg.wait_for_timeout(400)


def one_row(b, errors):
    for w in (800, 900, 1000):
        pg = open_diagram(b, w, errors)
        for mode in ('view', 'edit', 'test'):
            set_mode(pg, mode)
            r = pg.evaluate('''()=>{let t=document.querySelector('.floatingTools54');
                let unnamed=[...t.querySelectorAll('button,summary')].filter(e=>e.getBoundingClientRect().width>0)
                  .filter(e=>!e.textContent.trim()||e.querySelector('.toolLabel54'))
                  .filter(e=>!(e.getAttribute('aria-label')||e.title||'').trim()).map(e=>e.outerHTML.slice(0,80));
                return {h:Math.round(t.getBoundingClientRect().height),unnamed}}''')
            check(r['h'] <= ONE_ROW_MAX_PX and not r['unnamed'],
                  f'D-2. 幅 {w}・{mode}：ツールバーは1段（高さ {r["h"]}px）、名前のないボタンなし {r["unnamed"][:2]}')
        pg.close()


def menus(pg):
    set_mode(pg, 'edit')
    texts = pg.evaluate('''()=>{const t=document.querySelector('.floatingTools54');
        const body=s=>[...(t.querySelector(s+' > .menuBody44')||t.querySelector(s+' > div')).querySelectorAll('button')].map(b=>b.textContent.trim());
        return {edit:t.querySelector('.editMenu44 > summary').getAttribute('aria-label'),editItems:body('.editMenu44'),
          connect:t.querySelector('.connectMenu75 > summary')?.getAttribute('aria-label'),connectItems:t.querySelector('.connectMenu75')?body('.connectMenu75'):[],
          action:body('.assetAction45'),option:body('.graphUtility53')}}''')
    check(texts['edit'] == '配置' and any('自由配置' in s for s in texts['editItems']) and not any('接続' in s or '対象' in s for s in texts['editItems']),
          f'D-9. 「配置」には配置の操作だけがある {texts["editItems"]}')
    check(texts['connect'] == '線を引く' and len(texts['connectItems']) == 2 and all('接続' in s for s in texts['connectItems']),
          f'     「線を引く」に線の接続の2つの方法がある {texts["connectItems"]}')
    check('画面・機能を登録' in texts['action'], f'     「登録・出力」に「画面・機能を登録」がある {texts["action"][:3]}')
    check('100%表示' in texts['option'] and '詳細パネルの幅を初期化' in texts['option'], f'     「図オプション」に100%表示と幅の初期化がある {texts["option"]}')
    # 描き直しても二重にならない
    pg.evaluate('render()')
    pg.wait_for_timeout(400)
    counts = pg.evaluate('''()=>['.connectMenu75','[data-connect33]','.dragConnect39','[data-node33]','[data-zoom32=reset]']
        .map(s=>document.querySelectorAll('.floatingTools54 '+s).length)''')
    check(counts == [1] * 5, f'     描き直しても「線を引く」と移したボタンは1つずつ {counts}')


def port_drag(pg, mode):
    """遷移の少ない画面の○から、別の画面の中央へドラッグする。開いた登録画面の遷移元・遷移先を返す"""
    set_mode(pg, mode)
    pos = pg.evaluate('''()=>{const svg=document.querySelector('.diagram31 svg');
        const c=svg.querySelector('.featurePort40 > circle');const g=c.closest('[data-diagram-node31]');
        const from=g.dataset.diagramNode31;const screen=c.closest('[data-screen40]');
        const other=[...svg.querySelectorAll('[data-screen40]')].find(s=>s!==screen&&!s.contains(c));
        const a=c.getBoundingClientRect(),o=other.getBoundingClientRect();
        return {from,x:a.x+a.width/2,y:a.y+a.height/2,tx:o.x+o.width/2,ty:o.y+o.height/2}}''')
    pg.mouse.move(pos['x'], pos['y'])
    pg.mouse.down()
    for i in range(1, 9):
        pg.mouse.move(pos['x'] + (pos['tx'] - pos['x']) * i / 8, pos['y'] + (pos['ty'] - pos['y']) * i / 8)
    ghost = pg.evaluate("!!document.querySelector('.portGhost75')")
    pg.mouse.up()
    pg.wait_for_timeout(500)
    r = pg.evaluate('''()=>{const f=document.getElementById('assetForm312');
        return f&&f.isConnected&&f.offsetParent?{from:f.elements.from?.value||'',to:f.elements.to?.value||''}:null}''')
    return pos['from'], ghost, r


def main():
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
        errors = []
        one_row(b, errors)

        pg = open_diagram(b, 1440, errors)
        menus(pg)

        _, _, r = port_drag(pg, 'view')
        title = pg.evaluate('document.getElementById("assetForm312")?.closest("dialog")?.querySelector("h2,h3")?.textContent || ""')
        # 閲覧モードでは、離した所のクリックで既存の詳細画面が開くことがある。遷移の登録が始まっていない（遷移元が空）ことを確かめる
        check(not (r and r['from']), f'D-8. 閲覧モードでは、○からドラッグしても遷移の登録は始まらない {r} {title}')
        pg.keyboard.press('Escape')
        pg.wait_for_timeout(300)
        from_id, ghost, r = port_drag(pg, 'edit')
        check(ghost, '     編集モードでは、ドラッグ中に点線が出る')
        check(r is not None and r['from'] == from_id and r['to'] != '',
              f'     編集モードで○から別の画面へドラッグすると、登録画面が開き遷移元・遷移先が入る（{from_id} → {r}）')
        # 段階1の課題：自動で入った遷移元・遷移先だけなら、何も入力せずに戻っても確認が出ない
        asked = []
        pg.on('dialog', lambda d: (asked.append(d.message), d.accept()))
        pg.locator('#assetForm312 [name=op]').press('Escape')
        pg.wait_for_timeout(400)
        closed = pg.evaluate("!document.querySelector('.edgeForm50')")
        check(closed and not asked, f'     何も入力せずに戻ると、確認なしで閉じる（確認 {asked}）')
        # 入力したあとは、戻るときに確認が出る
        pg.evaluate("edgeDialog31()")
        pg.wait_for_timeout(300)
        pg.fill('#assetForm312 [name=op]', '入力した操作')
        pg.locator('#assetForm312 [name=op]').press('Escape')
        pg.wait_for_timeout(400)
        check(any('保存していない入力' in m for m in asked), f'     入力したあとに戻ると、確認が出る {asked}')
        check(errors == [], 'JS エラーなし ' + (str(errors[:3]) if errors else ''))
        b.close()
    print('diagram75', 'OK' if not failures else f'NG {len(failures)} 件')
    sys.exit(1 if failures else 0)


if __name__ == '__main__':
    main()
