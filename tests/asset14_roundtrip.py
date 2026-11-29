from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import json
from playwright.sync_api import sync_playwright
from ui_source import load_ui

ROOT = Path(__file__).resolve().parents[1]
META = ('uuid71', 'updatedAt71', 'updatedBy71')
STUB = '''<script>const store14=new Map();Object.defineProperty(window,"localStorage",{
value:{getItem:k=>store14.get(k)||null,setItem:(k,v)=>store14.set(k,v)}});</script>'''
SEED = '''(()=>{
const meta=n=>({uuid71:'uuid-'+n,updatedAt71:'2026-11-01T01:02:03.000Z',updatedBy71:'合成データ'});
const def=n=>{let d=transitionDef31({target:'一覧',feature:'表示'},'担当','試験環境','開く','表示される','text');
Object.assign(d,meta(n),{stepKind71:'api',sourceNodeId71:'node14',extra14:{discard:true}});
d.phases[0].extra14='discard';d.steps[0].extra14='discard';return d};
window.seed14={version:1,nodes:[{id:'node14',target:'一覧',feature:'表示',group:'管理',type:'画面',...meta('node')}],
edges:[{id:'edge14',from:'node14',to:'node14',type:'画面遷移',def:def('edge-def'),...meta('edge')}],
flows:[{id:'flow14',name:'一覧確認',actions:[def('action')],...meta('flow')}],
changes:[{id:'change14',name:'表示変更',description:'合成データ',impacts:[{node:'node14',kind:'直接影響',reason:'表示'}],...meta('change')}]};
window.empty14=()=>({version:1,nodes:[],edges:[],flows:[],changes:[]});
window.reset14=async m=>{await lastSave75;D=blankProject();sid=D.scenarios[0].id;ensureData();
D.dismiss25=true;D.assets31=clone(m);selection=null;setPage('assets');assetMenu31('exchange')};
})()'''


def without_entity_meta(model):
    model = deepcopy(model)
    for key in ('nodes', 'edges', 'flows', 'changes'):
        for item in model[key]:
            for field in META:
                item.pop(field, None)
    return model


with TemporaryDirectory(prefix='flowtrace_asset_') as tmp, sync_playwright() as p:
    browser = p.chromium.launch()
    try:
        page = browser.new_page(accept_downloads=True)
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.set_default_timeout(10000)
        page.set_content(load_ui(ROOT / 'src/TestEvidenceStudio/ui/index.html').replace('<head>', '<head>' + STUB, 1))
        page.evaluate(SEED)
        expected = page.evaluate('seed14')
        for d in [expected['edges'][0]['def'], expected['flows'][0]['actions'][0]]:
            del d['extra14'], d['phases'][0]['extra14'], d['steps'][0]['extra14']
        assert page.evaluate('cleanAssets312(seed14)') == expected
        assert page.evaluate('mergeAssets312(JSON.parse(JSON.stringify(cleanAssets312(seed14))),empty14()).model') == expected
        print('PASS JSON: 種別・参照元・UUID・更新情報を保持し、未知項目を除外')

        page.evaluate('reset14(seed14)')
        files = {}
        for fmt in ('json', 'xlsx'):
            with page.expect_download() as download:
                page.locator(f'[data-act=exchangeOut312][data-format={fmt}]').click()
            files[fmt] = Path(tmp) / ('assets.' + fmt)
            download.value.save_as(files[fmt])
        payload = json.loads(files['json'].read_text(encoding='utf-8'))
        assert payload == {'format': 'KantanAssets', 'version': 1, 'assets': expected}
        assert page.evaluate('assetTables312(seed14).map(t=>[t.name,t.rows[0].length])') == [
            ['対象機能', 5], ['画面遷移', 12], ['業務フロー', 11], ['改修情報', 3], ['影響範囲', 4]]
        excel = page.evaluate('''async bytes=>{
            let sheets=await (await engineReady).sheets28(new Uint8Array(bytes).buffer);
            window.excel14=assetsFromSheets312(sheets);return excel14
        }''', list(files['xlsx'].read_bytes()))
        assert excel == without_entity_meta(expected)
        assert page.evaluate('mergeAssets312(excel14,seed14).model') == expected
        print('PASS Excel: バージョン・シート・列を変えず、詳細JSONで定義を往復。本体情報は既存分を保持')

        for fmt in ('json', 'xlsx'):
            page.evaluate('reset14(empty14())')
            page.locator('#assetFile312').set_input_files(files[fmt])
            page.wait_for_function("!document.getElementById('assetApply312').disabled")
            assert page.evaluate('model31().flows.length') == 0
            page.locator('#assetApply312').click()
            page.evaluate('lastSave75')
            actual = page.evaluate('cleanAssets312(model31())')
            assert (actual if fmt == 'json' else without_entity_meta(actual)) == (expected if fmt == 'json' else without_entity_meta(expected))
            stored = page.evaluate('JSON.parse(store14.get(KEY)).assets31')
            assert stored['flows'][0]['actions'][0] == expected['flows'][0]['actions'][0]
            page.locator('#assetFile312').set_input_files(files[fmt])
            page.wait_for_function("document.getElementById('assetImportReport312').textContent.includes('同一 1件')")
            assert page.locator('#assetApply312').is_disabled()
            assert page.evaluate('cleanAssets312(model31())') == actual
            print('PASS ' + fmt + ': 出力→プレビュー→取り込み→保存→同一資産の再取り込み')

        assert page.evaluate('''(()=>{
            let base=clone(seed14),input=empty14(),before=JSON.stringify(base);
            input.flows=[{id:'added14',name:'追加',actions:[{...clone(seed14.flows[0].actions[0]),uuid71:'uuid-new'}]}];
            let plan=mergeAssets312(input,base);
            return JSON.stringify(base)===before&&plan.counts.flows.added===1&&
                JSON.stringify(cleanAssets312(base))===JSON.stringify({...plan.model,flows:plan.model.flows.slice(0,1)})
        })()''')
        print('PASS 既存資産を含む取り込み: 元データを変更せず、既存の主要項目を保持')

        page.evaluate('''async()=>{await reset14(seed14);window.bad14=clone(seed14);
            bad14.flows[0].id='new14';bad14.flows[0].actions[0].uuid71='uuid-node'}''')
        before = page.evaluate('JSON.stringify(model31())')
        bad_files = {
            'json': json.dumps({'format': 'KantanAssets', 'version': 1, 'assets': page.evaluate('bad14')}, ensure_ascii=False).encode(),
            'xlsx': bytes(page.evaluate('''async()=>Array.from(new Uint8Array(
                await (await engineReady).assetWorkbook312(assetTables312(bad14))))''')),
        }
        for fmt, data in bad_files.items():
            page.locator('#assetFile312').set_input_files({'name': 'collision.' + fmt, 'mimeType': 'application/octet-stream', 'buffer': data})
            page.wait_for_function("document.getElementById('assetImportReport312').textContent.includes('重複')")
            assert page.locator('#assetApply312').is_disabled()
            assert page.evaluate('JSON.stringify(model31())') == before
        print('PASS JSON・ExcelのUUID衝突: プレビューで拒否し、確定不可・既存資産は無変更')

        invalid = {
            'stepKind71': [None, 7, 'other', 'a' * 129],
            'sourceNodeId71': [None, {}, '../node', '<node>', 'a' * 129],
            'uuid71': [None, 7, '', '../uuid', 'a' * 129],
            'updatedAt71': [
                None, 7, '', 'invalid', 'a' * 65,
                '1', 'foo 1', '2026-02-31T00:00:00Z', '2026-02-29T00:00:00Z',
                '2026-04-31T00:00:00Z', '2026-11-01', '2026-11-01T00:00:00',
                '2026-11-01T24:00:00Z',
            ],
            'updatedBy71': [None, {}, '', '   ', '\t\n', 'a' * 201],
        }
        for field, values in invalid.items():
            for value in values:
                assert page.evaluate('''([field,value])=>{
                    let input=clone(seed14),d=input.flows[0].actions[0];d[field]=value;
                    let rejected=0;
                    try{mergeAssets312(input,empty14())}catch{rejected++}
                    try{readDef312(defCells312(d),0)}catch{rejected++}
                    return rejected===2
                }''', [field, value]), (field, value)
        assert page.evaluate('''(()=>{
            let rejected=0;
            let cases=[
                ['uuid71','../uuid'],
                ['updatedAt71',7],
                ['updatedAt71','1'],
                ['updatedAt71','foo 1'],
                ['updatedAt71','2026-02-31T00:00:00Z'],
                ['updatedBy71',''],
                ['updatedBy71','   '],
                ['updatedBy71','a'.repeat(201)],
            ];
            for(let key of exchangeKeys312)for(let [field,value] of cases){
                let input=clone(seed14);input[key][0][field]=value;
                try{mergeAssets312(input,empty14())}catch{rejected++}
            }
            return rejected===exchangeKeys312.length*cases.length
        })()''')
        assert page.evaluate('''(()=>{
            for(let stepKind71 of ux71.STEP_KINDS.map(k=>k.id)){
                let d={...clone(seed14.flows[0].actions[0]),stepKind71,sourceNodeId71:'a'.repeat(128),uuid71:'b'.repeat(128),updatedBy71:'c'.repeat(200)};
                if(readDef312(defCells312(d),0).stepKind71!==stepKind71)return false
            }
            for(let updatedAt71 of ['2026-11-02T09:00:00+09:00','2024-02-29T23:59:59.999Z']){
                let d={...clone(seed14.flows[0].actions[0]),updatedAt71};
                if(readDef312(defCells312(d),0).updatedAt71!==updatedAt71)return false
            }
            let d=clone(seed14.flows[0].actions[0]);d.sourceNodeId71='';d.steps=null;
            return readDef312(defCells312(d),0).steps===null
        })()''')
        print('PASS 取り込み検証: 型・長さ・安全なID・ISO日時・空白のみの更新者・全9種別・境界値・空の参照元・steps=null')

        assert page.evaluate('''(()=>{
            let rejected=0,base=clone(seed14),before=JSON.stringify(base);
            for(let uuid71 of ['uuid-node','uuid-edge-def','uuid-action']){
                let input=empty14();input.flows=[{id:'new14',name:'追加',actions:[{...clone(seed14.flows[0].actions[0]),uuid71}]}];
                try{mergeAssets312(input,base)}catch(e){if(e.message.includes('重複'))rejected++}
            }
            let dup=clone(seed14);dup.flows[0].actions.push(clone(dup.flows[0].actions[0]));
            try{mergeAssets312(dup,empty14())}catch(e){if(e.message.includes('重複'))rejected++}
            for(let field of ['stepKind71','sourceNodeId71','uuid71','updatedAt71','updatedBy71']){
                let input=clone(seed14),d=input.flows[0].actions[0];
                d[field]=({stepKind71:'mail',sourceNodeId71:'other',uuid71:'other',updatedAt71:'2026-11-02T00:00:00Z',updatedBy71:'別担当'})[field];
                try{mergeAssets312(input,base)}catch(e){if(e.message.includes('上書きしません'))rejected++}
            }
            return rejected===9&&JSON.stringify(base)===before
        })()''')
        print('PASS 衝突: 既存UUID・入力内の重複・同じIDの異なる主要項目は全件拒否、既存は無変更')

        assert page.evaluate('''(()=>{
            let legacy=clone(seed14);
            for(let key of exchangeKeys312)for(let item of legacy[key])for(let x of assetObjects312(item)){
                for(let k of [...metaKeys312,'stepKind71','sourceNodeId71'])delete x[k]
            }
            let clean=cleanAssets312(legacy),read=assetsFromSheets312(assetTables312(legacy));
            let cells=defCells312(clean.flows[0].actions[0]);cells[4]='異なる操作';
            let mismatch=false;try{readDef312(cells,0)}catch{mismatch=true}
            cells[7]='';let simple=readDef312(cells,0);
            return JSON.stringify(mergeAssets312(clean,empty14()).model)===JSON.stringify(clean)&&
                JSON.stringify(read)===JSON.stringify(clean)&&mismatch&&simple.action==='異なる操作'&&!Object.hasOwn(simple,'uuid71')
        })()''')
        print('PASS 互換性: 主要項目のない旧形式・簡易列の不一致拒否・詳細JSONを空にした簡易定義')

        legacy = page.evaluate('''(()=>{
            let legacy=clone(seed14);
            for(let key of exchangeKeys312)for(let item of legacy[key])for(let x of assetObjects312(item)){
                for(let k of [...metaKeys312,'stepKind71','sourceNodeId71'])delete x[k]
            }
            return cleanAssets312(legacy)
        })()''')
        legacy_appended = deepcopy(legacy)
        legacy_appended['flows'].append({
            'id': 'flow_added14',
            'name': '追加業務フロー',
            'actions': [deepcopy(legacy['flows'][0]['actions'][0])],
        })

        def build_asset_file(model, fmt, simple=False):
            if fmt == 'json':
                return json.dumps({'format': 'KantanAssets', 'version': 1, 'assets': model}, ensure_ascii=False).encode()
            return bytes(page.evaluate('''async([m,simple])=>{
                let tables=assetTables312(m);
                if(simple)for(let t of tables)if(t.name==='画面遷移'||t.name==='業務フロー')for(let r of t.rows.slice(1))r[r.length-1]='';
                return Array.from(new Uint8Array(await (await engineReady).assetWorkbook312(tables)))
            }''', [model, simple]))

        for label, fmt, simple in [
            ('legacy.json', 'json', False),
            ('legacy.xlsx', 'xlsx', False),
            ('simple.xlsx', 'xlsx', True),
        ]:
            buf = build_asset_file(legacy, fmt, simple)
            appended_buf = build_asset_file(legacy_appended, fmt, simple)
            page.evaluate('reset14(empty14())')
            page.locator('#assetFile312').set_input_files({'name': label, 'mimeType': 'application/octet-stream', 'buffer': buf})
            page.wait_for_function("!document.getElementById('assetApply312').disabled")
            page.locator('#assetApply312').click()
            page.evaluate('lastSave75')
            saved_action = page.evaluate('model31().flows[0].actions[0]')
            assert all(saved_action.get(k) for k in META), (label, saved_action)
            before_reimport = page.evaluate('JSON.stringify(model31())')
            page.locator('#assetFile312').set_input_files({'name': label, 'mimeType': 'application/octet-stream', 'buffer': buf})
            page.wait_for_function("document.getElementById('assetImportReport312').textContent.includes('業務フロー：追加 0件 / 同一 1件')")
            report_text = page.locator('#assetImportReport312').text_content()
            for sheet_name in ('対象機能', '画面遷移', '業務フロー', '改修情報'):
                assert f'{sheet_name}：追加 0件 / 同一 1件' in report_text, (label, report_text)
            assert page.locator('#assetApply312').is_disabled()
            assert page.evaluate('JSON.stringify(model31())') == before_reimport
            page.locator('#assetFile312').set_input_files({'name': 'add_' + label, 'mimeType': 'application/octet-stream', 'buffer': appended_buf})
            page.wait_for_function("document.getElementById('assetImportReport312').textContent.includes('業務フロー：追加 1件 / 同一 1件')")
            assert not page.locator('#assetApply312').is_disabled()
            page.locator('#assetApply312').click()
            page.evaluate('lastSave75')
            after_append = page.evaluate('model31()')
            assert len(after_append['flows']) == 2
            assert after_append['flows'][0] == json.loads(before_reimport)['flows'][0]

        assert page.evaluate('''(legacy)=>{
            let saved=clone(legacy);
            let stamp={uuid71:'uuid-saved-1',updatedAt71:'2026-11-01T01:02:03.000Z',updatedBy71:'保存端末'};
            Object.assign(saved.edges[0],stamp,{uuid71:'uuid-saved-e'});
            Object.assign(saved.edges[0].def,stamp,{uuid71:'uuid-saved-ed'});
            Object.assign(saved.flows[0],stamp,{uuid71:'uuid-saved-f'});
            Object.assign(saved.flows[0].actions[0],stamp,{uuid71:'uuid-saved-fa'});
            let same=mergeAssets312(legacy,saved);
            if(same.counts.edges.skipped!==1||same.counts.flows.skipped!==1)return false;
            if(same.model.edges[0].def.uuid71!=='uuid-saved-ed'||same.model.flows[0].actions[0].uuid71!=='uuid-saved-fa')return false;
            let rejected=0;
            let longer=clone(legacy);longer.flows[0].actions.push(clone(longer.flows[0].actions[0]));
            try{mergeAssets312(longer,saved)}catch(e){if(e.message.includes('上書きしません'))rejected++}
            let diffMetaFlow=clone(legacy);diffMetaFlow.flows[0].actions[0].uuid71='uuid-other';
            try{mergeAssets312(diffMetaFlow,saved)}catch(e){if(e.message.includes('上書きしません'))rejected++}
            let diffMetaEdge=clone(legacy);diffMetaEdge.edges[0].def.updatedBy71='別端末';
            try{mergeAssets312(diffMetaEdge,saved)}catch(e){if(e.message.includes('上書きしません'))rejected++}
            let withKind=clone(saved);withKind.flows[0].actions[0].stepKind71='api';
            try{mergeAssets312(legacy,withKind)}catch(e){if(e.message.includes('上書きしません'))rejected++}
            let addMetaToUnsaved=clone(legacy);addMetaToUnsaved.flows[0].actions[0].uuid71='uuid-new-1';
            try{mergeAssets312(addMetaToUnsaved,legacy)}catch(e){if(e.message.includes('上書きしません'))rejected++}
            return rejected===5
        }''', legacy)
        assert not errors, errors
        print('PASS 旧形式・簡易Excelの保存後再取込: 同一判定・追記取込・既存メタ保持・相違拒否')
    finally:
        browser.close()
