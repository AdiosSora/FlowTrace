"""v0.75 段階6: 終了時の保存・撮影する範囲・文字認識の勧めを確かめる（画面の側）。

Windows 側（MainForm）の代わりに、ページへ偽の chrome.webview を置く（transport75.py と同じ方法）。
確かめること
1. Windows の終了（flushShutdown）で、未保存の分を保存し、保存の応答のあとに closeReady を返す。
   保存の応答を待っている間に来ても、保存は1つずつ送り、最後の保存の応答のあとに closeReady を返す。
   アプリの準備がまだのときは、すぐ closeReady を返す（終了を止めない）。
2. 撮影の依頼（delayCapture）に、撮影する範囲（mode）が付く。初期値はウィンドウ。
   「その他の証跡」で範囲を選ぶと端末（localStorage）に残り、次の依頼から使う。選んでもデータ D は変わらない。
3. 文字認識：確認観点の「」の文言が、その確認の証跡の画像の文字に見つかると「OK にしますか」と出る。
   全角・半角と空白の違いは無視する。見つからないとき・「」がないときは出ない。
   文字が届いても、勧めが出ても、データ D は変わらない。「OK にする」を押したときだけ判定が付く。
4. JS エラーなし。
C# の側（片付けの選び方）は native20（dotnet run）で確かめる。Windows の終了・範囲の指定・文字認識そのものは実機の確認手順で見る。
"""
from pathlib import Path
import shutil
import sys
from playwright.sync_api import sync_playwright
from ui_source import load_ui

R = Path(__file__).resolve().parents[1]
UI = R / 'src/TestEvidenceStudio/ui'
KEY = 'e' * 64
DOT = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=='
HOST = ('<head><script>window.__sent=[];window.__ls=[];window.chrome={webview:{postMessage:m=>window.__sent.push(JSON.parse(JSON.stringify(m))),'
        'addEventListener:(t,f)=>{if(t==="message")window.__ls.push(f)}}};'
        'window.__host=m=>Promise.all(window.__ls.map(f=>f({data:m})));</script>')
# 体験版（about:blank）には localStorage がないので、メモリで代わりにする（sound75.py と同じ）
MEM = ('<head><script>const mem75=new Map();Object.defineProperty(window,"localStorage",{value:{getItem:k=>mem75.has(k)?mem75.get(k):null,'
       'setItem:(k,v)=>mem75.set(k,String(v)),removeItem:k=>mem75.delete(k)}});</script>')
# 再開位置（画面の移動で変わる）を除いた D
PLAIN_D = '(()=>{let x=JSON.parse(JSON.stringify(D));delete x.resume25;if(x.project42)delete x.project42.resume;return JSON.stringify(x)})()'

failures = []


def check(cond, what):
    print(('OK  ' if cond else 'NG  ') + what, flush=True)
    if not cond:
        failures.append(what)


def sent(pg, kind):
    return pg.evaluate('k=>window.__sent.filter(m=>m.type===k)', kind)


def host_page(b, errors):
    html = load_ui(UI / 'index.html').replace('<head>', HOST, 1)
    pg = b.new_page(viewport={'width': 1440, 'height': 900})
    pg.set_default_timeout(8000)
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.route('**/*', lambda r: r.abort())
    pg.route('https://tes.local/**', lambda r: r.fulfill(status=200, content_type='text/html; charset=utf-8', body=html)
             if r.request.url.endswith('/index.html') else r.fulfill(status=404, body=''))
    pg.goto('https://tes.local/index.html')
    pg.wait_for_function('window.__sent.some(m=>m.type==="ready")')
    state = pg.evaluate('()=>{buildFlowTraceSample();return JSON.parse(JSON.stringify(D))}')
    pg.evaluate('s=>window.__host({type:"load",state:s,folder:"C:/x",shortcuts:"",imageRefs:true,backupFolder:"",backupStatus:""})', state)
    first = sent(pg, 'save')
    pg.evaluate('r=>window.__host({type:"saved",rev:r,keys:{},at:new Date().toISOString()})', first[-1]['rev'] if first else 0)
    return pg


def reply(pg, rev):
    pg.evaluate('r=>window.__host({type:"saved",rev:r,keys:{},at:new Date().toISOString()})', rev)


def test_shutdown(pg):
    pg.evaluate('()=>{window.__sent.length=0}')
    pg.evaluate('window.__host({type:"flushShutdown"})')
    s1 = sent(pg, 'save')
    check(len(s1) == 1 and not sent(pg, 'closeReady'), '1. 終了の知らせで保存を送り、応答まではまだ閉じない')
    reply(pg, s1[0]['rev'] if s1 else 0)
    check(len(sent(pg, 'closeReady')) == 1, '   保存の応答のあとに closeReady を返す')

    # 保存の応答待ちの間に終了の知らせが来たとき
    pg.evaluate('()=>{window.__sent.length=0;save()}')
    inflight = sent(pg, 'save')
    pg.evaluate('window.__host({type:"flushShutdown"})')
    check(len(sent(pg, 'save')) == 1, '   応答待ちの間は、2つ目の保存を同時に送らない')
    reply(pg, inflight[0]['rev'] if inflight else 0)
    after = sent(pg, 'save')
    check(len(after) == 2 and after[1]['rev'] == pg.evaluate('rev') and not sent(pg, 'closeReady'),
          '   1つ目の応答のあと、最新の分を送る（まだ閉じない）')
    reply(pg, after[-1]['rev'] if after else 0)
    check(len(sent(pg, 'closeReady')) == 1, '   最新の分の応答のあとに closeReady を返す')

    # 保存に失敗したときも、終了は止めない（closeFailed を返し、C# 側が閉じる）
    pg.evaluate('()=>{window.__sent.length=0}')
    pg.evaluate('window.__host({type:"flushShutdown"})')
    r = sent(pg, 'save')
    pg.evaluate('r=>window.__host({type:"saveError",rev:r,message:"テスト"})', r[0]['rev'] if r else 0)
    check(len(sent(pg, 'closeFailed')) == 1, '   保存に失敗したときは closeFailed を返す')

    pg.evaluate('()=>{window.__sent.length=0;hostReady=false}')
    pg.evaluate('window.__host({type:"flushShutdown"})')
    check(len(sent(pg, 'closeReady')) == 1 and not sent(pg, 'save'), '   準備がまだのときは、保存せずにすぐ closeReady を返す')
    pg.evaluate('hostReady=true')
    # 保存失敗の状態を戻す（次の試験の撮影は、保存失敗のあいだは受け付けないため）
    pg.evaluate('()=>{window.__sent.length=0;save()}')
    last = sent(pg, 'save')
    reply(pg, last[-1]['rev'] if last else 0)
    check(not pg.evaluate('storageError'), '   保存に成功すると、保存失敗の状態が戻る')


def test_mode(pg):
    pg.evaluate('()=>{localStorage.removeItem("flowtrace.captureMode");setPage("run")}')
    pg.locator('[data-act=capture26]').first.wait_for()
    pg.evaluate('()=>{window.__sent.length=0;nativeBusy=false}')
    pg.locator('[data-act=capture26]').first.click()
    pg.wait_for_timeout(100)
    req = sent(pg, 'delayCapture')
    check(len(req) == 1 and req[0].get('mode') == 'window', f'2. 撮影の依頼に範囲が付き、初期値はウィンドウ {req}')
    title = pg.locator('[data-act=capture26]').first.get_attribute('title')
    check('ウィンドウ' in (title or ''), f'   撮影ボタンの説明に今の範囲が出る（{title}）')
    before = pg.evaluate(PLAIN_D)
    pg.locator('[data-r73menu=ev]').first.click()
    sel = pg.locator('#captureMode75')
    check(sel.count() == 1 and sel.input_value() == 'window', '   「その他の証跡」に撮影する範囲の欄があり、ウィンドウが選ばれている')
    sel.select_option('region')
    check(pg.evaluate('localStorage.getItem("flowtrace.captureMode")') == 'region', '   選んだ範囲が端末に残る')
    check(pg.evaluate(PLAIN_D) == before, '   範囲を選んでも、データ D は変わらない')
    pg.evaluate('()=>{window.__sent.length=0;nativeBusy=false}')
    pg.evaluate('capture()')
    req = sent(pg, 'delayCapture')
    check(len(req) == 1 and req[0].get('mode') == 'region', '   次の撮影の依頼から、選んだ範囲を使う')
    pg.evaluate('()=>{localStorage.setItem("flowtrace.captureMode","toString");window.__sent.length=0;nativeBusy=false;capture()}')
    req = sent(pg, 'delayCapture')
    check(len(req) == 1 and req[0].get('mode') == 'window', '   端末の値が壊れていたら、ウィンドウで撮る')
    pg.evaluate('()=>{localStorage.removeItem("flowtrace.captureMode");nativeBusy=false}')


def test_ocr(b, errors):
    pg = b.new_page(viewport={'width': 1440, 'height': 900})
    pg.set_default_timeout(8000)
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.set_content(load_ui(UI / 'index.html').replace('<head>', MEM, 1))
    pg.evaluate((R / 'mock/patch/demo_fixture.js').read_text(encoding='utf-8'))
    pg.evaluate('setPage("run")')
    pg.locator('[data-act=judge26]').first.wait_for()
    # 確認観点の文を変えるときは、手順（steps23）の確認の文もそろえる（そろわないと OK を登録できない）
    pg.evaluate('()=>{window.setText=(c,i,t)=>{let old=c.expected[i].text;c.expected[i].text=t;for(const st of c.steps23||[])if(st.check===old)st.check=t}}')
    # 準備：今の確認観点に「」の文言を入れ、未判定にして、画像を1枚付ける（ここまでは試験の準備なので D が変わってよい）
    ok = pg.evaluate('''([key,dot])=>{let c=currentCase();let i=c.focus||0,e=c.expected[i];
        setText(c,i,"画面に「観察を書きとめました」と『ＯＢＳ－001』が表示される");delete e.result;
        let z=registerShot({kind:"image",imageKey:key,imageData:dot,imageWidth:1,imageHeight:1});render();return !!z}''', [KEY, DOT])
    check(ok, '3. 準備：確認観点に画像を付けた')
    check(pg.locator('.r73-ocr').count() == 0, '   文字が届く前は、勧めを出さない')
    before = pg.evaluate(PLAIN_D)

    pg.evaluate('k=>ocr75.receive({imageKey:k,text:"観察 を 書きとめ ました\\nOBS-001"})', KEY)
    pg.wait_for_timeout(50)
    box = pg.locator('.r73-ocr')
    check(box.count() == 1 and '観察を書きとめました' in box.inner_text() and 'OK にしますか' in box.inner_text(),
          '   文言がすべて見つかると「OK にしますか」と出る（空白と全角・半角の違いは無視）')
    check(pg.evaluate(PLAIN_D) == before, '   文字が届いて勧めが出ても、データ D は変わらない')

    pg.evaluate('k=>ocr75.receive({imageKey:k,text:"観察を書きとめました"})', KEY)
    pg.wait_for_timeout(50)
    check(pg.locator('.r73-ocr').count() == 0, '   文言の一部しか見つからないときは出さない')
    pg.evaluate('''()=>{let c=currentCase();setText(c,c.focus||0,"一覧が表示される");render()}''')
    pg.evaluate('k=>ocr75.receive({imageKey:k,text:"一覧が表示される"})', KEY)
    pg.wait_for_timeout(50)
    check(pg.locator('.r73-ocr').count() == 0, '   「」で囲んだ文言がない確認観点では出さない')
    check(pg.evaluate('ocr75.phrases("「あ」と「いう」")') == [{'show': 'いう', 'key': 'いう'}], '   1文字の文言は候補にしない')
    # 実機の確認で見つかった：Windows の文字認識は長音「ー」を「一」や「-」と読むことがあり、「フォルダー」が見つからなかった
    same = pg.evaluate('["新しいフォルダ一","新しいフォルダ-","新しいフォルダｰ","新しいフォルダ—"].map(t=>ocr75.norm(t)===ocr75.norm("新しいフォルダー"))')
    check(all(same), f'   長音「ー」の読み違い（一・-・ｰ・—）も同じ文字として比べる {same}')
    check(pg.evaluate('ocr75.norm("一覧")') == '一覧' and pg.evaluate('ocr75.norm("OBS-001")') == 'OBS-001',
          '   カタカナの後でない「一」と「-」はそのまま（一覧・OBS-001）')

    pg.evaluate('''()=>{let c=currentCase();setText(c,c.focus||0,"「観察を書きとめました」が出る");render()}''')
    pg.evaluate('k=>ocr75.receive({imageKey:k,text:"観察を書きとめました"})', KEY)
    pg.wait_for_timeout(50)
    pg.locator('.r73-ocr button').click()
    pg.wait_for_timeout(80)
    if pg.evaluate('!!document.querySelector("#dlg[open]")'):
        pg.locator('#dlg button[type=submit]').first.click()   # 証跡の確認が出る設定では、確認して OK にする
        pg.wait_for_timeout(80)
    res = pg.evaluate('(()=>{let c=currentCase();return c.expected.map(e=>e.result||"")})()')
    check('OK' in res, f'   「OK にする」を押すと判定が付く {res}')
    check(pg.locator('.r73-ocr').count() == 0, '   判定のあとは勧めを消す')
    pg.close()


def main():
    errors = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
        pg = host_page(b, errors)
        test_shutdown(pg)
        test_mode(pg)
        pg.close()
        test_ocr(b, errors)
        b.close()
    check(errors == [], 'JS エラーなし ' + (str(errors[:3]) if errors else ''))
    print('stage75_6', 'OK' if not failures else f'NG {len(failures)} 件')
    sys.exit(1 if failures else 0)


if __name__ == '__main__':
    main()
