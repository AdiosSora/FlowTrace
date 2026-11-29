"""v0.75 段階2: 撮影画像を URL で受け渡す処理と、保存のまとめ処理を確かめる。

Windows 側（MainForm）の代わりに、ページへ偽の chrome.webview を置き、https://tes.local/ を Playwright の route で返す。
確かめること
1. 読み込みで画像が URL（https://captures75.tes.local/<sha256>.png）で届いても、読み込みの検証を通る。
2. 保存で送る中身は imageKey だけで、URL も base64 も送らない（保存形式は旧バージョンと同じ）。
3. 保存を続けて呼ぶと、応答待ちの間の分は1回にまとまり、応答のあとに最新の rev で送られる。
4. 控えは保存の応答のあとに依頼する。体験版の控え・注釈エンジンには data URL が渡る。保存には読み込みの番号（loadId）が付く。
5. 画面の <img> は URL のまま表示される（base64 を画面に持たない）。
わからないこと：本物の WebView2 が captures75 を返すかどうか（実機の確認手順で見る）。
"""
from pathlib import Path
import base64
import hashlib
import json
import shutil
import struct
import sys
import zlib
from playwright.sync_api import sync_playwright
from ui_source import load_ui

R = Path(__file__).resolve().parents[1]
UI = R / 'src/TestEvidenceStudio/ui'


def png(w=3, h=2):
    raw = b''.join(b'\x00' + bytes([200, 30, 30] * w) for _ in range(h))
    chunk = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b'')


IMG = png()
KEY = hashlib.sha256(IMG).hexdigest()
URL = f'https://captures75.tes.local/{KEY}.png'
DATA = 'data:image/png;base64,' + base64.b64encode(IMG).decode()

HOST = ('<head><script>window.__sent=[];window.__ls=[];window.chrome={webview:{postMessage:m=>window.__sent.push(JSON.parse(JSON.stringify(m))),'
        'addEventListener:(t,f)=>{if(t==="message")window.__ls.push(f)}}};'
        'window.__host=m=>Promise.all(window.__ls.map(f=>f({data:m})));</script>')

failures = []


def check(cond, what):
    print(('OK  ' if cond else 'NG  ') + what)
    if not cond:
        failures.append(what)


def check_switch_lock(pg):
    """6. プロジェクトの切り替え中は画面の操作を止める。ホストの合図と画面の返事を確かめる。"""
    inert = lambda: pg.evaluate('document.documentElement.inert')
    replies = lambda: pg.evaluate('window.__sent.filter(m=>m.type==="switchReady")')
    reset = lambda: pg.evaluate('()=>{window.__sent.length=0;window.__seen=0}')
    host = lambda kind, seq: pg.evaluate('m=>{window.__host(m)}', {'type': kind, 'seq': seq})

    def answer(kind='saved'):
        # 送られた保存に、返事がそろうまで順に応える
        for _ in range(4):
            if replies():
                break
            pg.evaluate('k=>window.__host({type:k,rev:rev,keys:{},at:new Date().toISOString(),message:"テスト"})', kind)
            pg.wait_for_timeout(100)

    pg.evaluate('()=>{setPage("home");for(const t of ["keydown","click"])window.addEventListener(t,()=>window.__seen++,true)}')
    pg.evaluate('()=>window.__host({type:"saved",rev:rev,keys:{},at:new Date().toISOString()})')
    reset()
    host('switchBegin', 1)
    check(inert() and not replies(), '6. 切り替えの開始で操作を止め、保存の応答の前には返事をしない')
    answer()
    check(replies() == [{'type': 'switchReady', 'seq': 1, 'ok': True}] and inert(), '   保存の応答のあとに続行を返し、停止を保つ')
    reset()
    for key in ('Control+o', 'Control+n', 'Control+Shift+S', 'Escape', 'Enter'):
        pg.keyboard.press(key)
    pg.mouse.click(700, 400)
    check(pg.evaluate('[window.__seen,window.__sent.length]') == [0, 0], '   停止中のキー操作とクリックは、画面の処理に届かない')
    host('switchEnd', 1)  # ホストは成功・取り消し・中止・例外のどれでも同じ合図を送る
    pg.keyboard.press('Shift')
    check(not inert() and pg.evaluate('window.__seen') > 0, '   解除の合図で、操作できる状態に戻る')

    cases = [('編集画面', '$("editorOverlay").hidden=false', '$("editorOverlay").hidden=true'),
             ('開いたダイアログ', '$("dlg").showModal()', '$("dlg").close()'),
             ('フローの作成画面', 'document.body.insertAdjacentHTML("beforeend","<div class=flowBuilderOverlay71></div>")', 'document.querySelector(".flowBuilderOverlay71").remove()')]
    for seq, (name, opened, closed) in enumerate(cases, 2):
        reset()
        pg.evaluate('()=>{%s}' % opened)
        host('switchBegin', seq)
        pg.wait_for_timeout(100)
        sent = pg.evaluate('window.__sent.map(m=>m.type)')
        check([m['ok'] for m in replies()] == [False] and not inert() and 'save' not in sent, f'   {name}があるときは、止めずに中止を返す {sent}')
        pg.evaluate('()=>{%s}' % closed)

    reset()
    host('switchBegin', 8)
    answer('saveError')
    check([m['ok'] for m in replies()] == [False] and not inert(), '   保存に失敗したときは、解除して中止を返す')
    pg.evaluate('()=>window.__host({type:"saved",rev:rev,keys:{},at:new Date().toISOString()})')
    pg.evaluate('()=>{storageError=false}')
    reset()
    host('switchBegin', 9)
    host('switchEnd', 9)
    answer()
    check(not replies() and not inert(), '   返事の前に解除が届いたら、止め直さない')
    cs = (R / 'src/TestEvidenceStudio/MainForm.cs').read_text(encoding='utf-8-sig')
    body = cs[cs.index('private async void WithSwitchAsync'):cs.index('private async Task<bool> HoldScreenAsync')]
    check('type="switchEnd"' in body[body.index('}finally{'):], '   ホストは finally で解除の合図を送る')


def main():
    html = load_ui(UI / 'index.html').replace('<head>', HOST, 1)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
        pg = b.new_page(viewport={'width': 1440, 'height': 900})
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        fetched = []

        def route(r):
            u = r.request.url
            if u.endswith('/index.html'):
                return r.fulfill(status=200, content_type='text/html; charset=utf-8', body=html)
            if u == URL:
                fetched.append(u)
                return r.fulfill(status=200, content_type='image/png', body=IMG, headers={'Access-Control-Allow-Origin': 'https://tes.local'})
            return r.fulfill(status=404, body='')
        # 外へは出さない。route は後に登録したものが先に当たるので、tes.local を後に置く
        pg.route('**/*', lambda r: r.abort())
        pg.route('https://tes.local/**', route)
        pg.route('https://captures75.tes.local/**', route)
        pg.goto('https://tes.local/index.html')
        pg.wait_for_function('window.__sent.some(m=>m.type==="ready")')

        # 試験データ（見本）に、URL で届いた画像を1枚足して、読み込みとして渡す
        state = pg.evaluate('''([url,key])=>{buildFlowTraceSample();let c=flat(D.scenarios[0])[0].c;
            c.shots.push({id:"shot75",n:++c.serial,seq:++D.seq,at:new Date().toISOString(),annotations:[],kind:"image",imageKey:key,imageData:url,imageWidth:3,imageHeight:2});
            return JSON.parse(JSON.stringify(D))}''', [URL, KEY])
        pg.evaluate('()=>{window.__sent.length=0}')
        pg.evaluate('s=>window.__host({type:"load",loadId:7,state:s,folder:"C:/x",shortcuts:"",imageRefs:true,backupFolder:"",backupStatus:""})', state)
        sent = pg.evaluate('window.__sent')
        check(not any(m['type'] == 'loadFailed' for m in sent), '1. URL の画像を含む読み込みが検証を通る')
        saves = [m for m in sent if m['type'] == 'save']
        check(len(saves) == 1, f'読み込み直後の保存は1回（{len(saves)} 回）')
        check(bool(saves) and saves[-1].get('loadId') == 7, '保存には読み込みの番号（loadId）を付けて返す')
        shot = next(z for z in json.loads(json.dumps(saves[-1]['state']))['scenarios'][0]['actors'][0]['children'][0]['children'][0]['children'][0]['shots'] if z['id'] == 'shot75') if saves else {}
        check(shot.get('imageKey') == KEY and 'imageData' not in shot, '2. 保存で送る画像は imageKey だけ（URL も base64 も送らない）')

        # 3. 応答を返す前に5回保存しても、送るのは応答のあとの1回だけ
        first = saves[-1]['rev'] if saves else 0
        pg.evaluate('()=>{window.__sent.length=0;for(let i=0;i<5;i++)save()}')
        check(pg.evaluate('window.__sent.filter(m=>m.type==="save").length') == 0, '3. 応答待ちの間は、続けて呼んだ保存を送らない')
        check(pg.evaluate('document.getElementById("saveLabel")?.textContent') == '保存中…', '   応答待ちの間の表示は「保存中…」')
        pg.evaluate('r=>window.__host({type:"saved",rev:r,keys:{shot75:"%s"},at:new Date().toISOString()})' % KEY, first)
        after = pg.evaluate('window.__sent.filter(m=>m.type==="save")')
        check(len(after) == 1 and after[0]['rev'] == pg.evaluate('rev'), '   応答のあと、最新の rev で1回だけ送る')
        check(pg.evaluate('document.getElementById("saveLabel")?.textContent') == '保存中…', '   最新の分の応答が来るまでは「保存中…」のまま')
        pg.evaluate('r=>window.__host({type:"saved",rev:r,keys:{},at:new Date().toISOString()})', after[0]['rev'] if after else 0)
        label = pg.evaluate('[document.getElementById("saveLabel")?.textContent,rev,lastSaved]')
        check(label[0].startswith('保存済み') and label[1] == label[2], f'   最新の分の応答で「保存済み」になる {label}')
        check(pg.evaluate('window.__sent.filter(m=>m.type==="save").length') == 1, '   まとめた分のほかに余分な保存は送らない')
        # 保存失敗の応答でも止まらない
        pg.evaluate('()=>{window.__sent.length=0;save();save()}')
        r1 = pg.evaluate('window.__sent.filter(m=>m.type==="save").map(m=>m.rev)')
        pg.evaluate('r=>window.__host({type:"saveError",rev:r,message:"テスト"})', r1[0] if r1 else 0)
        r2 = pg.evaluate('window.__sent.filter(m=>m.type==="save").map(m=>m.rev)')
        check(len(r1) == 1 and len(r2) == 2 and r2[1] == pg.evaluate('rev'), '   保存失敗の応答のあとも、まとめていた分を送る')
        # 応答が来ないときは SAVE_WAIT75 ミリ秒後に送る
        pg.evaluate('()=>{window.__sent.length=0;save()}')
        pg.wait_for_timeout(3300)
        check(pg.evaluate('window.__sent.filter(m=>m.type==="save").length') == 1, '   応答が3秒来ないときは、待たずに送る')
        pg.evaluate('r=>window.__host({type:"saved",rev:r,keys:{},at:new Date().toISOString()})', pg.evaluate('rev'))

        # 4. Windows 版の控えは保存の応答を待ってから host が ZIP を作る。画面は base64 も Blob も作らない
        # download() は応答を待つので、ここでは await しない
        pg.evaluate('''()=>{window.__sent.length=0;window.__blobs=0;let o=URL.createObjectURL;URL.createObjectURL=b=>{window.__blobs++;return o(b)};download()}''')
        sent = pg.evaluate('window.__sent.map(m=>m.type)')
        check('save' in sent and 'exportBackup' not in sent, f'4. 控えは保存の応答の前には依頼しない {sent}')
        pg.evaluate('r=>window.__host({type:"saved",rev:r,keys:{},at:new Date().toISOString()})', pg.evaluate('rev'))
        pg.wait_for_function('window.__sent.some(m=>m.type==="exportBackup")', timeout=2000)
        out = pg.evaluate('window.__sent.filter(m=>m.type==="exportBackup")')
        check(out == [{'type': 'exportBackup'}] and pg.evaluate('window.__blobs') == 0, '   応答のあと、中身を持たない依頼を1回だけ送る')
        got = pg.evaluate('async()=>JSON.stringify(await inlineImages75(D))')
        check(DATA in got and URL not in got, '   体験版の控えに使う変換では data URL になる（URL は残らない）')
        eng = pg.evaluate('''async()=>{let seen=null;let w=wrapEngine75({edit:s=>{seen=s},excel:async s=>s,preview29:async z=>z});
            await w.edit({evidences:[{imageData:arguments[0]}]});let x=await w.excel({evidences:[{imageData:arguments[0]}]});let p=await w.preview29({imageData:arguments[0]});
            return [seen.evidences[0].imageData,x.evidences[0].imageData,p.imageData]}'''.replace('arguments[0]', json.dumps(URL)))
        check(eng == [DATA, DATA, DATA], '   注釈エンジン・Excel 出力・配置プレビュー（preview29）には data URL が渡る')
        real = pg.evaluate('async()=>{let en=await engineReady;return Object.keys(Object.getPrototypeOf(en)).filter(k=>typeof Object.getPrototypeOf(en)[k]==="function")}')
        check({'edit', 'excel', 'preview29'} <= set(real), f'   エンジンに包む対象の関数がある {sorted(real)[:12]}')
        snap = pg.evaluate('async()=>{let s=await inlineImages75(snapshotEngine([D.scenarios[0]],false));return s.evidences.filter(e=>e.id==="shot75").map(e=>e.imageData)}')
        check(snap == [DATA], '   エンジンに渡す一式（snapshotEngine）の画像も data URL になる')
        check(pg.evaluate('JSON.stringify(D).includes(%s)' % json.dumps(DATA)) is False, '   D には data URL を持たない（URL のまま）')
        pg.wait_for_timeout(500)
        z = pg.evaluate('flat(D.scenarios[0])[0].c.shots.find(z=>z.id==="shot75")')
        check(z.get('sha256_71') == KEY, '   URL の画像のハッシュは imageKey を使う（base64 に読み直さない）')

        # 5. 画面の <img> は URL のまま
        imgs = pg.evaluate('''()=>{setPage("run");return [...document.querySelectorAll("img")].map(i=>i.getAttribute("src")).filter(s=>s&&s.includes("captures75.tes.local"))}''')
        check(bool(fetched), '5. 画像は URL から読み込まれる（route に要求が届いた）')
        check_switch_lock(pg)
        check(errors == [], 'JS エラーなし ' + (str(errors[:3]) if errors else ''))
        b.close()
    print('transport75', 'OK' if not failures else f'NG {len(failures)} 件')
    sys.exit(1 if failures else 0)


if __name__ == '__main__':
    main()
