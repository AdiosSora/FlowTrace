# v0.74: 左ナビは作業工程の表示（#ftSteps）に置き換えたため、画面の切り替えは工程のボタンで行う
# v0.73: 従来の試験実施画面の部品を確かめる試験のため、従来の画面（run73.layout=0）で実行する
from pathlib import Path
from playwright.sync_api import sync_playwright
from ui_source import load_ui
import shutil
R=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);pg=b.new_page(viewport={'width':1440,'height':900},accept_downloads=True);pg.set_default_timeout(7000);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:d.accept());pg.set_content(load_ui(R/'src/TestEvidenceStudio/ui/index.html').replace('<head>','<head><script>const mem52=new Map([["run73.layout","0"]]);Object.defineProperty(window,"localStorage",{value:{getItem:k=>mem52.get(k)||null,setItem:(k,v)=>mem52.set(k,v)}});</script>',1))
 pg.evaluate((R/'mock/patch/demo_fixture.js').read_text().replace("selection=ordered()[1].c.id;setPage('design')","selection=ordered()[1].c.id;setPage('home42')"));pg.locator('.home54').wait_for();assert pg.locator('#ftSteps [data-page]').count()>=6;assert pg.locator('#nav').inner_text().replace('\n',' ').find('品質確認')>=0
 assert pg.evaluate('ux52.assess().missing.length>0&&ux52.assess().proof>0');print('PASS five-stage workflow, actual source and evidence metrics')
 pg.locator('#ftSteps [data-page=summary]').click();pg.locator('#review52').wait_for();assert pg.locator('#review52').is_visible();assert pg.locator('#review52 .reviewRow54').count()>1
 # collect actual source candidate from quality screen, no forced navigation
 row=pg.locator('#review52 .reviewRow54').filter(has_text='遷移').first;before=pg.evaluate('ux42.basket().length');row.get_by_role('button',name='かごに追加').click();assert pg.evaluate('ux42.basket().length')==before+1;assert pg.evaluate("page==='summary'")
 with pg.expect_download() as info:pg.get_by_role('button',name='品質確認CSVを出力').click()
 d=info.value;assert d.suggested_filename.endswith('.csv');txt=Path(d.path()).read_text(encoding='utf-8-sig');assert '影響' in txt and '証跡不足' in txt;print('PASS quality -> basket, CSV report contains sources and evidence issues')
 pg.get_by_role('button',name='試験サマリー',exact=True).click();assert not pg.locator('#review52').is_visible();pg.get_by_role('button',name='シナリオの流れ',exact=True).click();assert not pg.locator('#review52').is_visible();pg.locator('#reviewTab52').click();assert pg.locator('#review52').is_visible();print('PASS review / result / flow tabs isolated')
 # Match one actual edge in a fresh scenario, and detect altered definition.
 pg.evaluate('''()=>{let e=model31().edges[0];import31([{id:e.id,type:'edge',defs:[e.def]}],'','確認用',{defer:true});}''');assert pg.evaluate("ux52.assess().defs.find(x=>x.id===model31().edges[0].id).status==='関連済み'")
 pg.evaluate('''()=>{let e=model31().edges[0];let q=D.scenarios.flatMap(s=>flat(s)).find(q=>q.c.source31?.id===e.id);q.c.action+='（変更）'}''');assert pg.evaluate("ux52.assess().defs.find(x=>x.id===model31().edges[0].id).status==='定義差分'");print('PASS source link and changed operation detection')
 pg.evaluate('setPage("design")');pg.locator('.source52').click();pg.locator('#assetChoices311').wait_for();assert not pg.locator('#destination31').is_visible();assert pg.get_by_role('button',name='選択した定義をかごに追加').is_visible();print('PASS unified source picker; no unused destination field')
 pg.evaluate('setPage("run")');pg.locator('.runEdit52 summary').wait_for();assert pg.locator('.runEdit52').count()==1;assert not pg.locator('.runEdit52 button').first.is_visible();pg.locator('.runEdit52 summary').click();assert pg.locator('.runEdit52 button').first.is_visible();print('PASS test list editing folded, independent sidebar retained')
 pg.evaluate('setPage("io")');pg.locator('#deliver52').wait_for();assert pg.locator('#deliver52 [data-act=modernExcel29]').is_visible();pg.locator('#deliver52 [data-act=modernExcel29]').click();pg.locator('#dlg[open]').wait_for();assert 'Excel' in pg.locator('#dlg').inner_text();pg.locator('#dlg').evaluate('e=>e.close()');pg.locator('.utility52>summary').click();assert pg.locator('[data-act=import]').is_visible();assert pg.locator('[data-act=export]').first.is_visible();print('PASS output preview and utility import/backup reachable')
 for w,h in [(1440,900),(1024,768),(1920,1080)]:
  pg.set_viewport_size({'width':w,'height':h});pg.evaluate('setPage("home42")');pg.locator('.home54').wait_for();pg.wait_for_timeout(150);assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth+1');pg.evaluate('ux52.showReview()');pg.locator('#review52').wait_for();pg.wait_for_timeout(150);assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth+1');print('PASS workflow and quality viewport',w,h)
 assert not errs,errs;b.close()
