from pathlib import Path
import json
import sys
from playwright.sync_api import sync_playwright
from ui_source import load_ui

R = Path(__file__).resolve().parents[1]
UI = R / 'src/TestEvidenceStudio/ui'
HEAD = '''<head><script>window.__host={saved:null,initial:null,listeners:[]};
window.chrome=window.chrome||{};
Object.defineProperty(window.chrome,"webview",{configurable:true,value:{addEventListener:(t,f)=>{if(t==="message")__host.listeners.push(f)},removeEventListener(){},
postMessage:m=>{const x=JSON.parse(JSON.stringify(m));
 if(x.type==="ready")setTimeout(()=>__host.emit({type:"load",state:__host.initial,folder:"C:/tmp/keep",shortcuts:{}}),20);
 if(x.type==="save"){__host.saved=JSON.stringify(x.state);setTimeout(()=>__host.emit({type:"saved",rev:x.rev,keys:{},at:new Date().toISOString()}),40)}},
postMessageWithAdditionalObjects(){}}});
__host.emit=d=>{for(const f of __host.listeners)f({data:d})};</script>'''
META = ('uuid71', 'updatedAt71', 'updatedBy71')
SEED = '''(()=>{let m=clone(model31());m.flows[0].actions.forEach((a,i)=>{a.extra99={n:i,tag:'keep'};a.uuid71='u-'+i;a.updatedAt71='2026-01-01T00:00:00.000Z';a.updatedBy71='seed'});
let a=m.flows[0].actions;a[0].category='特殊な分類';a[0].phases[0].kind='table';a[1].views=['一覧'];a[1].pre='前提あり';a[2].dbMode='更新結果';
commit31(m,'seed')})()'''

failures = []


def check(ok, label, detail=''):
    print(('PASS ' if ok else 'FAIL ') + label + ('' if ok else f' {detail}'), flush=True)
    if not ok:
        failures.append(label)


def plain(x):
    if isinstance(x, dict):
        return {k: plain(v) for k, v in x.items() if k not in META}
    if isinstance(x, list):
        return [plain(v) for v in x]
    return x


def actions(pg):
    return pg.evaluate('JSON.parse(JSON.stringify(model31().flows[0].actions))')


def saved_actions(pg):
    return json.loads(pg.evaluate('__host.saved'))['assets31']['flows'][0]['actions']


def open_app(browser, errors):
    pg = browser.new_page(viewport={'width': 1440, 'height': 900})
    pg.set_default_timeout(6000)
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.on('dialog', lambda d: d.accept())
    pg.set_content(load_ui(UI / 'index.html').replace('<head>', HEAD, 1))
    pg.wait_for_timeout(600)
    pg.evaluate((R / 'mock/patch/demo_fixture.js').read_text(encoding='utf-8'))
    pg.wait_for_timeout(900)
    pg.evaluate(SEED)
    pg.wait_for_timeout(300)
    return pg


def builder(pg):
    pg.evaluate('ux71.openVisualFlowBuilder("flow1")')
    pg.locator('.flowBuilderOverlay71 .fbStepCard71').first.wait_for()
    pg.wait_for_timeout(200)
    return pg.locator('.flowBuilderOverlay71 .fbStepCard71')


def save_builder(pg, to_test=False):
    pg.locator('.fbFoot71 button', has_text='保存して試験シナリオへ追加' if to_test else '業務フローを保存').click()
    pg.wait_for_timeout(900)


def card_btn(cards, i, name):
    return cards.nth(i).locator('.fbStepTop71 button', has_text=name) if name in ('複製', '削除') else cards.nth(i).locator(f'.fbStepTop71 button[aria-label="{name}"]')


with sync_playwright() as p:
    browser = p.chromium.launch()
    errors = []

    pg = open_app(browser, errors)
    before = actions(pg)
    check([len(a['checks']) for a in before] == [3, 2, 1, 3, 1, 2], '準備: 確認観点の件数が 3,2,1,3,1,2', [len(a['checks']) for a in before])
    builder(pg)
    save_builder(pg)
    after = actions(pg)
    check([len(a['checks']) for a in after] == [3, 2, 1, 3, 1, 2], 'ビルダー: 無編集の保存で確認観点の件数が変わらない', [len(a['checks']) for a in after])
    check(plain(after) == plain(before), 'ビルダー: 無編集の保存で各操作の定義が深い比較で変わらない')
    check([a.get('uuid71') for a in after] == [a['uuid71'] for a in before], 'ビルダー: 無編集の保存で各操作の uuid71 が変わらない')
    check([a.get('updatedAt71') for a in after] == [a['updatedAt71'] for a in before], 'ビルダー: 無編集の保存で各操作の更新日時が変わらない')
    check(plain(saved_actions(pg)) == plain(before), 'ビルダー: 書き出したデータも元の定義のまま')
    pg.close()

    pg = open_app(browser, errors)
    before = actions(pg)
    cards = builder(pg)
    cards.nth(1).locator('label', has_text='確認観点').locator('input').fill('確定後に一覧へ戻る')
    save_builder(pg)
    after = actions(pg)
    want = json.loads(json.dumps(before[1]))
    want['checks'][0] = '確定後に一覧へ戻る'
    want['steps'][0]['check'] = '確定後に一覧へ戻る'
    check(plain(after[1]) == plain(want), 'ビルダー: 確認観点の1件目だけを直すと、その項目だけが変わる', (plain(after[1]), plain(want)))
    check(after[1]['uuid71'] == before[1]['uuid71'] and after[1]['updatedAt71'] != before[1]['updatedAt71'], 'ビルダー: 直した操作は uuid71 を保ち更新日時が進む')
    check(plain(after[:1] + after[2:]) == plain(before[:1] + before[2:]), 'ビルダー: 直していない操作は変わらない')
    pg.close()

    pg = open_app(browser, errors)
    before = actions(pg)
    cards = builder(pg)
    cards.nth(0).locator('label', has_text='担当').locator('input').fill('記録の当番')
    cards.nth(0).locator('label', has_text='実施内容').locator('input').fill('地点の名前で探す')
    save_builder(pg)
    after = actions(pg)
    want = json.loads(json.dumps(before[0]))
    want['actor'] = '記録の当番'
    want['action'] = '地点の名前で探す'
    for s in want['steps']:
        if s['operation'] == before[0]['action']:
            s['operation'] = '地点の名前で探す'
    check(plain(after[0]) == plain(want), 'ビルダー: 担当と実施内容を直すと、その項目と同じ操作文の手順だけが変わる', (plain(after[0]), plain(want)))
    check(plain(after[1:]) == plain(before[1:]), 'ビルダー: 担当・実施内容を直しても他の操作は変わらない')
    pg.close()

    pg = open_app(browser, errors)
    before = actions(pg)
    cards = builder(pg)
    card_btn(cards, 0, '下へ移動').click()
    pg.wait_for_timeout(200)
    card_btn(cards, 5, '複製').click()
    pg.wait_for_timeout(200)
    card_btn(cards, 3, '削除').click()
    pg.wait_for_timeout(600)
    pg.locator('.flowBuilderOverlay71 button', has_text='システム外業務を挟む').click()
    pg.wait_for_timeout(300)
    save_builder(pg)
    after = actions(pg)
    want = [before[1], before[0], before[2], before[4], before[5], before[5]]
    check(len(after) == 7 and plain(after[:6]) == plain(want), 'ビルダー: 並べ替え・削除・複製で各操作の元の定義が操作に付いて移る', ([a['action'] for a in before], [a['action'] for a in after]))
    check([a.get('uuid71') for a in after[:5]] == [a['uuid71'] for a in want[:5]], 'ビルダー: 並べ替えた操作は uuid71 を保つ')
    check(after[5].get('uuid71') not in {a['uuid71'] for a in before}, 'ビルダー: 複製した操作は別の uuid71 になる')
    check(len(after) == 7 and after[6].get('stepKind71') == 'manual' and len(after[6]['checks']) == 1, 'ビルダー: 追加したシステム外業務は新しい定義になる')
    pg.close()

    pg = open_app(browser, errors)
    before = actions(pg)
    cards = builder(pg)
    cards.nth(2).locator('label', has_text='証跡').locator('select').select_option('table')
    save_builder(pg)
    after = actions(pg)
    check(len(after[2]['checks']) == len(before[2]['checks']) and after[2].get('extra99') == before[2]['extra99'] and after[2]['dbMode'] == before[2]['dbMode'], 'ビルダー: 証跡を変えても確認観点と未知の項目は残る')
    check(all(s['kind'] == 'table' for s in after[2]['steps']), 'ビルダー: 証跡を変えると手順の証跡が変わる', after[2]['steps'])
    check(plain(after[:2] + after[3:]) == plain(before[:2] + before[3:]), 'ビルダー: 証跡を変えても他の操作は変わらない')
    pg.close()

    pg = open_app(browser, errors)
    pg.evaluate('''(()=>{let m=clone(model31()),a=m.flows[0].actions[0],s=a.steps[0];
a.checks=a.checks.slice(0,2);a.steps=[{...s,kind:'image'},{...s,check:a.checks[1]||s.check,kind:'file'}];commit31(m,'mixed')})()''')
    pg.wait_for_timeout(300)
    before = actions(pg)
    cards = builder(pg)
    cards.nth(0).locator('label', has_text='証跡').locator('select').select_option('table')
    save_builder(pg)
    after = actions(pg)
    check([s['kind'] for s in after[0]['steps']] == ['image', 'file'], 'ビルダー: 手順の証跡がまちまちな操作では、証跡を変えても手順の側を書き換えない', after[0]['steps'])
    check(after[0]['phases'] == before[0]['phases'] and after[0].get('min') == before[0].get('min'), 'ビルダー: 対応が決まらないときは段階と最小件数も変えない')
    check(plain(after[1:]) == plain(before[1:]), 'ビルダー: 証跡を変えても他の操作の同じ種別の手順は変わらない')
    warn = pg.locator('.sonnerItem71[data-kind=warn]', has_text='手順の側は変えていません')
    check(warn.count() == 1, 'ビルダー: 手順を変えなかったことを案内する')
    pg.close()

    pg = open_app(browser, errors)
    before = actions(pg)
    check(len(before[0]['steps']) == 3 and len({s['kind'] for s in before[0]['steps']}) == 1, '準備: 操作1は同じ証跡の手順が3件', before[0]['steps'])
    cards = builder(pg)
    cards.nth(0).locator('label', has_text='証跡').locator('select').select_option('file')
    save_builder(pg)
    after = actions(pg)
    check([s['kind'] for s in after[0]['steps']] == [s['kind'] for s in before[0]['steps']], 'ビルダー: 同じ証跡の手順が複数あると、証跡を変えても手順を一括で書き換えない', after[0]['steps'])
    check(after[0]['phases'] == before[0]['phases'] and after[0].get('min') == before[0].get('min') and after[0].get('category') == before[0].get('category'), 'ビルダー: 手順が複数のときは段階・最小件数・分類も変えない')
    check(plain(after[1:]) == plain(before[1:]), 'ビルダー: 手順が複数の操作の証跡を変えても他の操作は変わらない')
    warn = pg.locator('.sonnerItem71[data-kind=warn]', has_text='手順の側は変えていません')
    check(warn.count() == 1, 'ビルダー: 同じ証跡の手順が複数あるときは手順を変えなかったことを案内する')
    pg.close()

    pg = open_app(browser, errors)
    pg.evaluate('''(()=>{let m=clone(model31()),a=m.flows[0].actions[0];a.steps[1].sameOperation24=false;commit31(m,'twoops')})()''')
    pg.wait_for_timeout(300)
    before = actions(pg)
    check([s['operation'] for s in before[0]['steps']] == [before[0]['action']] * 3, '準備: 操作1は同じ操作文の別々の手順が複数', before[0]['steps'])
    cards = builder(pg)
    cards.nth(0).locator('label', has_text='実施内容').locator('input').fill('地点の名前で探す')
    save_builder(pg)
    after = actions(pg)
    check(after[0]['action'] == '地点の名前で探す', 'ビルダー: 同じ操作文の手順が別々に複数あっても実施内容は変わる', after[0]['action'])
    check(after[0]['steps'] == before[0]['steps'], 'ビルダー: 同じ操作文の手順が別々に複数あると、手順の操作文を一括で書き換えない', after[0]['steps'])
    check(plain(after[1:]) == plain(before[1:]), 'ビルダー: 実施内容を直しても他の操作は変わらない')
    warn = pg.locator('.sonnerItem71[data-kind=warn]', has_text='手順の側は変えていません')
    check(warn.count() == 1, 'ビルダー: 実施内容の手順が決まらないときは手順を変えなかったことを案内する')
    pg.close()

    pg = open_app(browser, errors)
    pg.evaluate('''(()=>{let m=clone(model31());m.flows[0].actions[1].steps=null;commit31(m,'nosteps')})()''')
    pg.wait_for_timeout(300)
    before = actions(pg)
    cards = builder(pg)
    cards.nth(1).locator('label', has_text='確認観点').locator('input').fill('確定後に一覧へ戻る')
    save_builder(pg)
    after = actions(pg)
    want = json.loads(json.dumps(before[1]))
    want['checks'][0] = '確定後に一覧へ戻る'
    check(plain(after[1]) == plain(want), 'ビルダー: 手順の無い操作で確認観点を直すと、確認観点だけが変わり手順は作らない', (plain(after[1]), plain(want)))
    check(plain(after[:1] + after[2:]) == plain(before[:1] + before[2:]), 'ビルダー: 確認観点を直しても他の操作は変わらない')
    check(pg.locator('.sonnerItem71[data-kind=error]').count() == 0, 'ビルダー: 確認観点を直して保存しても失敗しない')
    pg.close()

    pg = open_app(browser, errors)
    before = actions(pg)
    pg.evaluate('window.__ids=new Set(ordered().map(q=>q.c.id))')
    builder(pg)
    save_builder(pg, to_test=True)
    after = actions(pg)
    check(plain(after) == plain(before), '試験へ追加: 保存して試験へ追加しても定義が変わらない')
    added = pg.evaluate('ordered().filter(q=>!__ids.has(q.c.id)).map(q=>q.c.expected.length)')
    check(added == [3, 2, 1, 3, 1, 2], '試験へ追加: 追加した試験の確認観点の件数が元の定義と同じ', added)
    pg.close()

    pg = open_app(browser, errors)
    before = actions(pg)
    pg.evaluate('editFlow312("flow1")')
    pg.locator('#flowRows312 [data-row]').first.wait_for()
    pg.locator('#assetForm312 button[type=submit]').click()
    pg.wait_for_timeout(800)
    after = actions(pg)
    check(plain(after) == plain(before), '表で編集: 無編集の保存で各操作の定義が変わらない')
    pg.close()

    pg = open_app(browser, errors)
    pg.evaluate('setPage("design")')
    pg.wait_for_timeout(500)
    sc_before = pg.evaluate('JSON.parse(JSON.stringify(D.scenarios))')
    pg.keyboard.press('Shift+T')
    pg.locator('tr[data-row41]').first.wait_for()
    pg.locator('dialog[open] button', has_text='保存').last.click()
    pg.wait_for_timeout(800)
    sc_after = pg.evaluate('JSON.parse(JSON.stringify(D.scenarios))')
    check(plain(sc_after) == plain(sc_before), '表編集(Shift+T): 無編集の保存で試験が変わらない')
    pg.close()

    check(not errors, 'ページの例外がない', errors[:3])
    browser.close()

print(f'失敗 {len(failures)} 件', failures)
sys.exit(1 if failures else 0)
