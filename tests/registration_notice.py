"""登録・保存の通知が、その操作の保存結果を待つことを確かめる。"""
import json
import shutil
import sys

from playwright.sync_api import sync_playwright
from transport75 import HOST, IMG, UI
from ui_source import load_ui


failures = []


def check(ok, label):
    print(('OK  ' if ok else 'NG  ') + label, flush=True)
    if not ok:
        failures.append(label)


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
        pg = browser.new_page(viewport={'width': 1440, 'height': 900})
        pg.set_default_timeout(8000)
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        html = load_ui(UI / 'index.html').replace('<head>', HOST, 1)
        pg.route('**/*', lambda r: r.abort())
        pg.route('https://tes.local/**', lambda r: r.fulfill(
            status=200, content_type='text/html; charset=utf-8', body=html))
        pg.goto('https://tes.local/index.html')
        pg.wait_for_function('window.__sent.some(m=>m.type==="ready")')
        pg.evaluate('''() => {
          const state=buildFlowTraceSample();
          __host({type:'load',state,folder:'',shortcuts:'',imageRefs:true,backupFolder:'',backupStatus:''});
        }''')
        pg.wait_for_function('hostReady && D.scenarios.length > 0')
        pg.evaluate('''() => {
          motion58.set('off'); D.project42.interval=0; prefs26.auto='off';
          for(const {c} of D.scenarios.flatMap(flat)) {
            c.shots=[]; c.history=[]; c.pairs=[]; c.serial=0;
            for(const e of c.expected) { clearCheck17(e); e.links=[]; }
            if(c.steps23) for(const s of c.steps23) { s.kind='any'; s.phase=-1; }
          }
          sid=D.scenarios[0].id; selection=ordered()[0].c.id; setPage('run');
          const base=notify; window.__notices=[];
          notify=function(t) { __notices.push(String(t)); return base(t); };
          new MutationObserver(records=>{
            for(const record of records) for(const node of record.addedNodes)
              if(node.nodeType===1 && node.matches('.sonnerItem71')) {
                const text=node.querySelector('.sonnerText71').textContent;
                if(/ステップ）を保存しました|試験シナリオへ|から試験を/.test(text)) __notices.push(text);
              }
          }).observe(document.body,{childList:true,subtree:true});
        }''')

        def reply(ok, revision):
            pg.evaluate('''([ok,rev]) => __host(ok
              ? {type:'saved',rev,keys:{},at:new Date().toISOString()}
              : {type:'saveError',rev,message:'試験用の保存失敗'})''', [ok, revision])

        def settle(ok=True):
            # 返事の処理中に、注釈エンジンなどが追加の保存を要求する場合も送信分ごとに返す。
            for _ in range(10):
                pg.wait_for_function('!saveQueued75 || __sent.filter(m=>m.type==="save").at(-1)?.rev===rev')
                pending = pg.evaluate('''() => ({count:saveWaiters75.length,
                  revision:__sent.filter(m=>m.type==='save').at(-1)?.rev})''')
                if not pending['count']:
                    return
                reply(ok, pending['revision'])
                if pg.evaluate('saveWaiters75.length===0 && !saveQueued75'):
                    return
            raise AssertionError('保存の応答待ちが終わりません')

        def begin(clear_toasts=True):
            settle()
            pg.evaluate('''clearToasts => {
              __notices=[]; $('notice').innerHTML='';
              if(clearToasts) document.querySelectorAll('.sonnerItem71').forEach(n=>n.remove());
              railStatus16('');
            }''', clear_toasts)
            return pg.evaluate('rev')

        def verify(label, message, ok, before):
            check(pg.evaluate('rev') > before, label + '：今回の保存を要求する')
            check(not pg.evaluate('(s)=>__notices.some(t=>t.includes(s))', message),
                  label + '：保存の返事が来るまで完了を出さない')
            check(message not in (pg.locator('#railStatus16').text_content()
                                  if pg.locator('#railStatus16').count() else ''),
                  label + '：画像欄にも先に完了を出さない')
            settle(ok)
            notices = pg.evaluate('__notices')
            check(any(message in t for t in notices) == ok,
                  label + ('：成功した保存の完了を出す' if ok else '：保存失敗で完了を出さない'))
            if not ok:
                check(any('保存失敗' in t for t in notices), label + '：保存エラーを出す')
                # 次の操作の前に再保存を成功させる。
                pg.evaluate('() => { save(); }')
                settle()

        # 編集準備中・編集失敗後に、保存応答の前後で閉じても登録成功を誤通知しない。
        for editor_error in (False, True):
            for close_before_reply in (False, True):
                for ok in (False, True):
                    before = begin()
                    pg.evaluate('''async () => {
                      window.__noticeEngine=engineReady;
                      const en=await engineReady, waiting=Object.create(en);
                      waiting.edit=()=>new Promise((resolve,reject)=>{
                        window.__failNoticeEditor=()=>reject(Error('試験用の編集失敗'));
                      });
                      engineReady=Promise.resolve(waiting); autoAnnotate=false;
                    }''')
                    pg.locator('#imageFile').set_input_files({
                        'name': 'cancel.png', 'mimeType': 'image/png', 'buffer': IMG})
                    pg.wait_for_function('(r)=>rev>r && !imageBusy', arg=before)
                    if pg.locator('#editorOverlay').is_hidden():
                        pg.locator('.r73-shot[data-act=editShot]').last.click()
                    pg.wait_for_function("!$('editorWait').hidden && !!window.__failNoticeEditor")
                    label = '編集中断 ' + str((editor_error, close_before_reply, ok))
                    check('登録済み' not in pg.locator('#editorWaitMessage').text_content(),
                          label + '：保存待ちの編集画面で登録済みと言わない')
                    if editor_error:
                        pg.evaluate('() => { __failNoticeEditor(); }')
                        pg.wait_for_function("$('editorWaitMessage').textContent.includes('編集画面を開けませんでした')")
                        check('登録済み' not in pg.locator('#editorWaitMessage').text_content(),
                              label + '：編集失敗画面でも保存待ちは登録済みと言わない')
                    if close_before_reply:
                        pg.locator('#editorCancel').click()
                        check(not pg.evaluate('__notices.some(t=>t.includes("画像は登録済み"))'),
                              label + '：保存応答前に閉じても登録済みと言わない')
                        settle(ok)
                    else:
                        settle(ok)
                        check(('登録済み' in pg.locator('#editorWaitMessage').text_content()) == ok,
                              label + '：編集待機・失敗画面の登録状態は保存結果に従う')
                        pg.evaluate('__notices=[]')
                        pg.locator('#editorCancel').click()
                    check(pg.evaluate('__notices.some(t=>t.includes("画像は登録済み"))') == ok,
                          label + '：閉じた後も保存成功時だけ登録済みを通知する')
                    check(pg.locator('#editorOverlay').is_hidden(), label + '：編集を閉じる')
                    pg.evaluate('''() => {
                      engineReady=__noticeEngine; delete window.__failNoticeEditor;
                      autoAnnotate=true;
                    }''')
                    if not ok:
                        pg.evaluate('() => { save(); }')
                        settle()

        # 通常の画像ファイル選択から登録する。
        for ok in (False, True):
            before = begin()
            pg.locator('#imageFile').set_input_files({
                'name': 'evidence.png', 'mimeType': 'image/png', 'buffer': IMG})
            pg.wait_for_function('(r)=>rev>r && !imageBusy', arg=before)
            verify('画像 ' + str(ok), '画像を登録しました', ok, before)
            if pg.evaluate("!$('editorOverlay').hidden"):
                pg.evaluate("$('editorCancel').click()")

        # 複数選択のまとめた通知も、最後の画像を含む保存の返事を待つ。
        for ok in (False, True):
            before = begin()
            shots = pg.evaluate('currentCase().shots.length')
            pg.locator('#imageFile').set_input_files([
                {'name': name, 'mimeType': 'image/png', 'buffer': IMG}
                for name in ('first.png', 'second.png')])
            pg.wait_for_function('(n)=>!imageBusy && currentCase().shots.length===n+2', arg=shots)
            first = pg.evaluate('__sent.filter(m=>m.type==="save").at(-1).rev')
            check(first < pg.evaluate('rev'), '画像2枚：後の画像の保存は応答待ちにまとめる')
            reply(True, first)
            check(not pg.evaluate('__notices.some(t=>t.includes("2/2枚登録"))'),
                  '画像2枚：先の保存の成功ではまとめて完了を出さない')
            verify('画像2枚 ' + str(ok), '2/2枚登録', ok, before)

        # 読み込めない画像を含む場合は、読み込み件数と保存完了を区別する。
        for ok in (False, True):
            before = begin()
            pg.locator('#imageFile').set_input_files([
                {'name': 'valid.png', 'mimeType': 'image/png', 'buffer': IMG},
                {'name': 'broken.png', 'mimeType': 'image/png', 'buffer': b'broken'}])
            pg.wait_for_function('!imageBusy && dlg.open')
            check('登録しました' not in pg.locator('#dlg').text_content(),
                  '画像の一部失敗：結果画面も保存前に登録完了を出さない')
            verify('画像の一部失敗 ' + str(ok), '1/2枚登録', ok, before)
            pg.locator('#dlg [data-act=close]').first.click()

        before = begin()
        pg.locator('#imageFile').set_input_files([
            {'name': name, 'mimeType': 'image/png', 'buffer': b'broken'}
            for name in ('broken1.png', 'broken2.png')])
        pg.wait_for_function('!imageBusy && dlg.open')
        check(pg.evaluate('rev') == before, '画像の全件失敗：新たな保存はない')
        check(not pg.evaluate('__notices.some(t=>t.includes("0/2枚登録"))'),
              '画像の全件失敗：前回の保存成功で完了を出さない')
        pg.locator('#dlg [data-act=close]').first.click()

        # 新しい実施画面のデータ登録と判定ボタンを押す。
        for kind in ('table', 'text', 'file'):
            for ok in (False, True):
                pg.locator('[data-r73menu=ev]').click()
                pg.locator('[data-act=data26]').click()
                if kind == 'file':
                    pg.once('dialog', lambda d: d.accept())
                    before = begin()
                    pg.locator('#file13').set_input_files({
                        'name': 'evidence.bin', 'mimeType': 'application/octet-stream', 'buffer': b'evidence'})
                    pg.wait_for_function('!dlg.open')
                else:
                    pg.locator('#dlg [name=kind]').select_option(kind)
                    pg.locator('#dlg [name=raw]').fill('列\n値' if kind == 'table' else '確認用の文字')
                    before = begin()
                    pg.locator('#dialogform button[type=submit]').click()
                verify(kind + ' ' + str(ok), 'エビデンスを登録しました', ok, before)

        for result in ('OK', 'NG', '保留'):
            for ok in (False, True):
                before = begin()
                pg.locator('.r73-judge [data-result="' + result + '"]').click()
                if result != 'OK':
                    pg.locator('#dlg [name=reason]').fill('自動試験での確認')
                    pg.locator('#dialogform button[type=submit]').click()
                verify(result + ' ' + str(ok), result + ' を登録しました', ok, before)

        # 注釈画面の画像欄は実際のクリック経路で結ぶ。
        pg.locator('.r73-shot[data-act=editShot]').first.click()
        pg.wait_for_function("!$('editorOverlay').hidden && !$('imageRail16').hidden")
        for ok in (False, True):
            before = begin()
            pg.locator('.rail-connect16[data-rail-from]').first.click()
            pg.locator('.rail-thumb16').nth(1).click()
            verify('画面遷移 ' + str(ok), '画面遷移を登録しました', ok, before)
        pg.evaluate("$('editorCancel').click()")

        # 通常の設計画面の編集・変更を保存。
        pg.evaluate("setPage('design')")
        pg.locator('[data-act=flowEdit30]').click()
        check(pg.locator('#caseName').count() == 1, '設計の編集画面には caseName がある')
        for changed in (False, True):
            for ok in (False, True):
                if changed:
                    pg.locator('#action').fill('保存確認の操作 ' + str(ok))
                    pg.once('dialog', lambda d: d.accept())
                before = begin()
                pg.locator('[data-act=saveCase]').click()
                verify('確認ケース保存 ' + str((changed, ok)), '変更を保存しました', ok, before)

        # 分類管理の追加ボタンから、古い確認ケース追加も通常操作で到達する。
        pg.locator('[data-act=backFlow30]').click()
        pg.locator('.subMenu44 summary').click()
        pg.locator('[data-act=tree30]').click()
        parent = pg.evaluate('find(selection).parents[2].id')
        for ok in (False, True):
            pg.locator('[data-act=addChild][data-id="' + parent + '"]').click()
            pg.locator('#dlg [name=operation]').fill('追加する操作')
            pg.locator('#newRows291 .checkText291').fill('追加する確認')
            before = begin()
            pg.locator('#dialogform button[type=submit]').click()
            verify('確認ケース追加 ' + str(ok), '確認ケースを登録しました', ok, before)

        # 入力欄のない一覧から saveCase を直接呼ぶ古い経路。
        pg.locator('[data-act=backFlow30]').click()
        check(pg.locator('#caseName,[data-act=saveCase]').count() == 0,
              '通常の設計一覧には入力欄も確認ケース保存ボタンもない')
        for previous_ok in (False, True):
            pg.evaluate('() => { save(); }')
            settle(previous_ok)
            pg.evaluate('__notices=[]')
            before = pg.evaluate('rev')
            pg.evaluate("action({dataset:{act:'saveCase'}})")
            check(pg.evaluate('rev') == before and pg.evaluate('__notices.length') == 0,
                  '入力欄なし：前回の保存結果 ' + str(previous_ok) + ' で完了を出さない')

        # 分類の追加は、確認ケース追加とは別の登録処理を通る。
        pg.locator('.subMenu44 summary').click()
        pg.locator('[data-act=tree30]').click()
        actor = pg.evaluate('find(selection).parents[0].id')
        for ok in (False, True):
            pg.locator('[data-act=addChild][data-id="' + actor + '"]').click()
            pg.locator('#dlg [name=name]').fill('保存確認の画面 ' + str(ok))
            before = begin()
            pg.locator('#dialogform button[type=submit]').click()
            verify('分類追加 ' + str(ok), '追加しました', ok, before)

        # システム定義の階層一覧からグループと画面を追加する。
        pg.evaluate("setPage('assets'); assetMenu31('nodes')")
        for ok in (False, True):
            pg.locator('.hierNav48').get_by_role('button', name='機能グループ', exact=True).click()
            pg.locator('.hierHead48 button').filter(has_text='グループを追加').click()
            name = '保存確認のグループ ' + str(ok)
            pg.locator('#dlg [name=name]').fill(name)
            before = begin()
            pg.locator('#dialogform button[type=submit]').click()
            verify('グループ追加 ' + str(ok), '機能グループを追加しました', ok, before)
            pg.locator('.hierRow48').filter(has_text=name).get_by_role('button', name='開く ›').click()
            pg.locator('.hierHead48 button').filter(has_text='画面・確認先を追加').click()
            pg.locator('#dlg [name=name]').fill('保存確認の画面')
            before = begin()
            pg.locator('#dialogform button[type=submit]').click()
            verify('画面追加 ' + str(ok), '画面・確認先を追加しました', ok, before)

        # 業務フローのビルダーの保存と、保存して試験に追加する経路。
        pg.evaluate("assetMenu31('flows')")
        for to_test in (False, True):
            for ok in (False, True):
                pg.locator('#editFlowBuilder71').click()
                before = begin()
                pg.locator('.fbFoot71').get_by_role('button', name=(
                    '保存して試験シナリオへ追加' if to_test else '業務フローを保存'), exact=True).click()
                verify('ビルダー ' + str((to_test, ok)),
                       '試験シナリオへ' if to_test else 'ステップ）を保存しました', ok, before)
                if to_test:
                    check(any('試験を追加しました。' in t for t in pg.evaluate('__notices')) == ok,
                          'ビルダーから試験追加：通常の追加通知も保存結果を待つ ' + str(ok))

        # 保存後の通知にある「試験に追加」ボタンも、追加分の保存結果を待つ。
        for ok in (False, True):
            pg.locator('#editFlowBuilder71').click()
            begin()
            pg.locator('.fbFoot71').get_by_role('button', name='業務フローを保存', exact=True).click()
            settle()
            before = begin(clear_toasts=False)
            pg.locator('.sonnerActionBtn71').filter(has_text='試験に追加').click()
            verify('保存後に試験追加 ' + str(ok), 'から試験を', ok, before)

        # 業務フローを試験追加かごへ入れる通常のボタン。
        pg.locator('.flowList44 > summary').click()
        for ok in (False, True):
            before = begin()
            pg.locator('[data-act=single31]:visible').first.click()
            verify('かごへ追加 ' + str(ok), '件を試験追加かごへ追加しました', ok, before)

        # かご上限では今回の保存がない。前回の成功で完了にせず、入力を保持する。
        pg.evaluate('''() => {
          window.__basketBeforeCap=clone(ux42.basket());
          const seed=__basketBeforeCap[0];
          D.basket42=Array.from({length:500},(_,i)=>({...clone(seed),id:'cap-'+i}));
          save();
        }''')
        settle()
        pg.evaluate("action({dataset:{act:'nodeAction31',id:model31().nodes[0].id}})")
        for name, value in [('actor', '上限確認の担当者'), ('op', '上限確認の操作'), ('expect', '上限確認の期待結果')]:
            pg.locator('#assetForm312 [name=' + name + ']').fill(value)
        before = begin()
        sent = pg.evaluate('__sent.filter(m=>m.type==="save").length')
        pg.locator('#assetForm312 button[type=submit]').click()
        check(pg.evaluate('rev') == before and pg.evaluate('__sent.filter(m=>m.type==="save").length') == sent,
              '機能の試験追加・500件：保存要求は0回')
        check(pg.evaluate('ux42.basket().length') == 500,
              '機能の試験追加・500件：かごは増えない')
        check(not pg.evaluate('__notices.some(t=>/追加しました/.test(t))'),
              '機能の試験追加・500件：前回の保存成功で完了を出さない')
        check(pg.locator('#assetForm312 [name=op]').count() == 1 and
              pg.locator('#assetForm312 [name=op]').input_value() == '上限確認の操作' and
              pg.locator('#assetForm312 [name=actor]').input_value() == '上限確認の担当者' and
              pg.locator('#assetForm312 [name=expect]').input_value() == '上限確認の期待結果' and
              pg.evaluate('assetDirty312'),
              '機能の試験追加・500件：入力画面と未保存の入力を保持する')
        check(any('500件まで' in t for t in pg.evaluate('__notices')),
              '機能の試験追加・500件：上限を知らせる')

        # 公開APIも中止をfalseで返し、呼び出し元が成功と区別できる。
        result = pg.evaluate('''() => {
          const n=model31().nodes[0], d=transitionDef31(n,'担当者','','操作','期待結果','any');
          return ux42.addDefinition(n,d,'');
        }''')
        check(result is False, 'addDefinition：上限でfalseを返す')
        result = pg.evaluate('''() => {
          const busy=nativeBusy; nativeBusy=true;
          try { return ux42.addCandidates([clone(__basketBeforeCap[0])]); }
          finally { nativeBusy=busy; }
        }''')
        check(result is False, 'addCandidates：操作不可でfalseを返す')

        # 上限直前の成功では画面を戻し、その保存結果を待って完了を出す。
        for ok in (False, True):
            pg.evaluate('''() => {
              assetDirty312=false; D.basket42=D.basket42.slice(0,499);
              nodeAction31(model31().nodes[0].id);
              const base=ux42.addDefinition;
              window.__definitionBase=base;
              ux42.addDefinition=(...args)=>(window.__definitionResult=base(...args));
            }''')
            for name, value in [('actor', '担当者'), ('op', '追加する操作'), ('expect', '追加する期待結果')]:
                pg.locator('#assetForm312 [name=' + name + ']').fill(value)
            before = begin()
            pg.locator('#assetForm312 button[type=submit]').click()
            check(pg.evaluate('__definitionResult') is True, 'addDefinition：追加時にtrueを返す ' + str(ok))
            pg.evaluate('() => { ux42.addDefinition=__definitionBase; }')
            check(pg.evaluate('ux42.basket().length') == 500 and
                  pg.locator('#assetForm312 [name=op]').count() == 0,
                  '機能の試験追加・499件：追加後に一覧へ戻る ' + str(ok))
            verify('機能の試験追加 ' + str(ok), '試験追加かごに追加しました', ok, before)

        # 品質確認の追加ボタンも、中止後は再試行できる状態を保つ。
        pg.evaluate('''() => {
          const m=model31();
          m.edges.push({...clone(m.edges[0]),id:'cap-review-edge'});
          m.flows.push({...clone(m.flows[0]),id:'cap-review-flow',name:'上限確認の業務フロー'});
          ux52.showReview('未設計');
        }''')
        for kind in ('遷移', '業務フロー'):
            button = pg.locator('.reviewRow54[data-kind="' + kind + '"]').last.get_by_role('button', name='かごに追加')
            before = begin()
            button.click()
            check(pg.evaluate('rev') == before and pg.evaluate('ux42.basket().length') == 500,
                  '品質確認・' + kind + '：上限で保存・追加をしない')
            check(button.is_enabled(), '品質確認・' + kind + '：上限で追加ボタンを無効化しない')
            check(not pg.evaluate('__notices.some(t=>/追加しました/.test(t))'),
                  '品質確認・' + kind + '：上限で完了を出さない')
        pg.evaluate('''() => {
          D.basket42=__basketBeforeCap;
          const m=model31();
          m.edges=m.edges.filter(e=>e.id!=='cap-review-edge');
          m.flows=m.flows.filter(f=>f.id!=='cap-review-flow');
          setPage('assets'); assetMenu31('flows'); save();
        }''')
        settle()

        # 通知の全件点検で見つかった、画面メモ取込と複製・削除・復元も保存を待つ。
        pg.evaluate("assetMenu31('exchange')")
        for ok in (False, True):
            assets = pg.evaluate('''() => {
              const m=clone(model31());
              m.nodes.push({id:id(),group:'取込確認',target:id(),type:'画面',feature:'表示'});
              return {format:'KantanAssets',version:1,assets:m};
            }''')
            pg.locator('#assetFile312').set_input_files({
                'name': 'assets.json', 'mimeType': 'application/json',
                'buffer': json.dumps(assets).encode('utf-8')})
            pg.wait_for_function("!$('assetApply312').disabled")
            before = begin()
            pg.locator('#assetApply312').click()
            check(pg.evaluate('rev') > before, '定義取込：今回の保存を要求する ' + str(ok))
            check('反映しました' not in pg.locator('#assetImportReport312').text_content(),
                  '定義取込：結果欄も保存応答前に完了を出さない ' + str(ok))
            settle(ok)
            report = pg.locator('#assetImportReport312').text_content()
            check(('反映しました' in report) == ok, '定義取込：結果欄も保存成功時だけ完了を出す ' + str(ok))
            if not ok:
                check('保存できません' in report, '定義取込：結果欄に保存失敗を表示する')
                pg.evaluate('() => { save(); }')
                settle()

        for ok in (False, True):
            note = pg.evaluate('''() => ({id:id(),nodeId:model31().nodes[0].id,
              kind:'機能メモ',status:'参考',title:'保存確認のメモ',body:'内容',
              changeIds:[],imagePng:''})''')
            pg.locator('#noteFile34').set_input_files({
                'name': 'notes.json', 'mimeType': 'application/json',
                'buffer': json.dumps({'format': 'test-evidence-screen-notes',
                                      'version': 1, 'notes': [note]}).encode('utf-8')})
            pg.wait_for_function('dlg.open')
            before = begin()
            pg.locator('#dialogform button[type=submit]').click()
            verify('画面メモ取込 ' + str(ok), '1件を取り込みました', ok, before)

        for ok in (False, True):
            pg.evaluate("selection=ordered()[0].c.id; setPage('design'); copyBranch17(S(),selection)")
            before = begin()
            pg.locator('#dialogform button[type=submit]').click()
            verify('試験定義複製 ' + str(ok), '未実施の試験定義を複製しました', ok, before)
            pg.evaluate('deleteBranch17(S(),selection)')
            before = begin()
            pg.locator('#dialogform button[type=submit]').click()
            verify('ごみ箱移動 ' + str(ok), 'ごみ箱に移動しました', ok, before)
            before = begin()
            pg.evaluate('restore17(trash17().at(-1))')
            verify('ごみ箱復元 ' + str(ok), '復元しました。判定は必要に応じて再登録してください', ok, before)
            pg.locator('#dlg [data-act=close]').first.click()

        pg.evaluate("setPage('assets'); assetMenu31('flows')")
        # システム追加は追加後のバージョンの切替でもう一度保存する。
        for ok in (False, True):
            pg.locator('[data-act=s80addSystem]').click()
            pg.locator('#dlg [name=name]').fill('保存確認のシステム ' + str(ok))
            before = begin()
            pg.locator('#dialogform button[type=submit]').click()
            verify('システム追加 ' + str(ok), 'システムを追加しました', ok, before)
        for ok in (False, True):
            pg.locator('#s80menuButton').click()
            pg.locator('[data-act=s80newVersion]').click()
            pg.locator('#dlg [name=label]').fill('v' + str(2 + int(ok)) + '.0')
            before = begin()
            pg.locator('#dialogform button[type=submit]').click()
            verify('新しいバージョン ' + str(ok), '新しいバージョンを作りました', ok, before)
        check(not errors, 'JavaScript エラーなし ' + str(errors))
        browser.close()
    if failures:
        print(f'失敗 {len(failures)} 件')
        sys.exit(1)
    print('すべて成功')


if __name__ == '__main__':
    main()
