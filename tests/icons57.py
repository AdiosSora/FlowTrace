from pathlib import Path
from playwright.sync_api import sync_playwright
from ui_source import load_ui
import shutil
R=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);pg=b.new_page(viewport={'width':1440,'height':900});errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.set_content(load_ui(R/'src/TestEvidenceStudio/ui/index.html').replace('<head>','<head><script>const mem=new Map();Object.defineProperty(window,"localStorage",{value:{getItem:k=>mem.get(k)||null,setItem:(k,v)=>mem.set(k,v),removeItem:k=>mem.delete(k)}});</script>',1));pg.evaluate((R/'mock/patch/demo_fixture.js').read_text());pg.evaluate("D.assets31.edges.push({...clone(D.assets31.edges.find(e=>e.id==='edge3')),id:'parallel57',type:'画面遷移'});")
 missing=[];count=0
 def audit(name,ctx=pg):
  global count
  pg.wait_for_timeout(120);rows=ctx.locator('button,summary').evaluate_all('els=>els.filter(e=>e.getClientRects().length).map(e=>({text:e.textContent.trim().slice(0,90),aria:e.getAttribute("aria-label"),icon:!!e.querySelector("svg"),cls:e.className,id:e.id,act:e.dataset.act}))');bad=[r for r in rows if not r['icon']];count+=len(rows);missing.extend((name,r) for r in bad);print(name,len(rows),'no SVG',bad,flush=True)
 for page in ['home42','design','run','summary','io','other']:
  pg.evaluate(f'setPage("{page}")');audit(page)
 for tab in ['nodes','edges','flows','changes','db49','exchange']:
  pg.evaluate(f'setPage("assets");assetMenu31("{tab}")');pg.wait_for_timeout(250);audit(tab)
 pg.evaluate('setPage("assets");assetMenu31("edges")');pg.wait_for_selector('.grouped40[data-layout40=ready]',timeout=20000);t=pg.locator('.floatingTools54');t.locator('[data-mode53=test]').click();t.locator('[data-zoom32=fit]').click();pg.locator('[data-diagram-node31=m2]').click();pg.locator('[data-diagram-node31=m1]').click();pg.locator('[data-diagram-node31=m5]').click();audit('branch');pg.locator('#branchBasket56').click();pg.locator('#basketButton42').click();audit('basket');pg.keyboard.press('Escape');
 pg.evaluate('setPage("assets");assetMenu31("db49")');pg.locator('#dbEr49 input[type=file]').set_input_files(str(R/'samples/sample.a5er'));pg.locator('.erCanvas49 [data-er49]').first.wait_for();audit('ER imported')
 pg.evaluate('setPage("run");registerShot(null,false);editShot(currentCase().shots[0].n)');pg.wait_for_function("$('editorWait').hidden && !$('editorOverlay').hidden");audit('editor',pg.frame_locator('#engineFrame'));print('TOTAL',count,'MISSING',len(missing),'ERRORS',errors);assert not missing,missing;assert not errors,errors;b.close()
