"""Final browser audit: same sample, light/dark, three viewport sizes, NG/hold and demo project switching."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from ui_source import load_ui
import shutil,json
R=Path(__file__).resolve().parents[1];out=R/'tests/checkpoint65cp6';out.mkdir(exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);pg=b.new_page(viewport={'width':1440,'height':900});pg.set_default_timeout(8000);errors=[];requests=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.on('request',lambda r:requests.append(r.url) if r.url.startswith(('http://','https://')) else None);pg.context.set_offline(True)
 pg.set_content(load_ui(R/'src/TestEvidenceStudio/ui/index.html').replace('<head>','<head><script>const mem65cp6=new Map();Object.defineProperty(window,"localStorage",{value:{getItem:k=>mem65cp6.get(k)||null,setItem:(k,v)=>mem65cp6.set(k,v),removeItem:k=>mem65cp6.delete(k)}});</script>',1));pg.evaluate((R/'mock/patch/demo_fixture.js').read_text());pg.evaluate('motion58.set("off")');records=[]
 for w,h in [(1024,768),(1440,900),(1920,1080)]:
  pg.set_viewport_size({'width':w,'height':h})
  for name,script in [('home','setPage("home42")'),('definition','setPage("assets");assetMenu31("nodes")'),('graph','setPage("assets");assetMenu31("edges")'),('flow','setPage("assets");assetMenu31("flows");let f=$("flowPick31");f.value=model31().flows[0].id;f.dispatchEvent(new Event("change"))'),('design','setPage("design")'),('run','setPage("run")'),('quality','setPage("summary")'),('output','setPage("io")')]:
   pg.evaluate('()=>{'+script+'}');
   if name=='graph':
    pg.locator('.grouped40[data-layout40=ready]').wait_for(timeout=20000);pg.locator('button[data-mode53=test]').click();pg.locator('[data-zoom32=fit]').click()
   pg.wait_for_timeout(120);m=pg.evaluate('''()=>({width:document.documentElement.scrollWidth,viewport:innerWidth,buttons:[...document.querySelectorAll('button,summary')].filter(e=>e.getClientRects().length).length})''');records.append(dict(name=name,w=w,h=h,**m));pg.screenshot(path=str(out/f'{name}_{w}.png'))
  print('PASS eight main screens rendered',w,h,flush=True)
 # Extra dark samples. Not a full WCAG audit.
 pg.evaluate('()=>{let f=new FormData();f.set("theme62","dark");f.set("accent62","blue");appearance60.saveForm(f)}');pg.set_viewport_size({'width':1024,'height':768})
 for name,script in [('dark_graph','setPage("assets");assetMenu31("edges")'),('dark_run','setPage("run")'),('dark_design','setPage("design")')]:
  pg.evaluate('()=>{'+script+'}');pg.wait_for_timeout(180);pg.screenshot(path=str(out/f'{name}.png'))
 pg.evaluate('()=>{let f=new FormData();f.set("theme62","light");appearance60.saveForm(f)}');pg.set_viewport_size({'width':1440,'height':900});pg.evaluate('setPage("run");currentCase().focus=0;render();registerShot(null,false)');
 for result in ['NG','保留']:
  pg.evaluate('currentCase().focus=0;render()');pg.locator(f'[data-act=judge26][data-result="{result}"]').click();pg.locator('#dialogform [name=reason]').fill('CP6確認理由 '+result);pg.locator('#dialogform [name=actual]').fill('確認した実績');pg.locator('#dialogform button[type=submit]').click();assert pg.evaluate('currentCase().expected[0].result')==result;assert pg.evaluate('currentCase().expected[0].reason25.reason')=='CP6確認理由 '+result;assert pg.evaluate('currentCase().expected[0].links.length')>=1;print('PASS judgement + reason + evidence association',result,flush=True)
 pg.evaluate('setPage("home42");window.original65=clone(D);window.prompt=()=>"CP6独立プロジェクト";ux42.projectCommand?ux42.projectCommand("projectNew"):null')
 # Call actual home actions, using prompt response only (no file host available).
 if pg.evaluate('D.project42.name')!='CP6独立プロジェクト':
  pg.get_by_role('button',name='新規',exact=True).first.click()
 assert pg.evaluate('D.project42.name')=='CP6独立プロジェクト';assert pg.evaluate('D.basket42.length===0&&model31().nodes.length===0');pg.evaluate('window.prompt=()=>"1"');pg.locator('.project52 summary').click();pg.get_by_role('button',name='開く',exact=True).first.click();assert pg.evaluate('D.project42.name===original65.project42.name&&model31().nodes.length===original65.assets31.nodes.length');assert pg.evaluate('D.scenarios.some(s=>flat(s).some(q=>q.c.expected.some(e=>e.result==="保留"&&e.reason25?.reason==="CP6確認理由 保留")))');print('PASS browser demo new/open isolation, restored hold reason',flush=True)
 (out/'audit.json').write_text(json.dumps(records,ensure_ascii=False,indent=2));assert not errors,errors;assert not requests,requests;print('PASS offline; JS errors 0; requests 0; outer overflow',[(r['name'],r['w'],r['width']) for r in records if r['width']>r['viewport']+2],flush=True);b.close()
