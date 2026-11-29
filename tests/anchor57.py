from pathlib import Path
from playwright.sync_api import sync_playwright
from ui_source import load_ui
import shutil, math
R=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);pg=b.new_page(viewport={'width':1440,'height':900});pg.set_default_timeout(8000)
 pg.set_content(load_ui(R/'src/TestEvidenceStudio/ui/index.html').replace('<head>','<head><script>const mem57=new Map();Object.defineProperty(window,"localStorage",{value:{getItem:k=>mem57.get(k)||null,setItem:(k,v)=>mem57.set(k,v),removeItem:k=>mem57.delete(k)}});</script>',1));pg.evaluate((R/'mock/patch/demo_fixture.js').read_text())
 def go(tab):pg.evaluate(f"setPage('assets');assetMenu31('{tab}')");pg.wait_for_timeout(300)
 def check(d,s,name):
  # create room for scroll offsets by zooming in, then choose an interior point
  box=d.bounding_box();x=box['x']+box['width']*.40;y=box['y']+box['height']*.22;pg.mouse.move(x,y)
  for _ in range(3):pg.mouse.wheel(0,-160);pg.wait_for_timeout(120)
  d.evaluate('e=>{e.scrollLeft=(e.scrollWidth-e.clientWidth)*.35;e.scrollTop=(e.scrollHeight-e.clientHeight)*.35}')
  for delta in [-60,60]:
   print('before',name,d.evaluate('e=>[e.scrollLeft,e.scrollTop,e.scrollWidth,e.scrollHeight,e.clientWidth,e.clientHeight]'),s.bounding_box(),flush=True);r=s.bounding_box();u=(x-r['x'])/r['width'];v=(y-r['y'])/r['height'];pg.mouse.wheel(0,delta);pg.wait_for_timeout(150);a=s.bounding_box();dx=a['x']+u*a['width']-x;dy=a['y']+v*a['height']-y;print(name,delta,'anchor error',round(dx,2),round(dy,2),flush=True);assert max(abs(dx),abs(dy))<=3,(name,dx,dy);print('after',d.evaluate('e=>[e.scrollLeft,e.scrollTop,e.scrollWidth,e.scrollHeight,e.clientWidth,e.clientHeight]'),a,flush=True)
 go('edges');pg.wait_for_selector('.grouped40[data-layout40=ready]',timeout=20000);d=pg.locator('.diagram31');check(d,d.locator('svg').first,'graph')
 # v0.63: business flow deliberately scrolls, not zooms. Covered by poc57.py.
 go('db49');pg.locator('#dbEr49 input[type=file]').set_input_files(str(R/'samples/sample.a5er'));pg.locator('.erCanvas49 [data-er49]').first.wait_for();pg.wait_for_timeout(200);d=pg.locator('.erCanvas49');check(d,d.locator('svg'),'ER')
 pg.evaluate('setPage("run");registerShot(null,false);editShot(currentCase().shots[0].n)');pg.wait_for_function("$('editorWait').hidden && !$('editorOverlay').hidden");fr=pg.frame_locator('#engineFrame');s=fr.locator('#drawSvg');s.wait_for();r=s.bounding_box();x=r['x']+r['width']*.42;y=r['y']+r['height']*.40;pg.mouse.move(x,y);pg.mouse.wheel(0,-120);pg.wait_for_timeout(150)
 # compute world point in SVG local viewBox using viewport coordinates relative to frame
 iframe=pg.locator('#engineFrame').bounding_box();point={'x':x-iframe['x'],'y':y-iframe['y']};
 for delta in [-120,120]:
  v=s.evaluate('(e,p)=>new DOMPoint(p.x,p.y).matrixTransform(e.getScreenCTM().inverse()).toJSON()',point);pg.mouse.wheel(0,delta);pg.wait_for_timeout(150);a=s.evaluate('(e,p)=>new DOMPoint(p.x,p.y).matrixTransform(e.getScreenCTM()).toJSON()',v);dx=a['x']-point['x'];dy=a['y']-point['y'];print('image',delta,'anchor error',round(dx,2),round(dy,2),flush=True);assert max(abs(dx),abs(dy))<=3
 b.close()
