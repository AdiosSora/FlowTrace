"""F8 の確認待ち・二重押下・登録先変更を、Windows との通信も含めて確認する。"""
import sys
from playwright.sync_api import TimeoutError, sync_playwright
from transport75 import HOST, DATA, UI
from ui_source import load_ui


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        pg = browser.new_page(viewport={'width': 1425, 'height': 890})
        errors, dialogs = [], []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.on('dialog', lambda d: (dialogs.append(d.type), d.dismiss()))
        html = load_ui(UI / 'index.html').replace('<head>', HOST, 1)
        pg.route('**/*', lambda r: r.abort())
        pg.route('https://tes.local/**', lambda r: r.fulfill(
            status=200, content_type='text/html; charset=utf-8', body=html))
        pg.goto('https://tes.local/index.html')
        pg.evaluate("() => { buildFlowTraceSample(); __host({type:'load',state:D,folder:'',shortcuts:''}); }")
        pg.evaluate('''() => {
          motion58.set('rich'); prefs26.auto='off';
          sid=D.scenarios[0].id; selection=ordered()[0].c.id; setPage('run');
          const c=currentCase(); c.shots=[]; c.serial=0; c.pairs=[];
          if(c.expected.length<2)c.expected.push({...clone(c.expected[0]),id:id(),text:'次の確認'});
          c.expected.forEach(e=>{e.links=[];clearCheck17(e)});
          c.steps23=c.expected.map(e=>({check:e.text,operation:c.action,kind:'table',phase:-1,phaseName:''}));
          chooseStep23(c,0); render(); window.__origin45=c; window.__token45=captureContext();
          window.__effects45=[];
          new MutationObserver(records=>records.forEach(r=>r.addedNodes.forEach(n=>{
            if(n.nodeType===1&&n.matches('.ft-vf,.ft-flash,.ft-shot-fly,.ft-shot-new'))__effects45.push(n.className);
          }))).observe(document.body,{childList:true,subtree:true});
          __sent=[];
        }''')

        def start(request=1, transition=False, mode='window'):
            pg.evaluate('''([request,transition,mode]) => {
              __host({type:'captureCheck',request,transition,mode,token:captureContext()});
            }''', [request, transition, mode])

        def answer(ok=True):
            pg.evaluate('''ok=>{__host({type:'captureAnswer',id:captureQuestion45.id,ok});}''', ok)

        def unchanged():
            return pg.evaluate("__origin45.shots.length===0 && !__sent.some(m=>m.type==='save')")

        start()
        pg.wait_for_function('!!captureQuestion45 && dlg.open')
        assert unchanged(), '確認前に登録・保存しない'
        assert pg.evaluate("!__sent.some(m=>m.type==='captureDecision'&&m.ok)"), '確認前に撮影を許可しない'
        assert pg.evaluate("__sent.some(m=>m.type==='capturePrompt'&&m.message.length>0)"), '確認開始時に非空の capturePrompt を送る'
        start(2)
        pg.keyboard.press('F8')
        pg.keyboard.press('Control+Shift+F8')
        assert pg.locator('#captureText45').count() == 1 and unchanged(), '二重 F8 で確認や登録を増やさない'
        pg.evaluate("() => { __host({type:'captureAnswer',id:'古い返答',ok:true}); }")
        assert pg.locator('#captureText45').is_visible() and unchanged()
        answer(False)
        pg.wait_for_function('!captureQuestion45')
        assert unchanged() and not pg.evaluate("__sent.some(m=>m.type==='captureDecision'&&m.ok)"), 'キャンセルは撮影しない'
        assert pg.evaluate("__sent.some(m=>m.type==='capturePrompt'&&m.message==='')"), '確認終了時に空本文の capturePrompt を送る'

        start(3)
        pg.wait_for_function('!!captureQuestion45 && dlg.open')
        pg.keyboard.press('Escape')
        pg.wait_for_function('!captureQuestion45')
        assert unchanged(), 'Esc は撮影しない'

        # 工程の変更を単独で確かめられるように、工程を2つにしておく。
        pg.evaluate("() => { const c=__origin45; if(c.phases.length<2)c.phases.push({...clone(c.phases[0]),id:id()}); c.phase=0; }")
        # 撮影先の変更は1つずつ確かめる。ほかの値を足して変えると、解除されない不具合が隠れる。
        for change in ('page', 'case', 'check', 'phase', 'project'):
            pg.evaluate("() => { selection=__origin45.id; setPage('run'); chooseStep23(currentCase(),0); currentCase().phase=0; render(); __sent=[]; }")
            start(4)
            pg.wait_for_function('!!captureQuestion45 && dlg.open')
            moved = pg.evaluate('''change=>{
              const before={c:currentCase(),focus:currentCase().focus||0,phase:activePhase13().id,project:D,token:captureContext()};
              window.__oldQuestion45=captureQuestion45.id;
              if(change==='page')setPage('design');
              if(change==='case'){selection=ordered()[1].c.id;render()}
              if(change==='check'){currentCase().focus=1;render()}
              if(change==='phase'){currentCase().phase=1;render()}
              // 中の項目は同じオブジェクトのまま、プロジェクトだけを別にする（ほかの照合で解除されないように）
              if(change==='project'){D={...D};render()}
              return {page:page!=='run',case:currentCase()?.id!==before.c.id,
                check:(currentCase()?.focus||0)!==before.focus,
                phase:activePhase13()?.id!==before.phase,project:D!==before.project,
                caseObject:currentCase()!==before.c,token:captureContext()!==before.token};
            }''', change)
            assert moved[change], change + ' が実際に変わる'
            if change in ('check', 'phase'):
                assert [k for k, v in moved.items() if v and k not in ('caseObject', 'token')] == [change], change + ' だけが変わる: ' + str(moved)
            if change == 'project':
                assert [k for k, v in moved.items() if v] == [change], change + ' だけが変わる: ' + str(moved)
            try:
                pg.wait_for_function('!captureQuestion45', timeout=5000)
            except TimeoutError:
                raise AssertionError(change + ' を変えても確認待ちが解除されない')
            pg.evaluate("() => { __host({type:'captureAnswer',id:__oldQuestion45,ok:true}); }")
            assert unchanged(), change + ' 変更後の返答は登録しない'
            # 次の試験は同じオブジェクトを使う。
            pg.evaluate("() => { __origin45=D.scenarios.flatMap(flat).find(q=>q.c.id===__origin45.id).c; }")

        pg.evaluate("() => { selection=__origin45.id;setPage('run');chooseStep23(currentCase(),0);__sent=[]; }")
        start(9)
        pg.wait_for_function('!!captureQuestion45 && dlg.open')
        pg.locator('#dialogform button[type=submit]').click()
        pg.wait_for_function("__sent.some(m=>m.type==='captureDecision'&&m.request===9&&m.ok)")
        assert unchanged(), '許可だけでは画像登録・保存しない'
        pg.evaluate('''data=>{__host({type:'capture',request:9,token:captureContext(),imageData:data,width:3,height:2,source:'window'});}''', DATA)
        pg.wait_for_function('__origin45.shots.length===1')
        assert pg.evaluate("__sent.filter(m=>m.type==='captureAccepted').length===1"), '許可後の登録は1枚'
        assert pg.evaluate('!dlg.open && !captureQuestion45')
        pg.wait_for_function("__sent.some(m=>m.type==='save')")
        pg.evaluate("() => { __host({type:'saved',rev,keys:{},at:new Date().toISOString()}); }")
        pg.wait_for_function("__sent.some(m=>m.type==='captureNotice'&&m.message.includes('画像を登録'))")
        assert pg.evaluate('__effects45.length===0'), '撮影の動きを作らない'
        pg.evaluate("() => { __sent=[]; }")
        start(10, True)
        pg.wait_for_function('!!captureQuestion45 && dlg.open')
        assert pg.evaluate("!__sent.some(m=>m.type==='captureDecision'&&m.ok)"), '遷移撮影も返答待ち'
        answer(False)
        pg.wait_for_function('!captureQuestion45')
        assert pg.evaluate('__origin45.shots.length===1'), '遷移撮影取消で画像を増やさない'
        start(11, True)
        pg.wait_for_function('!!captureQuestion45 && dlg.open')
        answer()
        pg.wait_for_function("__sent.some(m=>m.type==='captureDecision'&&m.request===11&&m.ok)")
        pg.evaluate('''data=>{__host({type:'capture',request:11,transition:true,token:captureContext(),imageData:data,width:3,height:2,source:'window'});}''', DATA)
        pg.wait_for_function('__origin45.shots.length===2')
        assert pg.evaluate('__origin45.pairs.length===1 && !dlg.open'), '許可後に遷移先を1枚だけ登録する'
        stale = pg.evaluate('''() => {
          const token=captureContext();selection=ordered()[1].c.id;render();
          return {token,count:D.scenarios.flatMap(flat).reduce((n,q)=>n+q.c.shots.length,0)};
        }''')
        pg.evaluate('''([token,data])=>{__host({type:'capture',token,imageData:data,width:3,height:2,source:'window'});}''', [stale['token'], DATA])
        assert pg.evaluate('D.scenarios.flatMap(flat).reduce((n,q)=>n+q.c.shots.length,0)') == stale['count'], '遅れた画像は別項目へ登録しない'

        # 複数画像は1枚ずつ返答と登録を待つ。取消と画面移動でも待機を残さない。
        pg.evaluate("() => {selection=__origin45.id;setPage('run');chooseStep23(currentCase(),0);autoAnnotate=false;}")

        def import_images(count):
            pg.evaluate('''([data,count])=>{
              const bytes=Uint8Array.from(atob(data.split(',')[1]),c=>c.charCodeAt(0));
              window.__batchDone45=false;
              window.__batch45=imagesFile17(Array.from({length:count},(_,i)=>new File([bytes],`image-${i}.png`,{type:'image/png'}))).then(()=>{__batchDone45=true});
            }''', [DATA, count])

        before = pg.evaluate('__origin45.shots.length')
        import_images(3)
        for i in range(3):
            pg.wait_for_function('!!captureQuestion45 && dlg.open')
            assert pg.evaluate('imageBusy && !__batchDone45 && !!captureQuestion45'), f'画像{i+1}: 確認中は取り込みを完了扱いにしない'
            assert pg.evaluate('__origin45.shots.length') == before + i
            pg.locator('#dialogform button[type=submit]').click()
        pg.wait_for_function('__batchDone45 && !imageBusy && !captureQuestion45')
        assert pg.evaluate('__origin45.shots.length') == before + 3
        assert not pg.evaluate('dlg.open'), '成功時は結果画面で確認を上書きしない'

        before = pg.evaluate('__origin45.shots.length')
        import_images(2)
        pg.wait_for_function('!!captureQuestion45 && dlg.open')
        answer(False)
        pg.wait_for_function('!!captureQuestion45 && dlg.open')
        answer()
        pg.wait_for_function('__batchDone45 && !imageBusy && !captureQuestion45')
        assert pg.evaluate('__origin45.shots.length') == before + 1, '取消画像を数えず、次の画像の返答を待つ'
        assert '1/2' in pg.locator('#dlg').inner_text()
        pg.evaluate('dlg.close()')

        before = pg.evaluate('__origin45.shots.length')
        import_images(2)
        pg.wait_for_function('!!captureQuestion45 && dlg.open')
        pg.evaluate("setPage('design')")
        pg.wait_for_function('__batchDone45 && !imageBusy && !captureQuestion45')
        assert pg.evaluate('__origin45.shots.length') == before, '画面移動後は次の画像を登録しない'
        pg.evaluate("() => {dlg.close();setPage('run');}")

        # 単一画像も返答まで imageBusy を保つ。
        import_images(1)
        pg.wait_for_function('!!captureQuestion45 && dlg.open')
        assert pg.evaluate('imageBusy && !__batchDone45')
        answer(False)
        pg.wait_for_function('__batchDone45 && !imageBusy')

        # 承認を撮影依頼と経路に束縛し、失敗・取消・移動時には破棄する。
        request = 20
        for invalidation in ('failure', 'cancel', 'page', 'check', 'project', 'request', 'source', 'transition'):
            request += 1
            pg.evaluate("() => {dlg.close();selection=__origin45.id;setPage('run');chooseStep23(currentCase(),0);__sent=[];}")
            start(request)
            pg.wait_for_function('!!captureQuestion45 && dlg.open')
            answer()
            pg.wait_for_function('!!captureApproved45')
            pg.evaluate('''([change,request])=>{
              if(change==='failure'){__host({type:'notice',message:'ネイティブ撮影失敗'});__host({type:'captureFinished',request});}
              if(change==='cancel')__host({type:'captureFinished',request});
              if(change==='page'){setPage('design');setPage('run')}
              if(change==='check'){chooseStep23(currentCase(),1);render();chooseStep23(currentCase(),0);render()}
              if(change==='project'){D=clone(D);render();__origin45=currentCase()}
            }''', [invalidation, request])
            if invalidation not in ('request', 'source', 'transition'):
                assert pg.evaluate('captureApproved45===null'), invalidation + ' で許可を破棄する'
            before = pg.evaluate('__origin45.shots.length')
            source = 'clipboard' if invalidation in ('failure', 'source') else 'window'
            pg.evaluate('''([data,request,source,transition])=>{
              __host({type:'capture',request,source,transition,token:captureContext(),imageData:data,width:3,height:2});
            }''', [DATA, request + (invalidation == 'request'), source, invalidation == 'transition'])
            pg.wait_for_function('!!captureQuestion45 && dlg.open')
            assert pg.evaluate('__origin45.shots.length') == before, invalidation + ' 後は新たな返答なしに登録しない'
            assert pg.evaluate('captureApproved45===null')
            answer(False)
            pg.wait_for_function('!captureQuestion45')

        start(50, mode='monitor')
        pg.wait_for_function('!!captureQuestion45 && dlg.open')
        answer()
        pg.wait_for_function('captureApproved45?.request===50')
        pg.evaluate("__host({type:'captureFinished',request:49})")
        assert pg.evaluate('captureApproved45?.request===50'), '古い依頼の終了で新しい許可を消さない'
        before = pg.evaluate('__origin45.shots.length')
        pg.evaluate('''data=>{__host({type:'capture',request:50,source:'monitor',token:captureContext(),imageData:data,width:3,height:2});}''', DATA)
        pg.wait_for_function('captureApproved45===null && !dlg.open')
        assert pg.evaluate('__origin45.shots.length') == before + 1, '一致する依頼・経路の許可は1回だけ使う'
        pg.evaluate('''data=>{__host({type:'capture',request:50,source:'monitor',token:captureContext(),imageData:data,width:3,height:2});}''', DATA)
        pg.wait_for_function('!!captureQuestion45 && dlg.open')
        assert pg.evaluate('__origin45.shots.length') == before + 1
        answer(False)
        pg.wait_for_function('!captureQuestion45')

        # RegionPicker 中の F8 通知や片付け通知など、captureFinished を伴わない notice で承認を消さない。
        start(51, mode='region')
        pg.wait_for_function('!!captureQuestion45 && dlg.open')
        answer()
        pg.wait_for_function('captureApproved45?.request===51')
        pg.evaluate('''() => {
          __host({type:'notice',message:'試験項目を選択し、編集やダイアログを閉じてから撮影してください。'});
          __host({type:'notice',message:'使っていない撮影画像 1 枚をごみ箱へ移しました（7日より前のもの）。'});
        }''')
        assert pg.evaluate("captureApproved45?.request===51 && captureApproved45?.source==='region'"), '無関係な notice で承認を消さない'
        before = pg.evaluate('__origin45.shots.length')
        pg.evaluate('''data=>{__host({type:'capture',request:51,source:'region',token:captureContext(),imageData:data,width:3,height:2});}''', DATA)
        pg.wait_for_function('captureApproved45===null && !dlg.open')
        assert pg.evaluate('__origin45.shots.length') == before + 1, '無関係な notice 後も再確認せず1枚だけ登録する'

        # 確認の途中で例外になっても、撮影する側に必ず「撮らない」と答える
        for broken in ['async()=>{throw new Error("確認の画面が作れない")}',
                       'async()=>{captureQuestion45={id:"途中"};throw new Error("確認の途中で失敗")}']:
            pg.evaluate('src=>{window.__approve45=approveCapture45;approveCapture45=eval("("+src+")");__sent=[];nativeBusy=true}', broken)
            before = pg.evaluate('__origin45.shots.length')
            start(60)
            pg.wait_for_function("__sent.some(m=>m.type==='captureDecision')", timeout=3000)
            sent = pg.evaluate("__sent.filter(m=>m.type==='captureDecision')")
            assert len(sent) == 1 and sent[0]['request'] == 60 and sent[0]['ok'] is False, sent
            assert pg.evaluate('captureQuestion45===null && captureApproved45===null && !nativeBusy'), '例外のあとに撮影待ちを残さない'
            assert pg.evaluate('__origin45.shots.length') == before, '例外のときは登録しない'
            pg.evaluate('()=>{approveCapture45=__approve45}')
        assert not dialogs, dialogs
        assert not errors, errors
        browser.close()
    print('OK  撮影確認・取消・二重 F8・登録先変更・保存待ち・遷移撮影・複数画像の逐次確認・許可の依頼/経路束縛と破棄')


if __name__ == '__main__':
    main()
