"""Compare CP1 and CP2 using the identical sample and one red frame, no benchmark claims."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from ui_source import load_ui
import shutil,sys,json
R=Path(__file__).resolve().parents[1]; before=Path(sys.argv[1]); out=R/'tests/checkpoint65cp2';out.mkdir(exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);results={}
 for name,root in [('CP1',before),('CP2',R)]:
  pg=b.new_page(viewport={'width':1440,'height':900});pg.set_default_timeout(8000);pg.context.set_offline(True);pg.set_content(load_ui(root/'src/TestEvidenceStudio/ui/index.html').replace('<head>','<head><script>const store=new Map();Object.defineProperty(window,"localStorage",{value:{getItem:k=>store.get(k)||null,setItem:(k,v)=>store.set(k,v),removeItem:k=>store.delete(k)}});</script>',1));pg.evaluate((root/'mock/patch/demo_fixture.js').read_text());pg.evaluate('setPage("run");registerShot(null,false);registerShot(null,false);editShot(currentCase().shots[0].n)');pg.wait_for_function("$('editorWait').hidden && !$('editorOverlay').hidden");fr=pg.frame_locator('#engineFrame');en=pg.frames[-1];fr.locator('[data-tool=rect]').click()
  def point(x,y):
   p=en.evaluate('([x,y])=>new DOMPoint(x,y).matrixTransform(document.querySelector("#drawSvg").getScreenCTM()).toJSON()',[x,y]);r=pg.locator('#engineFrame').bounding_box();return (p['x']+r['x'],p['y']+r['y'])
  pg.mouse.move(*point(175,125));pg.mouse.down();pg.mouse.move(*point(410,225),steps=10);pg.mouse.up();pg.wait_for_timeout(200);fr.locator('[data-tool=select]').click();pg.wait_for_timeout(150)
  a=en.evaluate('E().annotations.at(-1)');pg.mouse.click(*point(a['x']+a['w']/2,a['y']+a['h']/2)) if name=='CP2' else None;pg.wait_for_timeout(150)
  stats=en.evaluate('''()=>{let t=document.querySelector('.editor>.tools'),s=document.querySelector('.stage'),im=document.querySelector('#drawSvg'),r=t.getBoundingClientRect();return {toolbarButtons:[...t.querySelectorAll('button')].filter(x=>x.getClientRects().length).length,toolbarHeight:r.height,toolbarWidth:r.width,stageWidth:s.clientWidth,stageHeight:s.clientHeight,imageWidth:im.getBoundingClientRect().width,imageHeight:im.getBoundingClientRect().height,propsOpen:document.querySelector('.editor').dataset.props55,legacyResize:!!document.querySelector('#resizeKonva61'),legacyMulti:!!document.querySelector('#multiKonva62')}}''')
  if name=='CP1':fr.locator('#resizeKonva61').click();fr.locator('#konvaTransform61 canvas').first.wait_for()
  else:fr.locator('#directKonva65 canvas').first.wait_for()
  pg.wait_for_timeout(180);pg.screenshot(path=str(out/(name+'.png')));results[name]=stats;pg.close();print(name,stats,flush=True)
 (out/'measurements.json').write_text(json.dumps(results,ensure_ascii=False,indent=2));b.close()
