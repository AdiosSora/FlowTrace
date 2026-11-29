"""v0.75 段階3: 動きの方針（AutoAnimate・View Transitions・画面遷移図の自動整列）を確かめる。

確かめること
1. 実行の工程を描き直しても、一覧の行の要素は作り直さない（morph75 で差分だけ書き換える）。
2. 一覧に AutoAnimate が付き、動きの量を「無効」にすると止まる。
3. ヘッダーの工程ボタンは、工程を切り替えても同じ要素のまま。
4. ヘッダーの工程ボタンを押すと View Transition で切り替わる。プログラムからの setPage はすぐ切り替わる。
5. 画面遷移図（D-11）: 遷移を足して並び直すと、計算中は前回の位置のまま。計算後は既存の動き（workspace58）が前回の位置から走る。
   前回の位置が ELK の初期値に実際に渡ること（渡すときと渡さないときの ELK への入力の違い）を直接確かめる。
   動く量は図の形に左右されるので（差が最大の1組を除くと合計の大小が入れ替わる）、記録に出すだけで合否にしない。
6. JS エラーなし。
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

failures = []


def check(cond, what):
    print(('OK  ' if cond else 'NG  ') + what, flush=True)
    if not cond:
        failures.append(what)


BOXES = '''()=>Object.fromEntries([...document.querySelectorAll('.grouped40[data-layout40] > svg g[data-screen40]')]
    .map(g=>{let r=g.querySelector(':scope > rect');return [g.dataset.screen40,[+r.getAttribute('x'),+r.getAttribute('y')]]}))'''


def moved(a, b):
    return sum(((a[k][0] - b[k][0]) ** 2 + (a[k][1] - b[k][1]) ** 2) ** .5 for k in a if k in b)


# ELK へ実際に渡る入力を、呼ばれた時点の内容で控える
SPY = '''()=>{const layout=window.ELK.prototype.layout;window.__elk75=[];
    window.ELK.prototype.layout=function(g,...rest){window.__elk75.push({options:{...g.layoutOptions},
        ids:g.children.map(n=>n.id),xy:g.children.map(n=>'x' in n||'y' in n?[n.x,n.y]:null)});
        return layout.call(this,g,...rest)}}'''
INTERACTIVE = ('elk.layered.crossingMinimization.strategy', 'elk.layered.layering.strategy')


def check_input(pg, seed, last, keys, name):
    """直前の並び直しで ELK に渡った入力を確かめる。last は並び直す前の位置（鍵 -> [x, y]）。
    keys は並び直した図の箱の鍵で、描く順は ELK に渡す箱の順（box0, box1, ...）と同じ。"""
    calls = pg.evaluate('window.__elk75')
    if not calls:
        check(False, f'   [{name}] ELK への入力を控えられた')
        return
    got = calls[0]
    options = [got['options'].get(k) for k in INTERACTIVE]
    check(got['ids'] == ['box%d' % i for i in range(len(keys))], f'   [{name}] ELK への入力の箱が、図の箱と同じ数と順')
    given = {k: xy for k, xy in zip(keys, got['xy']) if xy is not None}
    if seed:
        want = {k: last[k] for k in keys if k in last}
        check(len(want) >= 2 and given == want and options == ['INTERACTIVE'] * 2,
              f'   [{name}] ELK への入力に、前回の位置（{len(want)} 箱）と INTERACTIVE の指定が入る')
    else:
        check(len(keys) >= 2 and not given and options == [None] * 2,
              f'   [{name}] ELK への入力に、位置も INTERACTIVE の指定も入らない')


def relayout(pg, seed, pair=None):
    """遷移を1本足して並び直し、計算中と計算後の箱の位置を返す。終わったら遷移を戻す"""
    # 箱が少ないと ELK はすぐ終わるので、計算中の位置は描いた直後に同じ処理の中で測る
    loading, during = pg.evaluate('''([s,pair])=>{elk75.seed=s;elk75.reset();window.__lm75=0;
        let e=D.assets31.edges[0],first=D.assets31.nodes.at(pair?pair[0]:0).id,last=D.assets31.nodes.at(pair?pair[1]:-2).id;
        D.assets31.edges.push({...e,id:'e75test',from:first,to:last});assetMenu31('edges');
        let g=document.querySelector('.grouped40');
        // 図は描き直しのたびに作り直されるので、要素を見張らずに短い間隔で見に行く
        let n=0,tick=()=>{if(document.querySelector('.grouped40 svg')?.dataset.layoutMotion59==='running')window.__lm75++;if(++n<60)setTimeout(tick,15)};tick();
        return [g?.dataset.layout40,(%s)()]}''' % BOXES, [seed, pair])
    pg.wait_for_selector('.grouped40[data-layout40=ready]', timeout=20000)
    pg.wait_for_timeout(120)
    after = pg.evaluate(BOXES)
    motion = pg.evaluate('window.__lm75')
    pg.evaluate('()=>{elk75.seed=false;D.assets31.edges=D.assets31.edges.filter(e=>e.id!=="e75test");elk75.reset();assetMenu31("edges")}')
    pg.wait_for_selector('.grouped40[data-layout40=ready]', timeout=20000)
    pg.wait_for_timeout(400)
    return loading, during, after, motion


def main():
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
        pg = b.new_page(viewport={'width': 1440, 'height': 900})
        pg.set_default_timeout(8000)
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.set_content(load_ui(UI / 'index.html').replace('<head>', MEM, 1))
        pg.evaluate((R / 'mock/patch/demo_fixture.js').read_text(encoding='utf-8'))
        check(pg.evaluate('typeof window.autoAnimate==="function" && typeof window.morph75==="function"'), '読み込み: AutoAnimate と morph75 がある')

        # 1. 描き直しても行の要素はそのまま
        pg.evaluate('()=>{motion58.set("standard");setPage("run")}')
        pg.wait_for_selector('#r73rows [data-k75]')
        same = pg.evaluate('''()=>{let a=[...document.querySelectorAll('#r73rows [data-k75]')];render();
            let b=[...document.querySelectorAll('#r73rows [data-k75]')];return a.length>0&&a.length===b.length&&a.every((e,i)=>e===b[i])}''')
        check(same, '1. 実行の工程を描き直しても、一覧の行は同じ要素のまま')
        root = pg.evaluate('()=>{let r=document.getElementById("r73rows");render();return r===document.getElementById("r73rows")}')
        check(root, '   一覧の親要素も作り直さない（AutoAnimate が見続けられる）')

        # 2. AutoAnimate が付き、「無効」で止まる
        check(pg.evaluate('motion75.listCount') >= 2, f'2. 一覧に AutoAnimate が付く（{pg.evaluate("motion75.listCount")} 個）')
        pg.evaluate('()=>{let r=document.getElementById("r73rows");window.__mo75=0;new MutationObserver(()=>{}).observe(r,{childList:true})}')
        anim = pg.evaluate('''async()=>{let r=document.getElementById('r73rows');let c=r.lastElementChild.cloneNode(true);c.dataset.k75='t75';r.append(c);
            await new Promise(f=>requestAnimationFrame(()=>requestAnimationFrame(f)));let n=c.getAnimations().length;c.remove();return n}''')
        check(anim > 0, f'   行を足すと動く（{anim} 個のアニメーション）')
        pg.evaluate('motion58.set("off")')
        off = pg.evaluate('''async()=>{let r=document.getElementById('r73rows');let c=r.lastElementChild.cloneNode(true);c.dataset.k75='t75b';r.append(c);
            await new Promise(f=>requestAnimationFrame(()=>requestAnimationFrame(f)));let n=c.getAnimations().length;c.remove();return n}''')
        check(off == 0, f'   動きの量を「無効」にすると動かない（{off} 個）')
        pg.evaluate('motion58.set("standard")')

        # 3. ヘッダーの工程ボタンは同じ要素のまま
        kept = pg.evaluate('''()=>{let a=document.querySelector('#ftSteps [data-k75="step-run"]');setPage('design');
            let b=document.querySelector('#ftSteps [data-k75="step-run"]');return !!a&&a===b}''')
        check(kept, '3. 工程を切り替えても、ヘッダーの工程ボタンは同じ要素のまま')

        # 4. View Transition
        pg.evaluate('''()=>{window.__vt75=0;let o=document.startViewTransition?.bind(document);
            document.startViewTransition=cb=>{window.__vt75++;return o?o(cb):(cb(),{finished:Promise.resolve(),updateCallbackDone:Promise.resolve()})}}''')
        pg.click('#ftSteps .ft-step[data-page="run"]')
        pg.wait_for_function('page==="run"')
        pg.wait_for_function('!document.documentElement.dataset.vt75')
        check(pg.evaluate('window.__vt75') == 1, '4. ヘッダーの工程ボタンを押すと View Transition で切り替わる')
        pg.evaluate('setPage("design")')
        check(pg.evaluate('page==="design" && window.__vt75===1'), '   プログラムからの setPage は View Transition を使わず、すぐ切り替わる')
        pg.evaluate('motion58.set("minimal")')
        pg.click('#ftSteps .ft-step[data-page="run"]')
        pg.wait_for_function('page==="run"')
        check(pg.evaluate('window.__vt75') == 1, '   動きの量が「少なめ」なら View Transition を使わない')
        pg.evaluate('motion58.set("standard")')

        # 5. 画面遷移図の自動整列（D-11）
        pg.evaluate("()=>{setPage('assets');assetMenu31('edges')}")
        pg.wait_for_selector('.grouped40[data-layout40=ready]', timeout=20000)
        pg.wait_for_timeout(200)
        base = pg.evaluate(BOXES)
        pg.evaluate(SPY)
        check(len(base) >= 2, f'5. 画面遷移図の箱がある（{len(base)} 個）')
        for seed in (False, True):
            last = pg.evaluate('()=>Object.fromEntries([...elk75.last.pos].map(([k,v])=>[k,[v.x,v.y]]))')
            pg.evaluate('window.__elk75=[]')
            loading, during, after, motion = relayout(pg, seed)
            name = '初期値あり' if seed else '初期値なし'
            check_input(pg, seed, last, list(after), name)
            check(loading == 'loading', f'   [{name}] 遷移を足すと並び直しの計算に入る（{loading}）')
            check(set(during) == set(base) and all(during[k] == v for k, v in base.items()), f'   [{name}] 計算中は、前回の位置のまま（格子の仮配置に崩れない）')
            dist = moved(base, after)
            moving = sum(1 for k in base if k in after and moved({k: base[k]}, {k: after[k]}) >= 2)
            check(motion > 0 if moving else True, f'   [{name}] 箱が動くとき（{moving} 個）、既存の動き（workspace58）が前回の位置から走る（{motion} 回）。動いた量の合計 {dist:.0f}px')
        # 記録のみ。この見本の図では差が1組に偏るので、合否にしない
        count = pg.evaluate('D.assets31.nodes.length')
        pairs = [[i, j] for i in range(count) for j in range(count) if i != j]
        each = [{seed: moved(base, relayout(pg, seed, pair)[2]) for seed in (False, True)} for pair in pairs]
        total = {seed: sum(e[seed] for e in each) for seed in (False, True)}
        top = max(each, key=lambda e: e[False] - e[True])
        print('記録  動いた量の合計（遷移 %d 通り）: 初期値なし %.0fpx / 初期値あり %.0fpx。差が最大の1組を除くと %.0fpx / %.0fpx'
              % (len(pairs), total[False], total[True], total[False] - top[False], total[True] - top[True]), flush=True)
        pg.evaluate('elk75.seed=true')

        # 6. 親要素ごと作り直す一覧（かご・定義の一覧）も、行が前の位置から動く
        pg.evaluate('''()=>{let m=model31();ux42.addCandidates(m.edges.slice(0,3).map(e=>ux42.makeRoute([e.id])))}''')
        pg.locator('#basketButton42').click()
        pg.wait_for_selector('.basketRow42')
        pg.wait_for_timeout(300)
        basket = pg.evaluate('''async()=>{const old=document.querySelector('.basketList42');D.basket42.reverse();render();
            await Promise.resolve();await Promise.resolve();
            const rows=[...document.querySelectorAll('.basketRow42')];
            return {rebuilt:old!==document.querySelector('.basketList42'),rows:rows.length,moving:rows.filter(r=>r.getAnimations().length).length}}''')
        check(basket['rebuilt'] and basket['moving'] >= 2, f'6. かごの並びを変えると、作り直した行が前の位置から動く {basket}')
        pg.evaluate("()=>{document.getElementById('basketPanel42').hidden=true;setPage('assets');assetMenu31('nodes')}")
        pg.wait_for_selector('.treeList53 .treeGroup53')
        pg.wait_for_timeout(300)
        tree = pg.evaluate('''async()=>{const t=[...document.querySelectorAll('.treeList53 .treeExpand53')].find(b=>b.getAttribute('aria-expanded')==='false')
              ||document.querySelector('.treeList53 .treeExpand53');
            const before=document.querySelectorAll('.treeList53 > *').length;t.click();await Promise.resolve();await Promise.resolve();
            const rows=[...document.querySelectorAll('.treeList53 > *')];
            return {before,after:rows.length,moving:rows.filter(r=>r.getAnimations().length).length}}''')
        check(tree['after'] != tree['before'] and tree['moving'] >= 1, f'   定義の一覧でグループを開閉すると、下の行が前の位置から動き、出てきた行がふわっと出る {tree}')
        pg.evaluate('motion58.set("off")')
        off = pg.evaluate('''async()=>{D.basket42.reverse();render();await Promise.resolve();await Promise.resolve();
            return [...document.querySelectorAll('.basketRow42')].filter(r=>r.getAnimations().length).length}''')
        check(off == 0, f'   動きの量を「無効」にすると動かない（{off} 個）')
        pg.evaluate('motion58.set("standard")')
        check(errors == [], 'JS エラーなし ' + (str(errors[:3]) if errors else ''))
        b.close()
    print('motion75', 'OK' if not failures else f'NG {len(failures)} 件')
    sys.exit(1 if failures else 0)


if __name__ == '__main__':
    main()
