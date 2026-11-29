# v0.74: 左ナビは作業工程の表示（#ftSteps）に置き換えたため、画面の切り替えは工程のボタンで行う
from pathlib import Path
from playwright.sync_api import sync_playwright
from ui_source import load_ui
import shutil
R=Path(__file__).resolve().parents[1];out=R/'tests/ui66';out.mkdir(exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);pg=b.new_page(viewport={'width':1440,'height':900});pg.set_default_timeout(7000);errors=[];req=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.on('request',lambda r:req.append(r.url) if r.url.startswith(('http://','https://')) else None);pg.context.set_offline(True)
 pg.set_content(load_ui(R/'src/TestEvidenceStudio/ui/index.html').replace('<head>','<head><script>const mem66=new Map();Object.defineProperty(window,"localStorage",{value:{getItem:k=>mem66.get(k)||null,setItem:(k,v)=>mem66.set(k,v),removeItem:k=>mem66.delete(k)}});</script>',1));pg.evaluate((R/'mock/patch/demo_fixture.js').read_text());pg.evaluate('motion58.set("off")')
 for w,h in [(1024,768),(1440,900),(1920,1080)]:
  pg.set_viewport_size({'width':w,'height':h});pg.evaluate('setPage("home42")');pg.wait_for_timeout(150)
  for _ in range(2):
   assert pg.locator('#settings:visible').count()==1;assert pg.locator('#workspaceNav54 [data-page=other]').count()==0;assert pg.locator('#prefs43').count()==0
   pg.locator('#settings').click();pg.locator('#prefs43').wait_for();assert pg.evaluate('page')=='other';assert pg.locator('#settings').get_attribute('aria-current')=='page';assert not pg.locator('#scenario').is_visible();assert not pg.locator('.globalMenu45 #prefs43').count();assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
   pg.locator('#prefs43').click();pg.locator('[name=theme62]').wait_for();pg.locator('[name=motion58]').select_option('off');pg.locator('#dialogform button[type=submit]').click();assert pg.evaluate('motion58.level')=='off';pg.locator('#ftSteps [data-page=home42]').click();pg.wait_for_timeout(100)
  print('PASS single settings route with both nav states',w,h,flush=True)
 pg.set_viewport_size({'width':1440,'height':900});pg.evaluate('setPage("home42")');pg.wait_for_timeout(150);pg.screenshot(path=str(out/'home.png'));pg.locator('#settings').click();pg.locator('#prefs43').wait_for();pg.screenshot(path=str(out/'settings.png'));pg.locator('#prefs43').click();pg.locator('[name=theme62]').select_option('dark');pg.locator('#dialogform button[type=submit]').click();assert pg.locator('html').get_attribute('data-theme62')=='dark';pg.screenshot(path=str(out/'settings_dark.png'));pg.locator('#prefs43').click();pg.locator('[name=theme62]').select_option('light');pg.locator('#dialogform button[type=submit]').click()
 pg.locator('.globalMenu45 summary').click();assert pg.locator('#guideButton41').is_visible() and pg.locator('#noticeButton41').is_visible();pg.screenshot(path=str(out/'help.png'));pg.locator('.globalMenu45 summary').click()
 pg.evaluate('()=>{setPage("assets");assetMenu31("flows");let f=$("flowPick31");f.value=model31().flows[0].id;f.dispatchEvent(new Event("change"))}');pg.locator('.flowCardMenu65').first.wait_for();orig=pg.evaluate('JSON.stringify(D.assets31)');n=pg.locator('.laneStep31').count();assert n>0
 for mode in ['lanes','list']:
  pg.locator(f'button[data-flow55={mode}]').click();pg.wait_for_timeout(150);assert pg.locator('.flowCardMenu65 summary:visible').count()==n;assert all(t.strip()=='編集・試験追加' for t in pg.locator('.flowCardMenu65 summary').all_text_contents());assert pg.locator('[data-act=flowEdit33]:visible').count()==0
  first=pg.locator('.flowCardMenu65').first;first.locator('summary').click();first.locator('.menuBody44[data-floating62="1"]').wait_for();assert first.get_by_role('button',name='操作を編集',exact=True).is_visible();assert first.get_by_role('button',name='試験に追加',exact=True).is_visible();pg.screenshot(path=str(out/f'flow_{mode}.png'));first.locator('summary').click();assert pg.evaluate('JSON.stringify(D.assets31)')==orig
 pg.evaluate('()=>{let f=$("flowPick31");f.value="";f.dispatchEvent(new Event("change"))}');pg.locator('.flowOpen66').first.wait_for();assert pg.locator('.flowCardMenu65').count()==0;assert pg.locator('.flowOpen66').count()==pg.evaluate('ordered().length');target=pg.locator('.flowOpen66').first.get_attribute('data-id');pg.screenshot(path=str(out/'flow_scenario.png'));pg.locator('.flowOpen66').first.click();pg.wait_for_function('page==="run"||page==="design"');assert pg.evaluate('selection')==target;assert pg.evaluate('JSON.stringify(D.assets31)')==orig
 print('PASS flow labels, direct test navigation, unchanged source assets',flush=True);assert not errors,errors;assert not req,req;print('PASS offline; JS errors 0; requests 0',flush=True);b.close()
