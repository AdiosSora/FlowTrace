"""v0.75 段階5: 画面遷移図で試験の進み具合をたどる表示（scripts/trace75.js）を確かめる。

確かめること
1. 試験と遷移の対応: 業務フローから作った試験も、操作・画面・機能が同じ遷移に結び付く。
2. 試験実施の画面に小さな地図があり、押すと大きな地図が開き、閉じるボタン・Escape・外側のクリックで閉じる。
3. 判定（NG）を付けると、その遷移の色（状態）が変わる。
4. 「画面遷移図で開く」で、画面遷移図が試験カバレッジの表示で開き、実施中の遷移と画面に印が付く。
5. 試験カバレッジに、業務フローから作った試験も数えられる（試験なしの遷移が残らない）。
6. 地図を開く・閉じるだけでは、プロジェクトのデータ D は変わらない。
7. JS エラーなし。
"""
from pathlib import Path
import json
import shutil
import sys
from playwright.sync_api import sync_playwright
from ui_source import load_ui

R = Path(__file__).resolve().parents[1]
UI = R / 'src/TestEvidenceStudio/ui'
HEAD = ('<head><script>const mem75=new Map();Object.defineProperty(window,"localStorage",{value:{getItem:k=>mem75.has(k)?mem75.get(k):null,'
        'setItem:(k,v)=>mem75.set(k,String(v)),removeItem:k=>mem75.delete(k)}});</script>')

failures = []


def check(cond, what):
    print(('OK  ' if cond else 'NG  ') + what, flush=True)
    if not cond:
        failures.append(what)


def data(pg):
    return pg.evaluate('JSON.stringify(D)')


def main():
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
        pg = b.new_page(viewport={'width': 1440, 'height': 900})
        pg.set_default_timeout(8000)
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.set_content(load_ui(UI / 'index.html').replace('<head>', HEAD, 1))
        pg.evaluate((R / 'mock/patch/demo_fixture.js').read_text(encoding='utf-8'))
        check(pg.evaluate('typeof window.trace75==="object"'), '読み込み: trace75 がある')

        # 1. 対応
        pairs = pg.evaluate('()=>D.scenarios.flatMap(s=>flat(s)).map(q=>[q.c.source31?.type||"",trace75.edgeOf(q.c,q)])')
        edges = pg.evaluate('()=>model31().edges.map(e=>e.id)')
        linked = [e for _, e in pairs if e]
        check(len(linked) >= len(edges) and set(linked) == set(edges), f'1. 試験が遷移に結び付く（{pairs}）')
        check(any(t != 'edge' and e for t, e in pairs), '1. 業務フローから作った試験も結び付く')

        # 2. 小さな地図
        pg.evaluate('setPage("run")')
        pg.wait_for_timeout(300)
        check(pg.locator('.r73-crumb .trace75Mini').count() == 1, '2. 試験実施の画面に小さな地図がある')
        cur = pg.evaluate('trace75.current.edge')
        check(bool(cur), f'2. 実施中の試験の遷移が分かる（{cur}）')
        check(pg.locator(f'.trace75Mini line.cur75[data-edge75="{cur}"]').count() == 1, '2. 小さな地図で実施中の遷移に印')
        before = data(pg)
        pg.locator('.trace75Mini').click()
        check(pg.locator('.trace75Pop').count() == 1, '2. 押すと大きな地図が開く')
        check(pg.locator('.trace75Pop svg text').count() == len(pg.evaluate('trace75.layout().keys')), '2. 大きな地図に画面名')
        check(pg.locator('.trace75Pop rect.here75').count() == 1, '2. 操作する画面に印')
        pg.locator('[data-trace75=close]').click()
        check(pg.locator('.trace75Pop').count() == 0, '2. 閉じるボタンで閉じる')
        pg.locator('.trace75Mini').click()
        pg.keyboard.press('Escape')
        check(pg.locator('.trace75Pop').count() == 0, '2. Escape で閉じる')
        pg.locator('.trace75Mini').click()
        # 一覧の行などの操作部品を押すと選ぶ試験が変わるので、地図の外で何もない場所を探して押す
        blank = pg.evaluate('''()=>{for(let y=innerHeight-20;y>0;y-=20)for(let x=20;x<innerWidth;x+=40){const e=document.elementFromPoint(x,y);
            if(e&&!e.closest('button,a,input,textarea,select,label,summary,img,svg,[data-act],[tabindex],.trace75,.trace75Pop'))return [x,y]}return null}''')
        check(blank is not None, f'2. 地図の外に押せる空きがある（{blank}）')
        pg.mouse.click(*(blank or [1, 1]))
        pg.wait_for_timeout(100)
        check(pg.locator('.trace75Pop').count() == 0, '2. 外側のクリックで閉じる')
        check(data(pg) == before, '6. 地図を開く・閉じるだけでは D は変わらない')

        # 3. 判定で色が変わる（OK は証跡などの条件が要るので、すぐ決まる NG で確かめる）
        st0 = pg.evaluate(f'trace75.statuses().get("{cur}")')
        pg.evaluate('()=>{currentCase().expected[0].result="NG";render()}')
        pg.wait_for_timeout(200)
        st1 = pg.evaluate(f'trace75.statuses().get("{cur}")')
        check(st0 == 'pending' and st1 == 'ng', f'3. 判定で遷移の状態が変わる（{st0} → {st1}）')
        check(pg.locator(f'.trace75Mini line[data-edge75="{cur}"][data-st75="ng"]').count() == 1, '3. 小さな地図の色も変わる')

        # 4. 画面遷移図で開く
        pg.locator('.trace75Mini').click()
        pg.locator('[data-trace75=open]').click()
        pg.wait_for_selector('.grouped40[data-layout40=ready]', timeout=20000)
        pg.wait_for_timeout(400)
        check(pg.evaluate('document.getElementById("graphMode43")?.value') == 'coverage', '4. 試験カバレッジの表示で開く')
        check(pg.evaluate(f'document.querySelectorAll(".trace75Cur[data-diagram-edge31=\\"{cur}\\"]").length') == 1, '4. 実施中の遷移が光る')
        check(pg.evaluate('document.querySelectorAll(".grouped40 svg .trace75Here").length') == 1, '4. 操作する画面に印')

        # 5. 試験カバレッジ
        cov = pg.evaluate('()=>[...document.querySelectorAll("[data-coverage43]")].map(g=>[g.dataset.diagramEdge31,g.dataset.coverage43])')
        check(len(cov) == len(edges) and all(v != 'none' and v != 'missing' for _, v in cov), f'5. 業務フローの試験も数えられる（{cov}）')
        check(dict(cov).get(cur) == 'ng', '5. NG の遷移は NG の色')

        # 8. 遷移の行き先が、画面の一覧（nodes）になくカタログにだけある画面のとき（実機の確認で見つかった。前は地図を描けず、実施画面が従来の画面に戻った）
        pg.evaluate('''()=>{const m=D.assets31;window.__assets=JSON.stringify(m);const n=m.nodes[0],s={...n,id:"only75",target:"行き先だけの画面"};
          m.catalog48={...(m.catalog48||{groups:[]}),screens:[...(m.catalog48?.screens||[]),s]};
          m.edges=[...m.edges,{...m.edges[0],id:"edge75only",from:n.id,to:"screen51:"+screenKey51(s)}];
          setPage("run");render()}''')
        pg.wait_for_timeout(300)
        check(pg.evaluate('document.body.classList.contains("run73-on")') and
              pg.locator('.trace75Mini line[data-edge75="edge75only"]').count() == 1,
              '8. カタログにだけある画面への遷移も、小さな地図に描ける（実施画面が従来の画面に戻らない）')
        pg.evaluate('()=>{D.assets31=JSON.parse(window.__assets);render()}')

        # 7.
        check(not errors, f'7. JS エラーなし {errors}')
        b.close()
    if failures:
        print(f'\n失敗 {len(failures)} 件')
        sys.exit(1)
    print('\nすべて成功')


if __name__ == '__main__':
    main()
