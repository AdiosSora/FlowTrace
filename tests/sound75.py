"""v0.75 段階5: 効果音（初期値はオフ）を確かめる。

確かめること
1. 初期値は「なし」。判定を付けても音は鳴らない。
2. 「表示・操作設定」に効果音の欄があり、選ぶと端末（localStorage）に残る。設定を変えてもプロジェクトのデータ D は変わらない。
3. 「標準」にすると、OK・NG・保留で違う音が鳴る。証跡を登録したときも鳴る。
4. 「試しに鳴らす」は、保存する前の選択で鳴らし、設定は変えない。
5. JS エラーなし。
"""
from pathlib import Path
import json
import shutil
import sys
from playwright.sync_api import sync_playwright
from ui_source import load_ui

R = Path(__file__).resolve().parents[1]
UI = R / 'src/TestEvidenceStudio/ui'
# localStorage と、音を出す代わりに数えるだけの AudioContext
HEAD = ('<head><script>const mem75=new Map();Object.defineProperty(window,"localStorage",{value:{getItem:k=>mem75.has(k)?mem75.get(k):null,'
        'setItem:(k,v)=>mem75.set(k,String(v)),removeItem:k=>mem75.delete(k)}});'
        'window.__osc75=[];class FakeParam{setValueAtTime(){}exponentialRampToValueAtTime(){}};'
        'class FakeNode{constructor(){this.gain=new FakeParam();this.frequency={value:0}}connect(n){return n||this}start(){window.__osc75.push(this.frequency.value)}stop(){}};'
        'window.AudioContext=class{constructor(){this.state="running";this.currentTime=0;this.destination={}}createOscillator(){return new FakeNode()}createGain(){return new FakeNode()}resume(){return Promise.resolve()}};'
        '</script>')

failures = []


def check(cond, what):
    print(('OK  ' if cond else 'NG  ') + what, flush=True)
    if not cond:
        failures.append(what)


def judge(pg, result):
    pg.evaluate('()=>{window.__osc75=[]}')
    pg.locator(f'[data-act=judge26][data-result="{result}"]').first.click()
    pg.wait_for_timeout(80)
    osc = pg.evaluate('window.__osc75')
    # NG・保留では理由を入れる画面が開くことがあるので閉じる
    if pg.evaluate('!!document.querySelector("#dlg[open]")'):
        pg.evaluate('document.getElementById("dlg").close()')
    return osc


def main():
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
        pg = b.new_page(viewport={'width': 1440, 'height': 900})
        pg.set_default_timeout(8000)
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.set_content(load_ui(UI / 'index.html').replace('<head>', HEAD, 1))
        pg.evaluate((R / 'mock/patch/demo_fixture.js').read_text(encoding='utf-8'))
        check(pg.evaluate('typeof window.sound75==="object"'), '読み込み: sound75 がある')

        # 1. 初期値はなし
        check(pg.evaluate('sound75.level') == 'off', '1. 初期値は「なし」')
        pg.evaluate('setPage("run")')
        pg.locator('[data-act=judge26]').first.wait_for()
        check(judge(pg, 'OK') == [], '   「なし」のとき、判定を付けても鳴らない')

        # 2. 設定画面
        pg.locator('#settings').click()
        pg.locator('#prefs43').wait_for()
        before = pg.evaluate('JSON.stringify(D)')   # 設定ページへ移ると再開位置（resume.page）が変わるので、その後を基準にする
        pg.locator('#prefs43').click()
        sel = pg.locator('dialog [name=sound75]')
        check(sel.count() == 1 and sel.input_value() == 'off', '2. 「表示・操作設定」に効果音の欄があり、「なし」が選ばれている')

        # 4. 試しに鳴らす（保存前）
        sel.select_option('standard')
        pg.evaluate('()=>{window.__osc75=[]}')
        pg.locator('dialog [data-sound75-try]').click()
        pg.wait_for_timeout(50)
        check(len(pg.evaluate('window.__osc75')) > 0 and pg.evaluate('sound75.level') == 'off',
              '4. 「試しに鳴らす」は選んだ音量で鳴り、保存前は設定を変えない')
        check(pg.evaluate('document.querySelector("dialog[open]")') is not None, '   「試しに鳴らす」で設定画面は閉じない')

        pg.locator('#dlg button[type=submit]').click()
        pg.wait_for_timeout(100)
        check(pg.evaluate('sound75.level') == 'standard' and pg.evaluate('localStorage.getItem("ux75.sound")') == 'standard',
              '   適用すると「標準」が端末に残る')
        check(pg.evaluate('JSON.stringify(D)') == before, '   設定を変えても、プロジェクトのデータ D は変わらない')

        # 3. 判定ごとの音
        pg.evaluate('setPage("run")')
        pg.locator('[data-act=judge26]').first.wait_for()
        sounds = {}
        for r in ('OK', '保留', 'NG'):   # NG は理由を入れる画面が開くので最後にし、閉じる
            sounds[r] = judge(pg, r)

        check(all(sounds.values()), f'3. OK・NG・保留で音が鳴る {sounds}')
        check(len({json.dumps(v) for v in sounds.values()}) == 3, '   3つの判定で違う音になる')
        shot = pg.evaluate('''()=>{window.__osc75=[];let c=currentCase();if(!c)return null;let n=c.shots.length;
            let z=registerShot({src:'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==',name:'t.png'});
            return {added:c.shots.length>n,osc:window.__osc75.length}}''')
        check(shot is not None and (not shot['added'] or shot['osc'] > 0), f'   証跡を登録すると鳴る {shot}')
        pg.evaluate('sound75.set("off")')
        check(judge(pg, 'OK') == [], '   「なし」に戻すと鳴らない')
        check(errors == [], 'JS エラーなし ' + (str(errors[:3]) if errors else ''))
        b.close()
    print('sound75', 'OK' if not failures else f'NG {len(failures)} 件')
    sys.exit(1 if failures else 0)


if __name__ == '__main__':
    main()
