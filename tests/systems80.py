from pathlib import Path
import json
import sys
from playwright.sync_api import sync_playwright
from ui_source import load_ui

R = Path(__file__).resolve().parents[1]
UI = R / 'src/TestEvidenceStudio/ui'
HEAD = '''<head><script>window.__host={saved:null,initial:null,listeners:[],saves:0};
window.chrome=window.chrome||{};
Object.defineProperty(window.chrome,"webview",{configurable:true,value:{addEventListener:(t,f)=>{if(t==="message")__host.listeners.push(f)},removeEventListener(){},
postMessage:m=>{const x=JSON.parse(JSON.stringify(m));
 if(x.type==="ready")setTimeout(()=>__host.emit({type:"load",state:__host.initial,folder:"C:/tmp/systems80",shortcuts:{}}),20);
 if(x.type==="save"){__host.saved=JSON.stringify(x.state);__host.saves++;setTimeout(()=>__host.emit({type:"saved",rev:x.rev,keys:{},at:new Date().toISOString()}),40)}},
postMessageWithAdditionalObjects(){}}});
__host.emit=d=>{for(const f of __host.listeners)f({data:d})};</script>'''
VOLATILE = {'audit23', 'rev', 'savedAt'}

failures = []


def check(ok, label, detail=''):
    print(('PASS ' if ok else 'FAIL ') + label + ('' if ok else f' {detail}'), flush=True)
    if not ok:
        failures.append(label)


def stable(state):
    return {k: v for k, v in state.items() if k not in VOLATILE}


def reload(pg, state):
    pg.evaluate('s=>__host.emit({type:"load",state:s,folder:"C:/tmp/systems80",shortcuts:{}})', state)
    pg.wait_for_timeout(700)


def saved(pg):
    pg.wait_for_timeout(300)
    return json.loads(pg.evaluate('__host.saved'))


def fails(pg, script):
    return pg.evaluate('async()=>{try{' + script + ';return ""}catch(e){return String(e.message)}}')


with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    errors = []
    pg = browser.new_page(viewport={'width': 1440, 'height': 900})
    pg.set_default_timeout(6000)
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.on('dialog', lambda d: d.accept())
    pg.set_content(load_ui(UI / 'index.html').replace('<head>', HEAD, 1))
    pg.wait_for_timeout(600)
    pg.evaluate((R / 'mock/patch/demo_fixture.js').read_text(encoding='utf-8'))
    pg.wait_for_timeout(900)
    pg.evaluate('setPage("home42");render()')
    pg.wait_for_timeout(300)

    old = saved(pg)
    check('systems80' not in old, '旧データ: 保存しても systems80 を作らない')
    reload(pg, old)
    pg.evaluate('save()')
    again = saved(pg)
    check(stable(again) == stable(old), '旧データ: 開いて保存しても中身が変わらない',
          sorted(k for k in set(old) | set(again) if old.get(k) != again.get(k)))
    check(pg.evaluate('systems80.list().migrated') is False, '旧データ: 一覧は未移行のまま')

    original = pg.evaluate('JSON.stringify(D.assets31)')
    ids = pg.evaluate('''()=>{let v2=systems80.createVersion();let l=systems80.list();return {sys:l.active.system,v1:l.active.version,v2}}''')
    sys1, v1, v2 = ids['sys'], ids['v1'], ids['v2']
    after = saved(pg)
    check(after['systems80']['systems'][0]['versions'][0]['data'] is None, '移行: 開いているバージョンの data は null')
    check(json.dumps(after['systems80']['systems'][0]['versions'][1]['data']['assets31'], sort_keys=True)
          == json.dumps(json.loads(original), sort_keys=True), '移行: 新しいバージョンに今の中身が複製される')

    pg.evaluate('([s,v])=>systems80.switchTo(s,v)', [sys1, v2])
    pg.evaluate('''()=>{let m=clone(model31());m.nodes[0].x=999;m.nodes[0].y=40;m.nodes[1].group='清書待ち';
      m.edges[1].def.pre='図鑑を手元に開いている';
      m.nodes.push({id:'n6',target:'観察メモ取り下げ画面',feature:'取り下げ',group:'観察の記録',type:'画面'});
      let d=clone(m.edges[1].def);d.action='取消ボタンを押す';m.edges.push({id:'edge9',from:m.edges[1].from,to:'n6',type:'画面遷移',def:d});
      m.edges=m.edges.filter(e=>e.id!=='edge4');commit31(m,'試験の変更')}''')
    changed = pg.evaluate('JSON.stringify(D.assets31)')
    check(changed != original, '切替: 新しいバージョンで編集できる')
    pg.evaluate('([s,v])=>systems80.switchTo(s,v)', [sys1, v1])
    check(pg.evaluate('JSON.stringify(D.assets31)') == original, '切替: 元のバージョンに戻すと中身が一致する')
    pg.evaluate('([s,v])=>systems80.switchTo(s,v)', [sys1, v2])
    check(pg.evaluate('JSON.stringify(D.assets31)') == changed, '切替: 往復しても新しいバージョンの中身が一致する')
    check(pg.evaluate('selection===null||D.scenarios.some(s=>flat(s).some(q=>q.c.id===selection))'), '切替: 画面状態が残らない')

    d = pg.evaluate('([s,a,b])=>systems80.diff(s,a,b)', [sys1, v1, v2])
    ch = {x['key']: x for x in d['changed']}
    check('n:m1' not in ch, '差分: 座標の変更を数えない', list(ch))
    check(ch.get('n:m2', {}).get('fields') == ['group'], '差分: 変わった項目名を付ける', ch.get('n:m2'))
    check('def.pre' in ch.get('e:edge1', {}).get('fields', []), '差分: 遷移の def の中を比べる', ch.get('e:edge1'))
    check({'n:n6', 'e:edge9'} <= {x['key'] for x in d['added']}, '差分: 追加を数える')
    check([x['key'] for x in d['removed']] == ['e:edge4'], '差分: 削除を数える', d['removed'])
    check(all(x['name'] for x in d['added'] + d['changed'] + d['removed']), '差分: 表示名を付ける')

    c = pg.evaluate('([s,a,b])=>systems80.candidates(s,a,b)', [sys1, v1, v2])
    by = {x['key']: x for x in c}
    diff_items = [x for x in c if x['kind'] == 'diff']
    check(diff_items and all(x['selected'] for x in diff_items), '候補: 追加と変更は初期選択')
    rem = [x for x in c if x['kind'] == 'removed']
    check(rem and all(not x['selected'] and x['manual'] for x in rem), '候補: 削除は手で確認')
    reg = [x for x in c if x['kind'] == 'regression']
    check(reg and all(not x['selected'] for x in reg), '候補: 回帰は初期未選択', [x['key'] for x in reg])
    check(any(x['key'].startswith('regression:f:flow1') for x in reg), '候補: 変更を含むフローを回帰に出す')
    check(any(x['key'].startswith('regression:e:edge0') for x in reg), '候補: 隣の遷移を回帰に出す')
    pure = pg.evaluate('([s,a,b])=>{let x=JSON.stringify(D);systems80.candidates(s,a,b);return x===JSON.stringify(D)}', [sys1, v1, v2])
    check(pure, '候補: 作るだけでデータを変えない')
    meta = by.get(f'diff:e:edge9@{sys1}/{v2}', {}).get('definition', {}).get('entries', [{}])[0].get('meta', {})
    check(meta.get('version80') == v2 and meta.get('base80') == v1 and meta.get('fp80'), '候補: 定義にバージョンと指紋を持たせる', meta)

    before = pg.evaluate('D.scenarios.length')
    pg.evaluate('c=>systems80.createTests(c.filter(x=>x.selected),"バージョンの差分の試験")', c)
    pg.wait_for_timeout(300)
    check(pg.evaluate('D.scenarios.length') == before + 1, '候補: 選んだ候補から試験を作る')
    src = pg.evaluate('D.scenarios.flatMap(s=>flat(s)).map(q=>q.c.source31).filter(x=>x&&x.key80)')
    check(src and all(x['version80'] == v2 and x['system80'] == sys1 for x in src), '候補: source31 にバージョンと鍵を残す', src[:1])
    c2 = pg.evaluate('([s,a,b])=>systems80.candidates(s,a,b)', [sys1, v1, v2])
    made = [x for x in c2 if x['created']]
    ops = lambda x: [json.dumps([e['type'], e['id'], d], sort_keys=True) for e in x['definition']['entries'] for d in e['defs']]
    sigs = {o for x in diff_items if x['definition'] for o in ops(x)}
    shared = {x['key'] for x in reg if x['definition'] and x['definition']['entries'][0]['type'] != 'flow' and set(ops(x)) <= sigs}
    check({x['key'] for x in made} == {x['key'] for x in diff_items if x['definition']} | shared, '候補: 作成済みと分かる',
          ([x['key'] for x in made], [x['key'] for x in diff_items]))

    pg.evaluate('([s,v])=>systems80.fix(s,v)', [sys1, v2])
    msg = fails(pg, 'let m=clone(model31());m.nodes[0].target="書き換え";commit31(m,"x")')
    check('確定したバージョン' in msg, '確定: 定義の書き換えを拒否する', msg)
    check(pg.evaluate('model31().nodes[0].target') != '書き換え', '確定: 中身が変わらない')
    check(fails(pg, f'systems80.removeVersion("{sys1}","{v2}")') != '', '確定: バージョンの削除を断る')
    check('確定したバージョン' in fails(pg, f'systems80.addLink("{sys1}","{v2}",{{node:"m1",toSystem:"{sys1}",toVersion:"{v1}"}})'), '確定: 連携の追加を断る')
    pg.evaluate('([s,v])=>systems80.unfix(s,v)', [sys1, v2])
    check(fails(pg, 'let m=clone(model31());commit31(m,"x")') == '', '確定解除: 書き換えできる')

    sys2 = pg.evaluate('systems80.addSystem("標本システム")')
    s2v = pg.evaluate('s=>systems80.list().systems.find(x=>x.id===s).versions[0].id', sys2)
    pg.evaluate('([s,v])=>systems80.switchTo(s,v)', [sys2, s2v])
    check(pg.evaluate('D.assets31===undefined||!(D.assets31.nodes||[]).length'), '別システム: 空の中身で始まる')
    pg.evaluate('''()=>{let m=clone(model31());m.nodes.push({id:'a1',target:'標本ラベル画面',feature:'登録',group:'標本整理',type:'画面'});commit31(m,'標本整理')}''')
    link = pg.evaluate('([s,v,t,tv])=>systems80.addLink(s,v,{node:"a1",toSystem:t,toVersion:tv,toNode:"m2",label:"標本との連携"})', [sys2, s2v, sys1, v2])
    c3 = pg.evaluate('([s,a,b])=>systems80.candidates(s,a,b)', [sys1, v1, v2])
    check(any(x['key'].startswith(f'regression:l:{link}') for x in c3), '候補: ほかのシステムからの連携を回帰に出す')
    v3 = pg.evaluate('s=>systems80.createVersion(s)', sys1)
    pg.evaluate('([s,v,t,tv])=>systems80.addLink(s,v,{node:"a1",toSystem:t,toVersion:tv,toNode:"",label:"一時"})', [sys2, s2v, sys1, v3])
    pg.evaluate('([s,v])=>systems80.removeVersion(s,v)', [sys1, v3])
    links = pg.evaluate('s=>systems80.list().systems.find(x=>x.id===s).versions[0].links', sys2)
    check([x['missing'] for x in links] == [False, True], '連携: 相手が消えたら相手なしと分かる', links)
    check('開いている' in fails(pg, f'systems80.removeVersion("{sys2}","{s2v}")'), 'バージョン: 開いているバージョンは消さない')

    va = pg.evaluate('s=>systems80.createVersion(s,null,"並行A")', sys1)
    vb = pg.evaluate('s=>systems80.createVersion(s,null,"並行B")', sys1)
    for v, t in ((va, '並行Aの画面'), (vb, '並行Bの画面')):
        pg.evaluate('([s,v])=>systems80.switchTo(s,v)', [sys1, v])
        pg.evaluate('t=>{let m=clone(model31());m.nodes.push({id:"nX",target:t,feature:"確認",group:"観察の記録",type:"画面"});commit31(m,"並行")}', t)
    dp = pg.evaluate('([s,a,b])=>systems80.diff(s,a,b)', [sys1, va, vb])
    check('n:nX' in [x['key'] for x in dp['added']] and 'n:nX' in [x['key'] for x in dp['removed']]
          and 'n:nX' not in [x['key'] for x in dp['changed']], '差分: 並行のバージョンで同じ ID の別物を変更と見なさない', dp)

    pg.evaluate('([s,v])=>systems80.switchTo(s,v)', [sys1, v2])
    keep = pg.evaluate('JSON.stringify({a:D.assets31,l:systems80.list()})')
    st = saved(pg)
    check(pg.evaluate('s=>{try{validateBackup(s);return true}catch(e){return false}}', st), '検査: 保存した形が検査を通る')
    bad = json.loads(json.dumps(st))
    bad['systems80']['systems'][0]['versions'][1]['data'] = {}
    check(not pg.evaluate('s=>{try{validateBackup(s);return true}catch(e){return false}}', bad), '検査: 開いているバージョンの data が残る形を断る')
    reload(pg, st)
    check(pg.evaluate('JSON.stringify({a:D.assets31,l:systems80.list()})') == keep, '再読込: バージョンと中身が保たれる')
    pg.evaluate('([s,v])=>systems80.switchTo(s,v)', [sys1, v1])
    check(pg.evaluate('JSON.stringify(D.assets31)') == original, '再読込: 旧バージョンを開ける')

    pg.evaluate('([s,v])=>systems80.switchTo(s,v)', [sys1, v2])
    pg.evaluate('setPage("design");render()')
    pg.wait_for_timeout(400)
    pg.evaluate('document.body.appendChild(Object.assign(document.createElement("dialog"),{id:"probe80"})).show()')
    check('閉じて' in fails(pg, f'systems80.switchTo("{sys1}","{v1}")'), '切替: 開いている画面があると断る')
    check(pg.evaluate('JSON.stringify(D.assets31)') == changed, '切替: 断ったときは元のまま')
    pg.evaluate('document.getElementById("probe80").remove()')

    pg.evaluate('setPage("home42");render()')
    pg.wait_for_timeout(300)
    pg.evaluate('''()=>{let m=model31();let e=m.edges.find(x=>x.def&&m.nodes.some(n=>n.id===x.from));ux42.addDefinition(m.nodes.find(n=>n.id===e.from),e.def,"")}''')
    vk = pg.evaluate('s=>systems80.createVersion(s)', sys1)
    pg.evaluate('([s,v])=>systems80.switchTo(s,v)', [sys1, vk])
    NEW_ROWS = '''let before=new Set(D.scenarios.flatMap(s=>flat(s)).map(q=>q.c.id));%s;return D.scenarios.flatMap(s=>flat(s)).filter(q=>!before.has(q.c.id)).map(q=>q.c.source31)'''
    got = pg.evaluate('()=>{' + NEW_ROWS % 'let c=ux42.basket().filter(x=>x.type==="definition").at(-1);import31(ux42.resolve(c),"","かごの試験")' + '}')
    check(bool(got) and all(x.get('version80') == vk and x.get('system80') == sys1 for x in got), 'かご: バージョンを分けたあとの登録は今のバージョンを付ける', got[:1])

    pg.evaluate('''()=>{let m=clone(model31());m.nodes.push({id:'nS',target:'到着画面',feature:'表示',group:'到着',type:'画面'});
      m.edges.push({id:'eS',from:m.edges.find(e=>e.def).from,to:screenRef51({group:'到着',target:'到着画面',type:'画面'}),type:'画面遷移',def:clone(m.edges.find(e=>e.def).def)});commit31(m,'到着')}''')
    vs = pg.evaluate('s=>systems80.createVersion(s)', sys1)
    pg.evaluate('([s,v])=>systems80.switchTo(s,v)', [sys1, vs])
    pg.evaluate('''()=>{let m=clone(model31());m.nodes.find(n=>n.id==='nS').feature='確認';commit31(m,'到着の機能')}''')
    cs = pg.evaluate('([s,a,b])=>systems80.candidates(s,a,b)', [sys1, vk, vs])
    check(any(x['key'].startswith('regression:e:eS@') for x in cs), '候補: 画面に着く遷移を、その画面の機能の変更で回帰に出す', [x['key'] for x in cs])

    vt = pg.evaluate('s=>systems80.createVersion(s)', sys1)
    pg.evaluate('([s,v])=>systems80.switchTo(s,v)', [sys1, vt])
    pg.evaluate('''()=>{let m=clone(model31());m.nodes.push({id:'nT',target:'追加画面',feature:'登録',group:'追加',type:'画面'});
      let d=clone(m.edges.find(e=>e.def).def);d.action='追加の操作';d.target='追加画面';d.feature='登録';m.edges.push({id:'eT',from:'nT',to:'m1',type:'画面遷移',def:d});commit31(m,'追加')}''')
    ct = pg.evaluate('([s,a,b])=>systems80.candidates(s,a,b)', [sys1, vs, vt])
    pair = [x for x in ct if x['key'] in (f'diff:n:nT@{sys1}/{vt}', f'diff:e:eT@{sys1}/{vt}')]
    check(len(pair) == 2 and all(x['selected'] and x['definition'] for x in pair), '候補: 足した機能とその遷移の両方を出す', [x['key'] for x in pair])
    both = pg.evaluate('c=>{' + NEW_ROWS % 'systems80.createTests(c,"重複の試験")' + '}', pair)
    check([x['id'] for x in both].count('eT') == 1, '候補: 同じ遷移を二重に試験にしない', [x['id'] for x in both])
    made2 = pg.evaluate('([s,a,b])=>systems80.candidates(s,a,b)', [sys1, vs, vt])
    check(all(x['created'] for x in made2 if x['key'] in {y['key'] for y in pair}), '候補: 重ねて除いた候補も作成済みと分かる')
    for one in pair:
        rows = pg.evaluate('c=>{' + NEW_ROWS % 'systems80.createTests([c],"片方の試験")' + '}', one)
        check([x['id'] for x in rows].count('eT') == 1, '候補: 片方だけ選んでも試験を作る ' + one['key'].split('@')[0], rows)

    nb = pg.evaluate('''()=>{let ref=screenRef51({group:'B',target:'B画面',type:'画面'}),nodes=[{id:'nA',target:'A画面',feature:'押す',group:'A',type:'画面'},{id:'nB1',target:'B画面',feature:'表示',group:'B',type:'画面'},{id:'nC',target:'C画面',feature:'',group:'C',type:'画面'},{id:'nZ',target:'Z画面',feature:'',group:'Z',type:'画面'}];
      let make=(id,label)=>({id,lineage:id==='q'?{'n:nA':'p','n:nB1':'p','n:nC':'p','n:nZ':'p','e:e0':'p','e:e1':'p','e:e2':'p','f:f1':'p'}:{},links:[],data:{assets31:{nodes:clone(nodes),edges:[{id:'e0',from:'nZ',to:'nA',type:'画面遷移'},{id:'e1',from:'nA',to:ref,type:'画面遷移',label},{id:'e2',from:'nB1',to:'nC',type:'画面遷移'}],flows:[{id:'f1',name:'B画面のフロー',actions:[{target:'B画面',feature:'表示'}]}]}}});
      let a=make('p','前'),b=make('q','後');return candidates80({system:'s',base:'p',target:'q',diff:diff80(a,b),baseData:a.data,targetData:b.data}).map(x=>x.key)}''')
    check('regression:e:e2@s/q' in nb and 'regression:e:e0@s/q' in nb, '候補: 画面への遷移を変えたら、その画面の機能から出る遷移と手前の遷移を回帰に出す', nb)
    check('regression:f:f1@s/q' in nb, '候補: 画面への遷移を変えたら、その画面の機能を含む業務フローを回帰に出す', nb)

    COV = '''()=>{let m=model31(),c=m.changes.find(x=>x.id==='change1'),i=c.impacts.find(x=>x.kind!=='影響なし'),n=m.nodes.find(x=>x.id===i.node);return [coverage31(m,c).find(x=>x.node===i.node).count,ux52.assess().defs.find(x=>x.kind==='影響対象'&&x.id===c.id&&x.name.endsWith(nodeName31(n))).linked]}'''
    ADD = '''label=>{let m=model31(),c=m.changes.find(x=>x.id==='change1'),i=c.impacts.find(x=>x.kind!=='影響なし'),n=m.nodes.find(x=>x.id===i.node),d=clone(m.edges.find(e=>e.def).def);d.target=n.target;d.feature=n.feature;d.action=label;import31([{id:'cov',type:'edge',defs:[d]}],'change1',label)}'''
    reload(pg, old)
    c0 = pg.evaluate(COV)
    pg.evaluate(ADD, '旧の試験')
    c1 = pg.evaluate(COV)
    check(c1 == [c0[0] + 1, c0[1] + 1], '集計: systems80 の無いデータでは今まで通り数える', [c0, c1])
    nv = pg.evaluate('()=>systems80.createVersion()')
    st = pg.evaluate('()=>systems80.list()')
    sy, ov = st['active']['system'], st['active']['version']
    check(pg.evaluate(COV) == c1 and saved(pg)['systems80'].get('origin80') == {'system': sy, 'version': ov}, '集計: バージョンを足しても元のバージョンではバージョンの印の無い試験を数え、元のバージョンを記録する', pg.evaluate(COV))
    pg.evaluate('([s,v])=>systems80.switchTo(s,v)', [sy, nv])
    check(pg.evaluate(COV) == [0, 0], '集計: 新しいバージョンでは元のバージョンの試験を数えない', pg.evaluate(COV))
    pg.evaluate(ADD, '新の試験')
    check(pg.evaluate(COV) == [1, 1], '集計: 新しいバージョンで作った試験はそのバージョンで数える', pg.evaluate(COV))
    cp = pg.evaluate('''()=>{let q=D.scenarios.flatMap(s=>flat(s)).find(q=>q.c.source31?.id==='cov'&&!q.c.source31.version80);return cloneBranch17(q.c,3,new Map()).source31}''')
    check(cp is None, '集計: 複製した試験は改修の集計に入らない', cp)
    pg.evaluate('([s,v])=>systems80.switchTo(s,v)', [sy, ov])
    check(pg.evaluate(COV) == c1, '集計: 元のバージョンに戻ると新しいバージョンの試験を数えない', pg.evaluate(COV))
    pg.evaluate('([s,v])=>systems80.switchTo(s,v)', [sy, nv])
    pg.evaluate('([s,v])=>systems80.removeVersion(s,v)', [sy, ov])
    gone = saved(pg)
    reload(pg, gone)
    check(pg.evaluate(COV) == [1, 1] and pg.evaluate('()=>systems80.list().active.version') == nv, '集計: 元のバージョンを消しても保存・再読込でき、バージョンの印の無い試験はどのバージョンにも数えない', pg.evaluate(COV))

    for label, value in [('U+0085', '\u0085'), ('U+FEFF', '\uFEFF'), ('空白', ' \u3000 '), ('101 文字', 'x' * 101)]:
        check(fails(pg, 'systems80.addSystem(' + json.dumps(value) + ')') != '', '名前: ' + label + 'の名前を断る')
    for label, value, want in [('前後の空白', ' \u00A0前後\u0085 ', '前後'), ('100 文字', 'y' * 100, 'y' * 100), ('間に U+0085 を含む', 'A\u0085B', 'A\u0085B')]:
        made = pg.evaluate('v=>{let id=systems80.addSystem(v);return systems80.list().systems.find(x=>x.id===id).name}', value)
        check(made == want, '名前: ' + label + 'の名前を受ける', made)
    base = saved(pg)
    for label, value in [('空', ''), ('空白だけ', '  '), ('U+0085 だけ', '\u0085'), ('U+FEFF だけ', '\uFEFF'), ('101 文字', 'x' * 101)]:
        for where in ('system', 'version'):
            bad = json.loads(json.dumps(base))
            if where == 'system':
                bad['systems80']['systems'][0]['name'] = value
            else:
                bad['systems80']['systems'][0]['versions'][0]['label'] = value
            check(pg.evaluate('s=>{try{validateBackup(s);return ""}catch(e){return e.message}}', bad) != '', '検証: ' + where + ' の名前が' + label + 'なら断る')
    for value in ['\u00A0', '\u3000']:
        bad = json.loads(json.dumps(base))
        bad['systems80']['origin80'] = value
        check(pg.evaluate('s=>{try{validateBackup(s);return ""}catch(e){return e.message}}', bad) != '', '検証: 元のバージョンの記録が object でなければ断る')
    bad = json.loads(json.dumps(base))
    bad['systems80']['origin80'] = {'system': sy}
    check(pg.evaluate('s=>{try{validateBackup(s);return ""}catch(e){return e.message}}', bad) != '', '検証: 元のバージョンの記録にバージョンが無ければ断る')

    reload(pg, old)
    pg.evaluate('()=>systems80.createVersion()')
    fs = pg.evaluate('()=>systems80.list().active')
    pg.evaluate('a=>systems80.fix(a.system,a.version)', fs)
    before = pg.evaluate('()=>JSON.stringify(D.assets31)')
    check(fails(pg, 'model31().nodes.push({id:"zz"})') != '' and fails(pg, 'model31().nodes[0].target="x"') != '' and fails(pg, 'delete model31().edges') != '', '確定: 確定したバージョンでは model31 から書き換えられない')
    check(pg.evaluate('()=>model31()===model31()&&model31().nodes===model31().nodes'), '確定: 確定したバージョンの model31 は参照のたびに複製しない')
    broken = pg.evaluate('''()=>{let out=[];for(let p of ['home42','scenarios','design','run','summary','io','assets']){try{setPage(p);render();if(p==='assets')for(let t of ['nodes','edges','flows','changes','add','exchange','db49'])assetMenu31(t)}catch(e){out.push(p+':'+e.message)}}setPage('home42');render();return out}''')
    check(not broken and pg.evaluate('()=>JSON.stringify(D.assets31)') == before, '確定: 確定したバージョンの各画面を描画でき、資産は変わらない', broken)
    check(pg.evaluate('()=>JSON.stringify(clone(model31()))') == before, '確定: 確定したバージョンの model31 を複製できる')

    LINKS = '''()=>{let d=ux52.assess().defs,pick=(k,i)=>d.find(x=>x.kind===k&&x.id===i).linked;return [pick('遷移','edge0'),pick('業務フロー','flow1'),ux43.stats().registered,[...trace75.statuses().values()].filter(x=>x!=='missing').length]}'''

    def node_views():
        pg.evaluate('setPage("assets");assetMenu31("nodes")')
        pg.wait_for_timeout(500)
        out = pg.evaluate('''()=>{let rows=[...document.querySelectorAll('.assetNode31')],row=rows.find(r=>r.dataset.node47==='m1');return [[...row.querySelectorAll('small')].map(x=>x.textContent).find(t=>t.startsWith('参照操作')),row.querySelector('.meta47').textContent.includes('試験未登録')]}''')
        pg.evaluate('()=>{let n=model31().nodes.find(n=>n.id==="m1");ux48.screenView({group:n.group,target:n.target,type:n.type})}')
        pg.wait_for_timeout(500)
        out.append(pg.evaluate('()=>(document.querySelector(".defMeta54")?.textContent.match(/(\\d+)関連試験/)||[])[1]'))
        pg.evaluate('nodePick31("m1")')
        pg.wait_for_timeout(300)
        out.append(pg.evaluate('()=>document.querySelector("#assetForm312").textContent.includes("試験未登録")'))
        pg.evaluate('document.querySelectorAll("dialog[open]").forEach(d=>d.close())')
        pg.evaluate('setPage("assets");assetMenu31("edges")')
        pg.wait_for_timeout(500)
        pg.evaluate('detail33("node","m1")')
        pg.wait_for_timeout(300)
        out.append(pg.evaluate('()=>(document.body.textContent.match(/関連する試験操作 \\((\\d+)\\)/)||[])[1]'))
        return out

    reload(pg, old)
    pg.evaluate('()=>{import31([{id:"edge0",type:"edge",defs:[model31().edges.find(e=>e.id==="edge0").def]}],"change1","辺の試験")}')
    links0 = pg.evaluate(LINKS)
    views0 = node_views()
    check(all(links0) and views0[0] != '参照操作 0件' and views0[1] is False and views0[2] != '0' and views0[3] is False and views0[4] != '0', '網羅: systems80 の無いデータでは今まで通り数える', [links0, views0])
    nv = pg.evaluate('()=>systems80.createVersion()')
    st = pg.evaluate('()=>systems80.list()')
    sy, ov = st['active']['system'], st['active']['version']
    check(pg.evaluate(LINKS) == links0, '網羅: 元のバージョンでは今まで通り数える', pg.evaluate(LINKS))
    total = pg.evaluate('()=>ux43.stats().all.length')
    pg.evaluate('([s,v])=>systems80.switchTo(s,v)', [sy, nv])
    check(pg.evaluate(LINKS) == [0, 0, 0, 0], '網羅: 試験の無い新しいバージョンでは遷移・業務フロー・図を関連済みにしない', pg.evaluate(LINKS))
    check(pg.evaluate('()=>ux43.stats().all.length') == total, '網羅: 全バージョンの試験の件数は変えない')
    views1 = node_views()
    check(views1 == ['参照操作 0件', True, '0', True, '0'], '網羅: 新しいバージョンの対象機能は他のバージョンの試験を数えない', views1)

    reload(pg, old)
    nv = pg.evaluate('()=>systems80.createVersion()')
    st = pg.evaluate('()=>systems80.list()')
    text = json.dumps(saved(pg), ensure_ascii=False)
    sy, ov = st['active']['system'], st['active']['version']
    for real, fake in [(sy, '1' * 36), (ov, '2' * 36), (nv, '3' * 36)]:
        text = text.replace(real, fake)
    sy, ov, nv = '1' * 36, '2' * 36, '3' * 36
    reload(pg, json.loads(text))
    pg.evaluate('([s,v])=>systems80.switchTo(s,v)', [sy, nv])
    long_edge = 'e' * 128
    pg.evaluate('''id=>{let m=clone(model31()),d=clone(m.edges.find(e=>e.def).def);d.action='長いIDの操作';m.edges.push({id,from:m.edges.find(e=>e.def).from,to:'m3',type:'業務引継ぎ',def:d});commit31(m,'長いID')}''', long_edge)
    pg.evaluate('([s,v])=>systems80.switchTo(s,v)', [sy, ov])
    cl = pg.evaluate('([s,a,b])=>systems80.candidates(s,a,b)', [sy, ov, nv])
    one = next(x for x in cl if x['key'] == f'diff:e:{long_edge}@{sy}/{nv}')
    rows = pg.evaluate('c=>{' + NEW_ROWS % 'systems80.createTests([c],"長いIDの試験")' + '}', one)
    check(len(rows) == 1 and rows[0].get('version80') == nv and rows[0].get('system80') == sy and rows[0].get('base80') == ov and rows[0].get('key80') == one['key'], 'バージョンの印: 長いIDの候補でも対象のバージョンを保存する', rows)
    again = pg.evaluate('([s,a,b])=>systems80.candidates(s,a,b)', [sy, ov, nv])
    check(next(x for x in again if x['key'] == one['key'])['created'], 'バージョンの印: 長いIDの候補も作成済みと分かる')

    moved = pg.evaluate('''()=>{let nodes=['A','B','C','P','Q'].map(k=>({id:'n'+k,target:k+'画面',feature:k+'機能',group:k,type:'画面'}));
      let make=(id,to)=>({id,lineage:id==='q'?Object.fromEntries([...nodes.map(n=>'n:'+n.id),'e:e1','e:eB','e:eP','f:fB','f:fC'].map(k=>[k,'p'])):{},links:[],data:{assets31:{nodes:clone(nodes),edges:[{id:'e1',from:'nA',to,type:'画面遷移'},{id:'eB',from:'nB',to:'nQ',type:'画面遷移'},{id:'eP',from:'nP',to:'nB',type:'画面遷移'}],flows:[{id:'fB',name:'Bのフロー',actions:[{target:'B画面',feature:'B機能'}]},{id:'fC',name:'Cのフロー',actions:[{target:'C画面',feature:'C機能'}]}]}}});
      let a=make('p','nB'),b=make('q','nC');return candidates80({system:'s',base:'p',target:'q',diff:diff80(a,b),baseData:a.data,targetData:b.data}).map(x=>x.key)}''')
    check('regression:e:eB@s/q' in moved and 'regression:e:eP@s/q' in moved and 'regression:f:fB@s/q' in moved, '候補: 遷移の行き先を変えたら、変更前の端点の隣と業務フローも回帰に出す', moved)
    check('regression:f:fC@s/q' in moved, '候補: 遷移の行き先を変えたら、変更後の端点の業務フローも回帰に出す', moved)

    reload(pg, old)
    nv = pg.evaluate('()=>systems80.createVersion()')
    st = pg.evaluate('()=>systems80.list()')
    sy, ov = st['active']['system'], st['active']['version']
    pg.evaluate('([s,v])=>systems80.switchTo(s,v)', [sy, nv])
    pg.evaluate('''()=>{let m=clone(model31()),base=m.edges.find(e=>e.def).def,def=(action,target,feature)=>({...clone(base),action,target,feature});
      m.nodes.push({id:'nM',target:'複数画面',feature:'複数',group:'複数',type:'画面'});
      m.edges.push({id:'eM1',from:'nM',to:'m1',type:'画面遷移',def:def('操作一','複数画面','複数')},{id:'eM2',from:'nM',to:'m2',type:'画面遷移',def:def('操作二','複数画面','複数')});
      m.flows.push({id:'fM',name:'同じ操作を二回',actions:[def('繰り返し','複数画面','複数'),def('繰り返し','複数画面','複数')]});commit31(m,'複数')}''')

    def pick(key):
        return next(x for x in pg.evaluate('([s,a,b])=>systems80.candidates(s,a,b)', [sy, ov, nv]) if x['key'] == f'{key}@{sy}/{nv}')

    def make_rows(c):
        return pg.evaluate('c=>{' + NEW_ROWS % 'systems80.createTests([c],"不足の試験")' + '}', c)

    def drop(action):
        return pg.evaluate('''action=>{let hit=D.scenarios.flatMap(s=>flat(s)).filter(q=>q.c.source31?.key80&&q.c.action===action).at(-1);let walk=v=>{if(Array.isArray(v)){let i=v.indexOf(hit.c);if(i>=0){v.splice(i,1);return true}return v.some(walk)}return !!v&&typeof v==='object'&&Object.values(v).some(walk)};return walk(D.scenarios)}''', action)

    for key, removed, label in [('diff:n:nM', '操作二', '機能の2遷移'), ('diff:f:fM', '繰り返し', '同じ中身が2件のフロー')]:
        first = make_rows(pick(key))
        check(len(first) == 2 and pick(key)['created'], f'不足: {label}を作ると作成済みになる', first)
        full = make_rows(pick(key))
        check(len(full) == 2, f'不足: {label}の作成済みの候補を選ぶと全部を作る', full)
        check(drop(removed) and pick(key)['created'], f'不足: {label}は必要な数が残っていれば作成済み')
        drop(removed)
        if key == 'diff:f:fM':
            drop(removed)
        left = pick(key)
        check(not left['created'] and left['selected'], f'不足: {label}の操作が足りなければ未作成に戻す', left['created'])
        if key == 'diff:n:nM':
            check(pick('diff:e:eM1')['created'] and not pick('diff:e:eM2')['created'], '不足: 残っている遷移だけの候補は作成済みのまま')
        added = make_rows(left)
        if key == 'diff:f:fM':
            check(len(added) == 2 and pick(key)['created'], f'不足: {label}は欠けたら新しいシナリオに全部を作る', added)
        else:
            check(len(added) == 1 and pick(key)['created'], f'不足: {label}は足りない分だけ作る', added)

    pg.evaluate('''()=>{let m=clone(model31()),base=m.edges.find(e=>e.def).def;
      m.flows.push({id:'fAB',name:'AからB',actions:[{...clone(base),action:'順序A'},{...clone(base),action:'順序B'}]});commit31(m,'順序')}''')
    ab = make_rows(pick('diff:f:fAB'))
    check([x['id'] for x in ab] == ['fAB', 'fAB'] and pick('diff:f:fAB')['created'], '順序: 業務フローを作ると作成済みになる', ab)
    drop('順序A')
    gone = pick('diff:f:fAB')
    check(not gone['created'], '順序: 業務フローの最初の操作を消すと未作成に戻す', gone['created'])
    make_rows(gone)
    runs = pg.evaluate('''()=>D.scenarios.map(s=>ordered(s).filter(q=>q.c.source31?.key80?.startsWith('diff:f:fAB')).map(q=>q.c.action)).filter(x=>x.length)''')
    check(runs == [['順序B'], ['順序A', '順序B']] and pick('diff:f:fAB')['created'], '順序: 欠けた業務フローは元を残し、新しいシナリオに順序どおり全部を作る', runs)
    pg.evaluate('''()=>{let s=D.scenarios.find(s=>ordered(s).some(q=>q.c.action==='順序A'));s.order=[...ordered(s)].reverse().map(q=>q.c.id)}''')
    check(not pick('diff:f:fAB')['created'], '順序: 業務フローの操作の順が違えば未作成にする')

    reload(pg, old)
    nv = pg.evaluate('()=>systems80.createVersion()')
    st = pg.evaluate('()=>systems80.list()')
    sy, ov = st['active']['system'], st['active']['version']
    pg.evaluate('([s,v])=>systems80.switchTo(s,v)', [sy, nv])
    hub = pg.evaluate('''()=>{let m=clone(model31()),e=m.edges.find(x=>x.def&&m.nodes.some(n=>n.id===x.from));m.nodes.find(n=>n.id===e.from).group='変えた群';commit31(m,'群');return [e.from,e.id]}''')
    pair = [pick(f'diff:n:{hub[0]}'), pick(f'regression:e:{hub[1]}')]
    rows = pg.evaluate('c=>{' + NEW_ROWS % 'systems80.createTests(c,"重ねの試験")' + '}', pair)
    check([x['id'] for x in rows].count(hub[1]) == 1, '重ね: 機能の変更と出発遷移の回帰を両方選んでも同じ操作は1件', rows)
    check(pick(f'diff:n:{hub[0]}')['created'] and pick(f'regression:e:{hub[1]}')['created'], '重ね: まとめた操作で両方の候補が作成済みになる')

    check(not errors,'ページの例外がない', errors[:3])
    browser.close()

print(f'失敗 {len(failures)} 件', failures)
sys.exit(1 if failures else 0)
