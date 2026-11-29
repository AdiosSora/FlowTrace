'use strict';
(()=>{
const FIXED_NOTE='確定したバージョンです。編集するには確定を解除するか、新しいバージョンを作ってください';
const api=window.systems80;
let owner=null,panel=false,wide='',pickSys='',pickBase='',pickTarget='';

const raw=()=>D.systems80||null;
const plainName=()=>String(D.project||'').trim().slice(0,100)||'システム1';
function info(){let l=api.list();if(!l.migrated)return {l,system:null,version:null};let system=l.systems.find(s=>s.id===l.active.system),version=system.versions.find(v=>v.id===l.active.version);return {l,system,version}}
function assetsOf(sys,ver){let a=raw()?.active;if(a&&a.system===sys&&a.version===ver)return D.assets31||{nodes:[]};return raw()?.systems.find(s=>s.id===sys)?.versions.find(v=>v.id===ver)?.data?.assets31||{nodes:[]}}
function nodeText(sys,ver,ref){let n=(assetsOf(sys,ver).nodes||[]).find(v=>v.id===ref);return n?nodeName31(n):''}
const versionText=v=>v.label+(v.state==='fixed'?'（確定）':'（編集中）');
const dayText=s=>{let d=new Date(s||'');return Number.isNaN(d.getTime())?'-':d.toLocaleDateString('ja-JP')};
const btn=(text,act,cls='small',data='',off=false)=>B(text,act,cls,'',data+(off?' disabled':''));
const data80=(sys,ver)=>`data-sys="${esc(sys||'')}" data-ver="${esc(ver||'')}"`;

function canEdit(){if(!api.fixed())return true;notify(FIXED_NOTE);return false}
window.systems80ui={canEdit};

function redraw(){assetMenu31(assetTab31)}
function attempt(fn){try{fn();return true}catch(e){notify(e.message);return false}}
function go(sys,ver){let tab=assetTab31;api.switchTo(sys,ver);selected33=null;connect33=null;assetProject311=D;assetFilter31='';assetChange31='';owner=D;pickSys='';pickBase='';pickTarget='';assetTab31=tab;assetMenu31(tab)}
function ask(title,body,ok,handler){modal(title,body+'<p class="s80err" role="alert" hidden></p>',ok,f=>{try{handler(f)}catch(e){let p=dlg.querySelector('.s80err');if(p&&dlg.open){p.hidden=false;p.textContent=e.message}else notify(e.message)}})}
function free(){if(!ready17())return false;if(assetDirty312){notify('編集中の内容を保存または破棄してから操作してください');return false}return true}

function barHtml(){let {l,system,version}=info();
 let systems=`<select id="s80system" aria-label="システム">${options31(l.migrated?l.systems.map(s=>[s.id,s.name]):[['',plainName()]],system?.id||'')}</select>`;
 let versions=l.migrated?`<select id="s80version" aria-label="バージョン">${options31(system.versions.map(v=>[v.id,versionText(v)]),version.id)}</select>`:'<b class="s80name">v1.0</b>';
 let items=btn('このバージョンから新しいバージョン','s80newVersion','small','data-icon63="copy"')+(l.migrated?btn('バージョンを比較','s80diff','small','data-icon63="compare"')+(version.state==='fixed'?btn('確定を解除','s80unfix','small','data-icon63="undo"'):btn('バージョンを確定','s80fix','small','data-icon63="check"'))+btn('バージョンの一覧・連携','s80panel'):'');
 items=items.replace(/<button /g,'<button role="menuitem" tabindex="-1" ');
 return `<div class="s80bar" id="s80bar"><div class="s80group"><span class="s80label">システム</span>${systems}${l.migrated?btn('全システムの連携図','s80map',wide==='map'?'small primary':'small'):''}${btn('＋ システム追加','s80addSystem')}</div><div class="s80group"><span class="s80label">バージョン</span>${versions}<div id="s80actions" class="s80actions">${btn('バージョン操作 ▾','s80menu','small','id="s80menuButton" data-icon63="more" aria-haspopup="menu" aria-controls="s80menu" aria-expanded="false"')}<div id="s80menu" role="menu" aria-labelledby="s80menuButton" hidden>${items}</div></div></div></div>${l.fixed?`<div class="s80fixed" id="s80fixed" role="status">${FIXED_NOTE}</div>`:''}`}

function closeMenu(focus=false){let menu=$('s80menu'),button=$('s80menuButton');if(!menu||menu.hidden)return;menu.hidden=true;button?.setAttribute('aria-expanded','false');if(focus)button?.focus()}
function openMenu(last=false){let menu=$('s80menu');if(!menu)return;menu.hidden=false;$('s80menuButton').setAttribute('aria-expanded','true');let items=menu.querySelectorAll('[role=menuitem]');items[last?items.length-1:0]?.focus()}
document.addEventListener('pointerdown',e=>{if(!e.target.closest?.('#s80actions'))closeMenu()},true);
document.addEventListener('focusin',e=>{if(!e.target.closest?.('#s80actions'))closeMenu()},true);
document.addEventListener('keydown',e=>{let menu=$('s80menu'),button=$('s80menuButton');if(!menu)return;
 if(e.target===button&&['ArrowDown','ArrowUp'].includes(e.key)){e.preventDefault();e.stopImmediatePropagation();openMenu(e.key==='ArrowUp');return}
 if(menu.hidden)return;
 if(e.key==='Escape'||e.key==='Tab'){closeMenu(true);if(e.key==='Escape'){e.preventDefault();e.stopImmediatePropagation()}return}
 if(!menu.contains(e.target)||!['ArrowDown','ArrowUp','Home','End'].includes(e.key))return;
 e.preventDefault();e.stopImmediatePropagation();let items=[...menu.querySelectorAll('[role=menuitem]')],i=items.indexOf(document.activeElement),next=e.key==='Home'?0:e.key==='End'?items.length-1:(i+(e.key==='ArrowDown'?1:-1)+items.length)%items.length;items[next]?.focus()
},true);

function panelHtml(){let {l,system,version}=info();
 let rows=system.versions.map(v=>`<tr><td>${esc(v.label)}${v.active?' <span class="s80badge">開いているバージョン</span>':''}</td><td>${v.state==='fixed'?'確定':'編集中'}</td><td>作成 ${esc(dayText(v.createdAt))}${v.fixedAt?'<br>確定 '+esc(dayText(v.fixedAt)):''}</td><td><div class="row">${v.active?'':btn('開く','s80open','small',data80(system.id,v.id))}${btn('名前変更','s80renameVersion','small',data80(system.id,v.id))}${btn('削除','s80removeVersion','small',data80(system.id,v.id),v.active||v.state==='fixed'||system.versions.length<2)}</div></td></tr>`).join('');
 let systems=l.systems.map(s=>{let on=s.id===system.id;return `<li><span>${esc(s.name)}${on?' <span class="s80badge">開いているシステム</span>':''}</span><span class="row">${btn('名前変更','s80renameSystem','small',data80(s.id,''))}${btn('削除','s80removeSystem','small',data80(s.id,''),on||l.systems.length<2||s.versions.some(v=>v.state==='fixed'))}</span></li>`}).join('');
 let links=version.links.map(k=>{let x=l.systems.find(s=>s.id===k.toSystem),v=x?.versions.find(v=>v.id===k.toVersion),other=k.missing?'<span class="s80missing">相手がありません</span>':esc(`${x.name} ${v.label}`+(k.toNode?' / '+nodeText(x.id,v.id,k.toNode):''));return `<tr data-link80="${esc(k.id)}"><td>${esc(nodeText(system.id,version.id,k.node)||'（機能がありません）')}</td><td>${other}</td><td>${esc(k.label)}</td><td>${btn('削除','s80removeLink','small',`data-link="${esc(k.id)}"`,l.fixed)}</td></tr>`}).join('');
 return `<section class="s80card" id="s80panel"><div class="between row"><h3>バージョンの一覧（${esc(system.name)}）</h3>${btn('閉じる','s80panel')}</div><p class="muted">確定したバージョンの図は書き換えません</p><div class="s80scroll"><table class="s80table"><thead><tr><th>バージョン</th><th>状態</th><th>作成日・確定日</th><th>操作</th></tr></thead><tbody>${rows}</tbody></table></div><div class="between row"><h3>システム間の連携（${esc(version.label)}）</h3>${btn('＋ 連携を追加','s80addLink','small','',l.fixed||l.systems.length<2)}</div>${l.systems.length<2?'<p class="muted">連携を追加するには、相手になるシステムが必要です</p>':''}${links?`<div class="s80scroll"><table class="s80table"><thead><tr><th>このバージョンの機能</th><th>相手のシステム・バージョン・機能</th><th>内容</th><th></th></tr></thead><tbody>${links}</tbody></table></div>`:'<p class="muted">このバージョンの連携はまだありません</p>'}<h3>システム</h3><ul class="s80list">${systems}</ul></section>`}

function mapHtml(){let {l}=info(),shown=l.systems.map(s=>({s,v:s.versions.find(v=>v.active)||s.versions[s.versions.length-1]}));
 let cols=Math.max(1,Math.ceil(Math.sqrt(shown.length))),rows=Math.ceil(shown.length/cols),W=cols*340,H=rows*190;
 let at=new Map(shown.map((x,i)=>[x.s.id,{x:40+(i%cols)*340,y:40+Math.floor(i/cols)*190}])),pairs=new Map(),items=[];
 for(let {s,v} of shown)for(let k of v.links){let t=l.systems.find(x=>x.id===k.toSystem),tv=t?.versions.find(x=>x.id===k.toVersion),from=`${s.name} ${v.label} / ${nodeText(s.id,v.id,k.node)||'（機能がありません）'}`,to=k.missing?'相手がありません':`${t.name} ${tv.label}`+(k.toNode?' / '+nodeText(t.id,tv.id,k.toNode):'');items.push(`<li>${esc(from)} → <span${k.missing?' class="s80missing"':''}>${esc(to)}</span>${k.label?'：'+esc(k.label):''}</li>`);if(!k.missing){let key=s.id+'>'+t.id;pairs.set(key,{from:s.id,to:t.id,count:(pairs.get(key)?.count||0)+1})}}
 let lines=[...pairs.values()].map(p=>{let a=at.get(p.from),b=at.get(p.to),ax=a.x+120,ay=a.y+40,bx=b.x+120,by=b.y+40,dx=bx-ax,dy=by-ay,len=Math.hypot(dx,dy)||1,cut=Math.min(Math.abs(dx)?128/Math.abs(dx):9,Math.abs(dy)?48/Math.abs(dy):9),ox=-dy/len*9,oy=dx/len*9,x1=ax+dx*cut+ox,y1=ay+dy*cut+oy,x2=bx-dx*cut+ox,y2=by-dy*cut+oy,tx=(x1+x2)/2+ox*1.4,ty=(y1+y2)/2+oy*1.4+4;return `<path class="s80line" d="M${x1} ${y1}L${x2} ${y2}" marker-end="url(#s80arrow)"/><text class="s80count" x="${tx}" y="${ty}" text-anchor="middle">${p.count}件</text>`}).join('');
 let boxes=shown.map(({s,v})=>{let p=at.get(s.id),name=s.name.length>16?s.name.slice(0,15)+'…':s.name;return `<g data-map80="${esc(s.id)}"><title>${esc(s.name)}</title><rect class="s80box${s.id===l.active.system?' on':''}" x="${p.x}" y="${p.y}" width="240" height="80" rx="6"/><text class="s80boxName" x="${p.x+120}" y="${p.y+34}" text-anchor="middle">${esc(name)}</text><text class="s80boxVersion" x="${p.x+120}" y="${p.y+60}" text-anchor="middle">${esc(versionText(v))}</text></g>`}).join('');
 return `<section class="s80card" id="s80map"><div class="between row"><h3>全システムの連携図</h3>${btn('図を閉じる','s80map')}</div><p class="muted">開いているシステムは開いているバージョン、ほかのシステムは一覧で最後のバージョンを表示します</p><div class="s80scroll"><svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="全システムの連携図"><defs><marker id="s80arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path class="s80head" d="M0 0L10 5L0 10z"/></marker></defs>${lines}${boxes}</svg></div><h3>連携の一覧</h3>${items.length?`<ul class="s80links">${items.join('')}</ul>`:'<p class="muted">表示しているバージョンに連携はありません</p>'}</section>`}

function diffPick(){let {l,system,version}=info();let s=l.systems.find(x=>x.id===pickSys)||system;pickSys=s.id;let has=v=>s.versions.some(x=>x.id===v);if(!has(pickTarget))pickTarget=s.id===system.id?version.id:s.versions[s.versions.length-1].id;if(!has(pickBase)){let t=s.versions.find(v=>v.id===pickTarget),i=s.versions.indexOf(t);pickBase=has(t.from)?t.from:(s.versions[i-1]||s.versions.find(v=>v.id!==pickTarget)||t).id}return s}
const KIND={node:'対象・機能',edge:'画面遷移',flow:'業務フロー',link:'連携'};
function diffHtml(){let s=diffPick(),head=`<div class="between row"><h3>バージョンの違いから試験を作る（${esc(s.name)}）</h3>${btn('比較を閉じる','s80diff')}</div><div class="row s80pick"><label class="field">比較元<select id="s80base">${options31(s.versions.map(v=>[v.id,versionText(v)]),pickBase)}</select></label><label class="field">比較先<select id="s80target">${options31(s.versions.map(v=>[v.id,versionText(v)]),pickTarget)}</select></label></div>`;
 if(pickBase===pickTarget)return `<section class="s80card" id="s80diff">${head}<p class="muted">比較するバージョンが2つ必要です。違うバージョンを選んでください</p></section>`;
 let d,list;try{d=api.diff(s.id,pickBase,pickTarget);list=api.candidates(s.id,pickBase,pickTarget)}catch(e){return `<section class="s80card" id="s80diff">${head}<p class="s80missing">${esc(e.message)}</p></section>`}
 let changes=[['追加',d.added],['変更',d.changed],['削除',d.removed]].flatMap(([t,a])=>a.map(x=>`<li><span class="s80badge">${t}</span> ${KIND[x.kind]||''}：${esc(x.name)}${x.fields?.length?`<small class="muted">（${esc(window.systems80.fieldText(x.fields))}）</small>`:''}</li>`)).join('');
 let row=c=>{let off=c.kind==='removed'||c.manual,note=c.kind==='removed'?'手で確認（試験は作りません）':c.manual?'試験の定義がないため作れません。手で確認してください':'';return `<label class="s80candidate"><input type="checkbox" data-key80="${esc(c.key)}" ${off?'disabled':''} ${!off&&!c.created&&c.selected?'checked':''}><span><b>${esc(c.title)}</b><small>${esc(c.reason)}</small>${note?`<small class="s80manual">${note}</small>`:''}</span>${c.created?'<span class="s80badge s80done">作成済み</span>':''}</label>`};
 let groups=[['追加・変更',c=>c.kind==='diff'],['回帰・連携の候補',c=>c.kind==='regression'],['削除されたもの',c=>c.kind==='removed']].map(([t,f])=>{let a=list.filter(f);return a.length?`<h4>${t}</h4>${a.map(row).join('')}`:''}).join('');
 return `<section class="s80card" id="s80diff">${head}<p id="s80summary"><b>追加 ${d.added.length}</b> ／ <b>変更 ${d.changed.length}</b> ／ <b>削除 ${d.removed.length}</b></p>${changes?`<details><summary>違いの一覧</summary><ul class="s80links">${changes}</ul></details>`:''}<h3>試験の候補</h3>${list.length?groups:'<p class="muted">試験の候補はありません</p>'}<div class="row s80create"><label class="field">新しいシナリオ名<input id="s80scenario" maxlength="200" value="${esc(`${s.name} ${s.versions.find(v=>v.id===pickBase).label}→${s.versions.find(v=>v.id===pickTarget).label} の確認`.slice(0,200))}"></label>${btn('選んだ候補から試験を作る','s80create','primary')}</div><p class="muted">既存の試験・判定・証跡は変更しません</p></section>`}

const caseCount=()=>D.scenarios.reduce((n,s)=>n+flat(s).length,0);
function create(){if(!free())return;let name=$('s80scenario').value.trim();if(!name)return notify('シナリオ名を入力してください');let keys=new Set([...document.querySelectorAll('#s80diff [data-key80]:checked')].map(x=>x.dataset.key80));if(!keys.size)return notify('試験にする候補を選んでください');attempt(()=>{let list=api.candidates(pickSys,pickBase,pickTarget).filter(c=>keys.has(c.key)),before=caseCount();if(!api.createTests(list,name))return;let made=caseCount()-before;notifySaved75(`${made}件の試験を作りました（シナリオ「${name}」）`)})}

function paint(){let form=$('assetForm312');if(!form||page!=='assets')return;if(owner!==D){owner=D;wide='';pickSys='';pickBase='';pickTarget=''}
 for(let el of form.querySelectorAll('#s80bar,#s80fixed,#s80panel,#s80map,#s80diff'))el.remove();
 let body=form.querySelector(':scope>.body'),l=api.list();if(!l.migrated){panel=false;wide=''}
 body.insertAdjacentHTML('beforebegin',barHtml());form.classList.toggle('s80wide',!!wide);form.style.setProperty('--s80h',[...form.querySelectorAll('#s80bar,#s80fixed')].reduce((n,el)=>n+el.offsetHeight,0)+'px');
 let after=body.querySelector(':scope>#assetNotice312'),html=wide==='map'?mapHtml():wide==='diff'?diffHtml():panel?panelHtml():'';
 if(html)after.insertAdjacentHTML('afterend',html);
 let select=$('s80version');if(select)select.onchange=e=>{e.stopPropagation();let target=select.value,{system,version}=info();select.value=version.id;if(free())attempt(()=>go(system.id,target))};
 let systemSelect=$('s80system');if(systemSelect)systemSelect.onchange=e=>{e.stopPropagation();let target=systemSelect.value,{system}=info();systemSelect.value=system?.id||'';if(target&&target!==system?.id)act('s80system',{dataset:{sys:target}})};
 for(let [name,set] of [['s80base',v=>pickBase=v],['s80target',v=>pickTarget=v]]){let el=$(name);if(el)el.onchange=e=>{set(el.value);paint()}}
 for(let el of form.querySelectorAll('#s80bar,#s80diff'))for(let type of ['input','change'])el.addEventListener(type,e=>e.stopPropagation())}

const limit=html=>html.replace('<input ','<input maxlength="100" ');
function addSystem(){if(!free())return;ask('システムを追加',limit(field('システム名','name','',false,true))+'<p class="muted">バージョン v1.0 の空のシステムを作り、そのシステムを開きます。シナリオと証跡は全システムで共有します。</p>','追加',f=>{let name=String(f.get('name')||'').trim(),id80=api.addSystem(name);dlg.close();go(id80,api.list().systems.find(s=>s.id===id80).versions[0].id);notifySaved75('システムを追加しました')})}
function newVersion(){if(!free())return;let {system,version}=info(),count=system?system.versions.length:1;ask('このバージョンから新しいバージョンを作る',limit(field('新しいバージョンの名前','label',`v${count+1}.0`,false,true))+`<p class="muted">${esc(version?.label||'v1.0')} の図をコピーして、新しいバージョンを開きます</p>`,'作成',f=>{let made=api.createVersion(null,null,String(f.get('label')||'').trim());dlg.close();go(api.list().active.system,made);notifySaved75('新しいバージョンを作りました')})}
function rename(title,current,apply){if(!free())return;ask(title,limit(field('名前','name',current,false,true)),'保存',f=>{apply(String(f.get('name')||'').trim());dlg.close();redraw()})}
function addLink(){if(!free())return;let {l,system,version}=info(),nodes=(D.assets31?.nodes||[]);if(!nodes.length)return notify('このバージョンに対象・機能がないため連携を追加できません');let targets=l.systems.filter(s=>s.id!==system.id).flatMap(s=>s.versions.map(v=>[JSON.stringify([s.id,v.id]),`${s.name} ${versionText(v)}`]));
 ask('連携を追加',`<label class="field"><span>このバージョンの機能</span><select name="node">${options31(nodes.map(n=>[n.id,nodeName31(n)]))}</select></label><label class="field"><span>相手のシステム・バージョン</span><select name="target">${options31(targets)}</select></label><label class="field"><span>相手の機能</span><select name="toNode"></select></label><label class="field"><span>内容</span><input name="label" maxlength="200"></label>`,'追加',f=>{let [toSystem,toVersion]=JSON.parse(f.get('target'));api.addLink(system.id,version.id,{node:f.get('node'),toSystem,toVersion,toNode:f.get('toNode'),label:String(f.get('label')||'').trim()});dlg.close();redraw()});
 let target=dlg.querySelector('[name=target]'),fill=()=>{let [s,v]=JSON.parse(target.value);dlg.querySelector('[name=toNode]').innerHTML=options31([['','指定しない'],...(assetsOf(s,v).nodes||[]).map(n=>[n.id,nodeName31(n)])])};target.onchange=fill;fill()}

function act(a,b){let {l,system,version}=info(),sys=b.dataset.sys,ver=b.dataset.ver,named=l.systems.find(s=>s.id===sys),found=named?.versions.find(v=>v.id===ver);
 if(a==='s80menu'){if($('s80menu').hidden)openMenu();else closeMenu(true);return}
 closeMenu(true);
 if(a==='s80addSystem')return addSystem();
 if(a==='s80newVersion')return newVersion();
 if(['s80panel','s80map','s80diff'].includes(a)){if(!free())return;if(a==='s80panel'){panel=!panel||!!wide;wide=''}else{let next=a.slice(3);wide=wide===next?'':next}return redraw()}
 if(a==='s80system'){if(sys===system.id||!free())return;let to=[...named.versions].reverse().find(v=>v.state!=='fixed')||named.versions[named.versions.length-1];return attempt(()=>go(sys,to.id))}
 if(a==='s80open'){if(free())attempt(()=>go(sys,ver));return}
 if(!free())return;
 if(a==='s80create')return create();
 if(a==='s80fix'){if(confirm(`バージョン「${version.label}」を確定しますか？ 確定中は図を書き換えられません。`))attempt(()=>{api.fix(system.id,version.id);redraw()});return}
 if(a==='s80unfix'){if(confirm(`バージョン「${version.label}」の確定を解除しますか？`))attempt(()=>{api.unfix(system.id,version.id);redraw()});return}
 if(a==='s80renameSystem')return rename('システム名を変更',named.name,name=>api.renameSystem(sys,name));
 if(a==='s80renameVersion')return rename('バージョンの名前を変更',found.label,name=>api.renameVersion(sys,ver,name));
 if(a==='s80removeSystem'){if(confirm(`システム「${named.name}」とそのすべてのバージョンを削除しますか？ 元に戻せません。`))attempt(()=>{api.removeSystem(sys);redraw()});return}
 if(a==='s80removeVersion'){if(confirm(`バージョン「${found.label}」を削除しますか？ 元に戻せません。`))attempt(()=>{api.removeVersion(sys,ver);redraw()});return}
 if(a==='s80addLink')return addLink();
 if(a==='s80removeLink'){if(confirm('この連携を削除しますか？'))attempt(()=>{api.removeLink(system.id,version.id,b.dataset.link);redraw()})}}

const formBase=assetForm312;assetForm312=function(...args){let out=formBase(...args);paint();return out};
const menuBase=assetMenu31;assetMenu31=function(...args){let out=menuBase(...args);paint();return out};
const actionBase=action;action=function(b){let a=b.dataset.act;if(a&&a.startsWith('s80'))return act(a,b);return actionBase(b)};
window.addEventListener('error',e=>{if(e.error?.message!=='確定したバージョンは変更できません。確定を解除してください。')return;e.preventDefault();notify(FIXED_NOTE)});
})();
