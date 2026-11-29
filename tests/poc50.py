from pathlib import Path
from playwright.sync_api import sync_playwright
from ui_source import review_mock73
import shutil,json
R=Path(__file__).resolve().parents[1];out=R/'tests/ui50';out.mkdir(exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);pg=b.new_page(viewport={'width':1440,'height':900});pg.set_default_timeout(5000);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.on('dialog',lambda d:d.accept());pg.set_content(review_mock73());f=pg.frame_locator('#app');f.locator('.home54').wait_for();fr=pg.frames[1]
 fr.evaluate("setPage('assets');assetMenu31('edges')");f.locator('.grouped40[data-layout40=ready]').wait_for();pg.wait_for_timeout(200)
 fr.evaluate('edgeDialog31()');f.locator('#edgeFields50').wait_for();pg.wait_for_timeout(250)
 assert f.locator('#chooser50').is_hidden() and not f.locator('.details50').evaluate('(x)=>x.open')
 f.locator('#fromPick50').click();f.locator('#chooser50 input').fill('地点を選ぶ');f.locator('#chooser50 button').filter(has_text='地点を選ぶ').click();f.locator('#toPick50').click();f.locator('#chooser50 input').fill('開花メモ編集画面');f.locator('#chooser50 button').filter(has_text='画面・確認先そのもの').click();assert '開花メモ編集画面（画面・確認先）' in f.locator('#toPick50').inner_text();assert f.locator('[name=op]').input_value();assert f.locator('#previewLine50').count()==1
 f.locator('[name=op]').fill('操作体験50');f.locator('[name=expect]').fill('期待結果50');pg.screenshot(path=str(out/'editor.png'))
 print('layout',fr.evaluate("(()=>{let a=document.querySelector('.edgeForm50 .inlineFields33'),b=document.querySelector('.edgeForm50 .foot');return [a.clientHeight,a.scrollHeight,b.getBoundingClientRect().bottom,innerHeight]})()"));f.locator('.edgeForm50 button[type=submit]').click();pg.wait_for_timeout(250)
 assert fr.evaluate("model31().edges.some(e=>e.def.action==='操作体験50'&&e.def.actor==='未指定（遷移定義）'&&e.def.arrival50==='screen')"),f.locator('#main').inner_text()[:500]
 print('PASS compact selector, preview, actor optional and screen target');assert fr.evaluate("(()=>{let m=model31(),e=m.edges.find(e=>e.def.action==='操作体験50');return cleanAssets312(m).edges.find(x=>x.id===e.id).def.arrival50==='screen'&&assetsFromSheets312(assetTables312(m)).edges.find(x=>x.id===e.id).def.arrival50==='screen'})()")
 print('PASS definition JSON/XLSX roundtrip')
 fr.evaluate("(()=>{let e=model31().edges.find(e=>e.def.action==='操作体験50');ux42.addCandidates([ux42.makeRoute([e.id])]);ux42.registration(ux42.basket())})()");f.locator('#dialogform [name=actor50]').fill('試験担当者50');f.locator('#dialogform button[type=submit]').click();pg.wait_for_timeout(400);assert fr.evaluate("D.scenarios.some(s=>flat(s).some(q=>q.a.name==='試験担当者50'&&q.c.action==='操作体験50'))");print('PASS actor at test registration')
 fr.evaluate("edgeDialog31(model31().edges.find(e=>e.def.action==='操作体験50').id)");f.locator('[name=op]').fill('編集後50');f.locator('.edgeForm50 button[type=submit]').click();pg.wait_for_timeout(250);assert fr.evaluate("model31().edges.some(e=>e.def.action==='編集後50'&&e.def.actor==='未指定（遷移定義）')");print('PASS edit')
 # Preserve all untouched metadata on legacy edits.
 fr.evaluate("window.old50=clone(model31().edges[0]);edgeDialog31(old50.id)");f.locator('.details50 summary').click();f.locator('[name=env]').fill('変更環境50');f.locator('.edgeForm50 button[type=submit]').click();pg.wait_for_timeout(200);assert fr.evaluate("(()=>{let e=model31().edges.find(e=>e.id===old50.id);let d=clone(e.def);d.env=old50.def.env;if(!old50.def.arrival50)delete d.arrival50;return JSON.stringify(d)===JSON.stringify(old50.def)&&e.from===old50.from&&e.to===screenRef51(target51(model31(),old50.to))})()");print('PASS legacy ID and remaining definition preserved')
 fr.evaluate('edgeDialog31()');f.locator('#fromPick50').click();f.locator('#chooser50 input').fill('地点を選ぶ');f.locator('#chooser50 button').filter(has_text='地点を選ぶ').click();f.locator('#toPick50').click();f.locator('#chooser50 input').fill('開花メモ編集画面');f.locator('#chooser50 button').filter(has_text='画面・確認先そのもの').click();f.locator('[name=op]').fill('連続登録50');f.get_by_role('button',name='保存して続ける',exact=True).click();f.locator('#edgeFields50').wait_for();assert fr.evaluate("model31().edges.some(e=>e.def.action==='連続登録50')");assert f.locator('#fromPick50').inner_text()=='遷移元を選択';print('PASS save and continue')
 assert not errors,errors;b.close()
