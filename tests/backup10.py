"""Windows 用控えの書き出しと、埋め込み編集画面の到達経路。"""
from pathlib import Path
from playwright.sync_api import sync_playwright
from ui_source import load_ui

ROOT = Path(__file__).resolve().parents[1]
HEAD = '''<head><script>
window.__host={messages:[],listeners:[]};window.chrome=window.chrome||{};
Object.defineProperty(window.chrome,'webview',{value:{
 addEventListener:(t,f)=>__host.listeners.push(f),
 postMessage:m=>{__host.messages.push(m);if(m.type==='ready')setTimeout(()=>__host.emit({type:'load',state:null,imageRefs:true,folder:'synthetic'}),20)}
}});__host.emit=m=>__host.listeners.forEach(f=>f({data:m}));
</script>'''

with sync_playwright() as p:
    browser = p.chromium.launch()
    try:
        page = browser.new_page()
        page.set_content(load_ui(ROOT / 'src/TestEvidenceStudio/ui/index.html').replace('<head>', HEAD, 1))
        page.wait_for_function('hostReady')
        page.wait_for_function('__host.messages.some(m=>m.type==="save")')
        page.evaluate('''() => {let m=__host.messages.find(m=>m.type==='save');__host.emit({type:'saved',rev:m.rev,keys:{}})}''')
        page.evaluate('''() => {
            window.__inlineCalls = 0;
            window.__toDataUrlCalls = [];
            inlineImages75 = () => { __inlineCalls++; throw Error('base64 経路を通った'); };
            toDataUrl75 = (u) => { __toDataUrlCalls.push(u); throw Error('URL から base64 化した'); };
            __host.messages = []; download();
        }''')
        page.wait_for_function('__host.messages.some(m=>m.type==="save")')
        assert not page.evaluate('__host.messages.some(m=>m.type==="exportBackup")')
        page.evaluate('''() => {let m=__host.messages.find(m=>m.type==='save');__host.emit({type:'saved',rev:m.rev,keys:{}})}''')
        page.wait_for_function('__host.messages.some(m=>m.type==="exportBackup")')
        print('OK  保存成功を待って ZIP 出力を要求し、画像を base64 化しない')

        key = 'a' * 64
        key2 = 'b' * 64
        url = f'https://captures75.tes.local/{key}.png'
        url2 = f'https://captures75.tes.local/{key2}.png'
        page.evaluate('''([k, u, k2, u2]) => {
            const st = {
                project: '復元テスト', nextScenario: 1,
                scenarios: [{
                    id: 's1', no: 1, name: 'sc', pre: '', data: '', order: ['c1'], targets: {}, nextActor: 1,
                    actors: [{ id: 'a1', n: 1, name: 'act', next: 1, children: [{
                        id: 'b1', n: 1, name: 'scr', next: 1, children: [{
                            id: 'g1', n: 1, name: 'op', next: 1, children: [{
                                id: 'c1', n: 1, name: 'case', condition: '', action: 'op',
                                expected: [{ id: 'e1', text: 'ok', result: '', links: ['z1', 'z2'] }],
                                views: [], method: '画面確認', min: 1, serial: 2, run: 1, history: [], pairs: [],
                                shots: [
                                    { id: 'z1', n: 1, kind: 'image', annotations: [], imageKey: k, imageData: u, imageWidth: 1, imageHeight: 1 },
                                    { id: 'z2', n: 2, kind: 'image', annotations: [], imageKey: k2, imageData: u2, imageWidth: 1, imageHeight: 1 }
                                ]
                            }]
                        }]
                    }] }]
                }],
                trash17: []
            };
            __host.messages = [];
            __host.emit({ type: 'load', state: st, imageRefs: true, folder: 'restored-synthetic' });
        }''', [key, url, key2, url2])
        page.wait_for_function('__host.messages.some(m=>m.type==="save")')
        sent = page.evaluate('''() => {
            let m = __host.messages.find(m => m.type === 'save');
            let shots = m.state.scenarios[0].actors[0].children[0].children[0].children[0].shots;
            __host.emit({ type: 'saved', rev: m.rev, keys: { z1: shots[0].imageKey, z2: shots[1].imageKey } });
            return shots;
        }''')
        page.wait_for_timeout(100)
        assert sent[0].get('imageKey') == key and 'imageData' not in sent[0]
        assert sent[1].get('imageKey') == key2 and 'imageData' not in sent[1]
        assert page.evaluate('__inlineCalls === 0 && __toDataUrlCalls.length === 0')
        assert page.evaluate('''([k, k2]) => {
            const shots = D.scenarios[0].actors[0].children[0].children[0].children[0].shots;
            return shots[0].sha256_71 === k && shots[1].sha256_71 === k2;
        }''', [key, key2])
        page.evaluate('() => { __host.messages = []; download(); }')
        page.wait_for_function('__host.messages.some(m=>m.type==="save")')
        page.evaluate('''() => {let m=__host.messages.find(m=>m.type==='save');__host.emit({type:'saved',rev:m.rev,keys:{}})}''')
        page.wait_for_function('__host.messages.some(m=>m.type==="exportBackup")')
        assert page.evaluate('__inlineCalls === 0 && __toDataUrlCalls.length === 0')
        print('OK  sha256_71 なしの URL 参照復元でも base64 化せず imageKey 参照のまま保存・控え出力する')

        page.evaluate('''() => {
            __host.messages = [];
            action({ dataset: { act: 'restoreBackup17' } });
            action({ dataset: { act: 'restoreBackup17' } });
        }''')
        page.wait_for_function('__host.messages.some(m=>m.type==="save")')
        assert page.evaluate('__host.messages.filter(m=>m.type==="save").length === 1')
        assert not page.evaluate('__host.messages.some(m=>m.type==="restoreBackup")')
        page.evaluate('''() => {let m=__host.messages.find(m=>m.type==='save');__host.emit({type:'saved',rev:m.rev,keys:{}})}''')
        page.wait_for_function('__host.messages.some(m=>m.type==="restoreBackup")')
        page.evaluate('''() => { __host.messages = []; action({ dataset: { act: 'restoreBackup17' } }); }''')
        page.wait_for_function('__host.messages.some(m=>m.type==="save")')
        page.evaluate('''() => {let m=__host.messages.find(m=>m.type==='save');__host.emit({type:'saveError',rev:m.rev,message:'synthetic failure'})}''')
        page.wait_for_timeout(100)
        assert not page.evaluate('__host.messages.some(m=>m.type==="restoreBackup")')
        page.evaluate('''() => { __host.messages = []; save(); }''')
        page.wait_for_function('__host.messages.some(m=>m.type==="save")')
        page.evaluate('''() => {let m=__host.messages.find(m=>m.type==='save');__host.emit({type:'saved',rev:m.rev,keys:{}})}''')
        print('OK  バックアップ復元も保存完了を待ち再入防止し、保存失敗時は送らない')

        page.evaluate('() => {__host.messages=[];download()}')
        page.wait_for_function('__host.messages.some(m=>m.type==="save")')
        page.evaluate('''() => {let m=__host.messages.find(m=>m.type==='save');__host.emit({type:'saveError',rev:m.rev,message:'synthetic failure'})}''')
        page.wait_for_timeout(100)
        assert not page.evaluate('__host.messages.some(m=>m.type==="exportBackup")')
        print('OK  保存失敗時は古い状態の控えを書き出さない')

        page.evaluate('''async () => {
            const png = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVQIHWP4z8DwHwAFgAI/ScLbtAAAAABJRU5ErkJggg==';
            window.__inlineCalls = 0;
            window.__toDataUrlCalls = [];
            toDataUrl75 = async (u) => { __toDataUrlCalls.push(u); return png; };
            const en = await engineReady;
            $('editorOverlay').hidden = false;
            await en.edit(snapshotEngine([S()], false), 'z1');
        }''')
        assert page.evaluate('__inlineCalls === 0')
        assert page.evaluate('__toDataUrlCalls') == [url]
        print('OK  注釈編集時は対象画像 1 枚だけを data URL 化する')

        page.evaluate('''async () => {
            await engineReady;
            $('editorOverlay').hidden = false;
            const image='data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVQIHWP4z8DwHwAFgAI/ScLbtAAAAABJRU5ErkJggg==';
            engineFrame.contentWindow.KantanEngine.edit({
                cases:[{id:'c1',number:'1',name:'synthetic',expected:'',min:1,checks:[],history:[]}],
                evidences:[{id:'e1',caseId:'c1',number:'1-1',imageData:image,imageWidth:1,imageHeight:1,annotations:[]}],
                transitions:[]
            },'e1');
        }''')
        embedded = page.frame_locator('#engineFrame')
        assert embedded.locator('body.embedded').count() == 1
        assert embedded.locator('#drawSvg:visible').count() == 1
        assert embedded.locator('[data-export9]:visible, [data-action="export"]:visible, [data-tab="io"]:visible').count() == 0
        assert embedded.locator('.top:visible,.tabs:visible,.sidebar:visible').count() == 0
        print('OK  旧 project-backup.json の画面は埋め込み画像編集から到達できない')
    finally:
        browser.close()
