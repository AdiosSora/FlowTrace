"""Identical sample and viewports for baseline and checkpoint."""
import sys,json,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
from ui_source import load_ui
R=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]; out=Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);pg=b.new_page(viewport={'width':1440,'height':900});errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.set_content(load_ui(R/'src/TestEvidenceStudio/ui/index.html').replace('<head>','<head><script>const mem65=new Map();Object.defineProperty(window,"localStorage",{value:{getItem:k=>mem65.get(k)||null,setItem:(k,v)=>mem65.set(k,v),removeItem:k=>mem65.delete(k)}});</script>',1));pg.evaluate((R/'mock/patch/demo_fixture.js').read_text());pg.evaluate("setPage('assets');assetMenu31('edges')");pg.wait_for_selector('.grouped40[data-layout40=ready]',timeout=20000);pg.locator('[data-mode53=test]').click();pg.wait_for_timeout(200)
 data=[]
 for w,h in [(1024,768),(1440,900),(1920,1080)]:
  pg.set_viewport_size({'width':w,'height':h});pg.wait_for_timeout(200);pg.locator('[data-zoom32=fit]').click();pg.wait_for_timeout(200)
  vals=pg.evaluate('''()=>{let d=document.querySelector('.diagram31'),t=document.querySelector('.floatingTools54'),r=document.querySelector('#routeTools42'),rect=e=>{let b=e.getBoundingClientRect();return {w:Math.round(b.width),h:Math.round(b.height),x:Math.round(b.x),y:Math.round(b.y)}};return {canvas:rect(d),toolbar:rect(t),route:rect(r),nested:t.contains(r),safe:d.style.getPropertyValue('--safe57'),overflow:document.documentElement.scrollWidth>innerWidth+2}}''');vals.update(width=w,height=h);data.append(vals);pg.screenshot(path=str(out/f'graph_{w}.png'));print(json.dumps(vals),flush=True)
 assert not errors,errors;(out/'measure.json').write_text(json.dumps(data,indent=2));b.close()
