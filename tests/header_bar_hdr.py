"""ヘッダーと帯の改善を全画面・2つの幅で確かめる。

確かめること
1. 全画面（ホーム・定義の各タブ・設計・実施・未実施/NG・出力・設定）で #sub の高さが同じ（40px ±1px）。
2. 全画面で header.top の高さが同じ（52px ±1px）、中央メニュー（#ftSteps）の中心 X が画面間でずれない
   （実施画面の「試験実施中」バッジ表示時も同様）、右側のボタン群がはみ出さず重ならない。
   header.top と #sub に view-transition-name が付いており、画面切替の動きと分離されている。
   かごを使わない画面（ホーム・定義の対象/DB/入出力・実施・出力・設定）では #basketButton42 を隠し、
   かごを使う画面（画面遷移図・業務遷移図・改修・試験に追加・設計・品質確認）では表示する（文言は維持）。
3. #saveLabel・#manualSave42・[data-act=home25]（開始ガイド）が全画面で header.top の右側に 1 つずつあり、
   保存・Ctrl+S・開始ガイドの操作が動く。
4. #ftPageTitle が FlowTrace の右側に各画面の題名を表示し、重複するページ題名 h1 を視覚的に隠す
   （試験実施の試験名 h1 は残す）。.tip291 / .tip292 の summary::before による重複 ? がなく、全ボタンに SVG がある。
5. 画面遷移図の下の凡例（.legend34）とシナリオの流れの凡例（.flow21-legend）が非表示。
   業務遷移図の並べ替えバー（.head .flow75Bar）は残る。
6. 幅 1425x890 と狭い幅 1100x890 の両方で崩れず、JS エラーなし・閲覧だけで保存データ D が変わらない。
7. 保存の実行と保存直後の形、閾値前後の幅、かごの開閉の持ち越し、従来の実施画面の試験名、個別編集の題名の重複。
"""
from pathlib import Path
import shutil
import sys
from playwright.sync_api import sync_playwright
from ui_source import load_ui

R = Path(__file__).resolve().parents[1]
UI = R / 'src/TestEvidenceStudio/ui'
HEAD = (
    '<head><script>const memHdr=new Map();'
    'Object.defineProperty(window,"localStorage",{value:{'
    'getItem:k=>memHdr.has(k)?memHdr.get(k):null,'
    'setItem:(k,v)=>memHdr.set(k,String(v)),'
    'removeItem:k=>memHdr.delete(k)}});</script>'
)
SNAP_D = (
    '(()=>{let x=JSON.parse(JSON.stringify(D));'
    'delete x.resume25;if(x.project42)delete x.project42.resume;'
    'return JSON.stringify(x)})()'
)

SCENES = [
    ('home42', 'setPage("home42")', '試験の進捗', False, True),
    ('assets:nodes', 'setPage("assets");assetMenu31("nodes")', '対象・機能グループ', False, True),
    ('assets:edges', 'setPage("assets");assetMenu31("edges")', '画面遷移図', True, True),
    ('assets:flows', 'setPage("assets");assetMenu31("flows")', '業務遷移図', True, True),
    ('assets:changes', 'setPage("assets");assetMenu31("changes")', '改修・影響範囲', True, True),
    ('assets:add', 'setPage("assets");assetMenu31("add")', '試験に追加', True, True),
    ('assets:db49', 'setPage("assets");assetMenu31("db49")', 'DB情報・ER図', False, True),
    ('assets:exchange', 'setPage("assets");assetMenu31("exchange")', 'システム定義の入出力', False, True),
    ('design', 'setPage("design")', 'シナリオ設計', True, True),
    ('run', 'setPage("run")', '試験実施', False, False),
    ('summary:review', 'setPage("summary")', '品質確認', True, True),
    (
        'summary:results',
        '(()=>{let b=[...document.querySelectorAll("#summaryTabs48 button")].find(x=>x.textContent.trim()==="試験サマリー");if(b)b.click()})()',
        '試験サマリー',
        True,
        True,
    ),
    (
        'summary:flow',
        '(()=>{let b=[...document.querySelectorAll("#summaryTabs48 button")].find(x=>x.textContent.trim()==="シナリオの流れ");if(b)b.click()})()',
        'シナリオの流れ',
        True,
        True,
    ),
    ('io', 'setPage("io")', '成果物', False, True),
    ('other', 'setPage("other")', '共通設定', False, True),
]

failures = []


def check(cond, what):
    print(('OK  ' if cond else 'NG  ') + what, flush=True)
    if not cond:
        failures.append(what)


def measure_scene(pg):
    return pg.evaluate(r'''() => {
      const header = document.querySelector('header.top');
      const left = document.getElementById('ftHeaderLeft');
      const brand = document.getElementById('ftBrand');
      const title = document.getElementById('ftPageTitle');
      const steps = document.getElementById('ftSteps');
      const row = header?.querySelector(':scope > .row');
      const sub = document.getElementById('sub');
      const basket = document.getElementById('basketButton42');
      const saveLabel = document.getElementById('saveLabel');
      const saveBtn = document.getElementById('manualSave42');
      const guideBtn = document.querySelector('[data-act="home25"]');
      const rect = el => {
        if (!el) return null;
        const r = el.getBoundingClientRect();
        return { x: r.left, y: r.top, w: r.width, h: r.height, right: r.right, bottom: r.bottom, cx: r.left + r.width / 2 };
      };
      const vis = el => !!el && el.getClientRects().length > 0 && getComputedStyle(el).display !== 'none' && getComputedStyle(el).visibility !== 'hidden';
      const dupTipBefore = [...document.querySelectorAll('.tip291 > summary, .tip292 > summary')]
        .filter(vis)
        .filter(s => {
          const c = getComputedStyle(s, '::before').content;
          return c && c !== 'none' && c !== 'normal' && c !== '""';
        })
        .map(s => s.textContent.trim());
      const literalQ = [...document.querySelectorAll('summary')]
        .filter(vis)
        .filter(s => /^\?\s+/.test(s.textContent.trim()))
        .map(s => s.textContent.trim());
      // .flowcard は図の中の試験カード（中身そのもの）で、操作ボタンの装い方（アイコン）の対象ではない
      const noSvg = [...document.querySelectorAll('button:not(.flowcard), summary')]
        .filter(vis)
        .filter(e => !e.querySelector('svg'))
        .map(e => ({ id: e.id, cls: e.className, text: e.textContent.trim().slice(0, 40) }));
      const visibleH1 = [...document.querySelectorAll('#main h1')]
        .filter(el => {
          const r = el.getBoundingClientRect();
          return r.width > 2 && r.height > 2 && getComputedStyle(el).display !== 'none';
        })
        .map(el => el.textContent.trim());
      const legendVis = [...document.querySelectorAll('.diagramCanvas32 > .legend34, .flow21-legend')]
        .filter(el => {
          const r = el.getBoundingClientRect();
          return r.width > 0 && r.height > 0 && getComputedStyle(el).display !== 'none';
        })
        .map(el => el.className);
      return {
        vw: window.innerWidth,
        header: rect(header),
        headerVt: header ? getComputedStyle(header).viewTransitionName : '',
        sub: rect(sub),
        subVt: sub ? getComputedStyle(sub).viewTransitionName : '',
        left: rect(left),
        brand: rect(brand),
        title: rect(title),
        titleText: title?.textContent?.trim() || '',
        steps: rect(steps),
        row: rect(row),
        basketVis: vis(basket),
        basketText: basket?.textContent?.trim() || '',
        saveInHeader: !!(row && saveLabel && row.contains(saveLabel) && saveBtn && row.contains(saveBtn)),
        saveDupes: document.querySelectorAll('#saveLabel').length + document.querySelectorAll('#manualSave42').length,
        guideInHeader: !!(row && guideBtn && row.contains(guideBtn)),
        guideDupes: document.querySelectorAll('[data-act="home25"]').length,
        dupTipBefore,
        literalQ,
        noSvg,
        visibleH1,
        legendVis,
        flow75BarVis: vis(document.querySelector('.head .flow75Bar')),
        hasDiagramWorkspace: !!document.querySelector('.diagramWorkspace32'),
      };
    }''')


def run_viewport(browser, width, height, errors):
    tag = f'{width}x{height}'
    pg = browser.new_page(viewport={'width': width, 'height': height})
    pg.set_default_timeout(15000)
    pg.on('pageerror', lambda e: errors.append(f'{tag}: {e}'))
    pg.set_content(load_ui(UI / 'index.html').replace('<head>', HEAD, 1))
    pg.evaluate((R / 'mock/patch/demo_fixture.js').read_text(encoding='utf-8'))
    pg.evaluate('if(window.motion58)motion58.set("off")')
    pg.wait_for_timeout(200)

    before_d = pg.evaluate(SNAP_D)
    sub_heights = {}
    header_heights = {}
    step_centers = {}
    row_rights = {}

    for name, js, expected_title, expect_basket, hide_page_h1 in SCENES:
        pg.evaluate(js)
        if name == 'assets:edges':
            pg.wait_for_selector('.grouped40[data-layout40=ready]', timeout=20000)
        pg.wait_for_timeout(260)
        m = measure_scene(pg)

        sub_heights[name] = round(m['sub']['h'], 1)
        header_heights[name] = round(m['header']['h'], 1)
        step_centers[name] = round(m['steps']['cx'], 1)
        row_rights[name] = round(m['row']['right'], 1)

        check(m['headerVt'] == 'ft-header' and m['subVt'] == 'ft-sub',
              f'[{tag}] {name}: view-transition-name 分離 ({m["headerVt"]}, {m["subVt"]})')
        check(m['header']['y'] <= 1 and abs(m['sub']['y'] - m['header']['bottom']) <= 1.5,
              f'[{tag}] {name}: ヘッダーと帯が隙間なく配置 (header={m["header"]["bottom"]:.1f}, sub={m["sub"]["y"]:.1f})')
        check(m['left']['right'] <= m['steps']['x'] + 1 and m['steps']['right'] <= m['row']['x'] + 1 and m['row']['right'] <= width + 1,
              f'[{tag}] {name}: ヘッダー左・中央・右が重ならず収まる (L={m["left"]["right"]:.1f}, C={m["steps"]["x"]:.1f}-{m["steps"]["right"]:.1f}, R={m["row"]["x"]:.1f}-{m["row"]["right"]:.1f})')
        check(m['saveInHeader'] and m['saveDupes'] == 2 and m['guideInHeader'] and m['guideDupes'] == 1,
              f'[{tag}] {name}: 保存と開始ガイドがヘッダー右側に重複なく配置')
        check(m['basketVis'] == expect_basket,
              f'[{tag}] {name}: かご表示={m["basketVis"]} (期待={expect_basket})')
        if expect_basket:
            check('試験追加かご' in m['basketText'],
                  f'[{tag}] {name}: 試験追加かごの文言を維持 ({m["basketText"]})')
        check(m['titleText'] == expected_title and m['title']['x'] >= m['brand']['right'] - 1,
              f'[{tag}] {name}: FlowTrace 右側に題名「{expected_title}」(実際=「{m["titleText"]}」)')
        check(not m['dupTipBefore'] and not m['literalQ'],
              f'[{tag}] {name}: 重複 ? アイコンなし (before={m["dupTipBefore"]}, text={m["literalQ"]})')
        check(not m['noSvg'],
              f'[{tag}] {name}: 全表示ボタン・summary に SVG あり (欠損={m["noSvg"]})')
        if hide_page_h1:
            check(not m['visibleH1'],
                  f'[{tag}] {name}: 本文側に重複ページ題名 h1 が出ていない ({m["visibleH1"]})')
        else:
            check(len(m['visibleH1']) >= 1,
                  f'[{tag}] {name}: 試験実施の試験名 h1 は残る ({m["visibleH1"]})')
        if name == 'assets:edges':
            check(m['hasDiagramWorkspace'] and not m['legendVis'],
                  f'[{tag}] {name}: 画面遷移図の下の凡例を非表示 (vis={m["legendVis"]})')
        if name == 'assets:flows':
            check(m['flow75BarVis'], f'[{tag}] {name}: 業務遷移図の並べ替えバーが残る')
        if name == 'summary:flow':
            check(not m['legendVis'], f'[{tag}] {name}: シナリオの流れの凡例を非表示 (vis={m["legendVis"]})')

    sub_span = max(sub_heights.values()) - min(sub_heights.values())
    hdr_span = max(header_heights.values()) - min(header_heights.values())
    cx_span = max(step_centers.values()) - min(step_centers.values())
    rr_span = max(row_rights.values()) - min(row_rights.values())

    check(sub_span <= 1.0 and abs(min(sub_heights.values()) - 40.0) <= 1.5,
          f'[{tag}] 全画面で #sub の高さが一致 (範囲={sub_span:.1f}px, 値={set(sub_heights.values())})')
    check(hdr_span <= 1.0 and abs(min(header_heights.values()) - 52.0) <= 1.5,
          f'[{tag}] 全画面で header.top の高さが一致 (範囲={hdr_span:.1f}px, 値={set(header_heights.values())})')
    check(cx_span <= 2.0,
          f'[{tag}] 全画面で中央メニューの中心 X が一致 (範囲={cx_span:.1f}px, run={step_centers["run"]}, design={step_centers["design"]})')
    check(rr_span <= 2.0,
          f'[{tag}] 全画面でヘッダー右端が一致 (範囲={rr_span:.1f}px)')

    # 描き直し同士が呼び合って止まらない状態になっていないこと（何もしなければ画面は書き換わらない）
    pg.evaluate('setPage("assets");assetMenu31("flows")')
    pg.wait_for_timeout(800)
    churn = pg.evaluate('''() => new Promise(done => {
      let count = 0;
      const o = new MutationObserver(list => { count += list.length; });
      o.observe(document.body, { subtree: true, childList: true, attributes: true, characterData: true });
      setTimeout(() => { o.disconnect(); done(count); }, 600);
    })''')
    check(churn == 0, f'[{tag}] 操作していない間は画面を書き換え続けない (変更={churn})')

    after_d = pg.evaluate(SNAP_D)
    check(after_d == before_d, f'[{tag}] 画面を巡回しても保存データ D が変わらない')

    # 操作確認（1425x890 で実施）: 開始ガイド（保存と Ctrl+S は run_save_checks）
    if width == 1425:
        pg.evaluate('setPage("assets");assetMenu31("nodes")')
        pg.wait_for_timeout(150)
        pg.locator('header.top [data-act="home25"]').click()
        pg.wait_for_timeout(200)
        check(pg.evaluate('page === "design" && !!document.querySelector(".start25")'),
              f'[{tag}] ヘッダーの開始ガイドから開始ガイド画面を開ける')
        pg.locator('[data-act="dismiss25"]').click()
        pg.wait_for_timeout(150)

    pg.close()


# 保存の状態表示・かごの件数が長くなり、保存直後の演出も出ている一番幅を取る状態でも重なりを測る
OVERLAP_JS = r'''(worst) => {
  const q = s => document.querySelector(s), rc = e => e.getBoundingClientRect();
  const label = q('#saveLabel'), basket = q('#basketButton42');
  const text = [...basket.childNodes].find(n => n.nodeType === 3 && n.textContent.trim());
  const keep = [label.textContent, label.dataset.state, text?.textContent];
  if (worst) {
    label.textContent = '未保存の変更があります';
    label.dataset.state = 'pending';
    if (text) text.textContent = '試験追加かご 999';
  }
  const L = rc(q('#ftHeaderLeft')), C = rc(q('#ftSteps')), W = rc(q('header.top > .row'));
  const items = [...q('header.top > .row').children].map(rc).filter(r => r.width > 0);
  const out = {
    ok: L.right <= C.left + 1 && C.right <= W.left + 1 && W.right <= innerWidth + 1
      && items.every((r, i) => r.left >= C.right - 1 && (!i || r.left >= items[i - 1].right - 1)),
    detail: [L.right, C.left, C.right, W.left, W.right].map(v => Math.round(v)),
  };
  if (worst) {
    label.textContent = keep[0];
    if (keep[1]) label.dataset.state = keep[1]; else delete label.dataset.state;
    if (text) text.textContent = keep[2];
  }
  return out;
}'''

# 切り替えの閾値（999/1000・1280/1281・1480/1481・1640/1641）の前後と、以前重なった幅
WIDTHS = [860, 861, 999, 1000, 1001, 1100, 1190, 1191, 1192, 1240, 1241, 1279, 1280, 1281, 1366,
          1420, 1421, 1425, 1479, 1480, 1481, 1560, 1561, 1639, 1640, 1641, 1920]

SAVED_JS = r'''() => {
  const b = document.getElementById('manualSave42');
  const [a, c] = ['.ft-save-l1', '.ft-save-l2'].map(s => b.querySelector(s));
  return {
    saving: b.classList.contains('ft-saved'),
    display: getComputedStyle(b).display,
    // 2 つの表示は同じマスに重なる（演出の上下のずれは無視し、左右の位置で横並びを見分ける）
    stacked: !!a && !!c && Math.abs((a.offsetLeft + a.offsetWidth / 2) - (c.offsetLeft + c.offsetWidth / 2)) <= 1.5,
  };
}'''


def open_ui(browser, width, errors, tag):
    pg = browser.new_page(viewport={'width': width, 'height': 890})
    pg.set_default_timeout(15000)
    pg.on('pageerror', lambda e: errors.append(f'{tag}: {e}'))
    pg.set_content(load_ui(UI / 'index.html').replace('<head>', HEAD, 1))
    pg.evaluate((R / 'mock/patch/demo_fixture.js').read_text(encoding='utf-8'))
    pg.wait_for_timeout(300)
    return pg


def run_save_checks(browser, errors):
    """保存を実際に行い（演出あり）、保存の実行・演出中の形・重なりを確かめる。"""
    pg = open_ui(browser, 1425, errors, 'save')
    pg.evaluate('if(window.motion58)motion58.set("standard")')
    pg.evaluate('setPage("design")')
    pg.wait_for_timeout(600)
    for width in (1000, 1100, 1241, 1280, 1281, 1425, 1481, 1641):
        pg.set_viewport_size({'width': width, 'height': 890})
        for how in ('click', 'Control+s'):
            probe = f'hdr-save-{width}-{how}'
            pg.evaluate('v => { D.hdrProbe = v }', probe)
            stored = 'v => [...memHdr.values()].some(x => String(x).includes(v))'
            check(not pg.evaluate(stored, probe), f'[{width}] {how}: 操作前は未保存')
            if how == 'Control+s':
                # Ctrl+S は ux42.js が先に保存するため、保存直後の演出は出ない（今回の改修前から同じ）
                pg.keyboard.press(how)
                pg.wait_for_timeout(300)
                check(pg.evaluate(stored, probe), f'[{width}] {how}: 保存が実行される')
                o = pg.evaluate(OVERLAP_JS, False)
                check(o['ok'], f'[{width}] {how}: 保存後も重ならない ({o["detail"]})')
                continue
            pg.locator('#manualSave42').click()
            pg.wait_for_function('document.getElementById("manualSave42").classList.contains("ft-saved")', timeout=3000)
            pg.wait_for_timeout(300)
            check(pg.evaluate(stored, probe), f'[{width}] {how}: 保存が実行される')
            s = pg.evaluate(SAVED_JS)
            # 親が flex のため、inline-grid の計算値は grid になる
            check(s['saving'] and s['display'] in ('grid', 'inline-grid') and s['stacked'],
                  f'[{width}] {how}: 保存直後の 2 つの表示が重ねて配置される ({s})')
            for worst in (False, True):
                o = pg.evaluate(OVERLAP_JS, worst)
                check(o['ok'], f'[{width}] {how}: 保存直後も重ならない worst={worst} ({o["detail"]})')
            pg.wait_for_function('!document.getElementById("manualSave42").classList.contains("ft-savebtn")', timeout=5000)
            o = pg.evaluate(OVERLAP_JS, False)
            check(o['ok'], f'[{width}] {how}: 演出が終わった後も重ならない ({o["detail"]})')
    pg.close()


def run_width_checks(browser, errors):
    pg = open_ui(browser, 1425, errors, 'widths')
    pg.evaluate('if(window.motion58)motion58.set("off")')
    for scene in ('setPage("design")', 'setPage("assets");assetMenu31("edges")', 'setPage("summary")'):
        pg.evaluate(scene)
        pg.wait_for_timeout(1200)
        bad = []
        for width in WIDTHS:
            pg.set_viewport_size({'width': width, 'height': 890})
            pg.wait_for_timeout(100)
            for worst in (False, True):
                o = pg.evaluate(OVERLAP_JS, worst)
                if not o['ok']:
                    bad.append((width, worst, o['detail']))
        check(not bad, f'かごを表示する画面で {len(WIDTHS)} 幅とも重ならない: {scene} ({bad})')
    pg.close()


def run_state_checks(browser, errors):
    pg = open_ui(browser, 1425, errors, 'state')
    pg.evaluate('if(window.motion58)motion58.set("off")')

    # かごを開いたまま、かごの無い画面へ移って戻っても、勝手に開き直さない
    hidden = '!!document.getElementById("basketPanel42")?.hidden'
    for away, back in (('setPage("home42")', 'setPage("design")'),
                       ('setPage("assets");assetMenu31("nodes")', 'setPage("assets");assetMenu31("edges")')):
        pg.evaluate(back)
        pg.wait_for_timeout(300)
        pg.locator('#basketButton42').click()
        pg.wait_for_timeout(200)
        check(not pg.evaluate(hidden), f'かごを開ける: {back}')
        pg.evaluate(away)
        pg.wait_for_timeout(300)
        pg.evaluate(back)
        pg.wait_for_timeout(300)
        check(pg.evaluate(hidden), f'かごの無い画面から戻っても閉じたまま: {away}')
        pg.locator('#basketButton42').click()
        pg.wait_for_timeout(200)
        check(not pg.evaluate(hidden), f'戻った後は 1 回の操作で開ける: {back}')
        pg.locator('#basketButton42').click()

    visible_h1 = r'''() => [...document.querySelectorAll('#main h1')].filter(el => {
      const r = el.getBoundingClientRect();
      return r.width > 2 && r.height > 2;
    }).map(el => el.textContent.trim())'''

    # 設計の個別編集では、題名はヘッダーだけに出す
    pg.evaluate('setPage("design");selection=ordered()[0].c.id;detail30=true;render()')
    pg.wait_for_timeout(400)
    detail = pg.evaluate('!!document.querySelector(".workspace.detail30 > section > .head h1")')
    shown = pg.evaluate(visible_h1)
    title = pg.evaluate('document.getElementById("ftPageTitle").textContent.trim()')
    check(detail and title and title not in shown,
          f'設計の個別編集で題名が重複しない (header={title}, 本文={shown})')

    # 実施を「従来の画面で表示」にしても試験名が出る
    pg.evaluate('detail30=false;setPage("run")')
    pg.wait_for_timeout(400)
    # 「従来の画面で表示」と同じ端末設定（run73.js）に切り替える
    pg.evaluate('localStorage.setItem("run73.layout","0");render()')
    pg.wait_for_timeout(500)
    name = pg.evaluate('currentCase().name')
    shown = pg.evaluate(visible_h1)
    check(pg.evaluate('!!document.getElementById("r73Switch")'), '従来の実施画面に切り替わる')
    check(name in shown, f'従来の実施画面に試験名が出る (期待={name}, 本文={shown})')
    pg.close()


def main():
    launch_kwargs = {'args': ['--no-sandbox']}
    exe = shutil.which('chromium')
    if exe:
        launch_kwargs['executable_path'] = exe
    with sync_playwright() as p:
        browser = p.chromium.launch(**launch_kwargs)
        errors = []
        run_viewport(browser, 1425, 890, errors)
        run_viewport(browser, 1100, 890, errors)
        run_save_checks(browser, errors)
        run_width_checks(browser, errors)
        run_state_checks(browser, errors)
        check(not errors, f'JS エラー 0 件 ({errors})')
        browser.close()
    if failures:
        print(f'\n失敗 {len(failures)} 件:', flush=True)
        for item in failures:
            print(' -', item, flush=True)
        sys.exit(1)
    print('\n全項目 OK', flush=True)


if __name__ == '__main__':
    main()
