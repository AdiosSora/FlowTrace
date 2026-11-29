from pathlib import Path
from playwright.sync_api import sync_playwright
from ui_source import load_ui
import shutil,sys,json
R=Path(__file__).resolve().parents[1];out=R/'tests/checkpoint65cp3';out.mkdir(exist_ok=True)
roots=[('CP2',Path(sys.argv[1])),('CP3',R)]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);results={}
 for name,root in roots:
  pg=b.new_page(viewport={'width':1440,'height':900});pg.set_default_timeout(8000);pg.set_content(load_ui(root/'src/TestEvidenceStudio/ui/index.html').replace('<head>','<head><script>const m65=new Map();Object.defineProperty(window,"localStorage",{value:{getItem:k=>m65.get(k)||null,setItem:(k,v)=>m65.set(k,v),removeItem:k=>m65.delete(k)}});</script>',1));pg.evaluate((root/'mock/patch/demo_fixture.js').read_text());pg.evaluate('setPage("design");gridDialog28()');
  if name=='CP2':pg.locator('#gridMode61').click()
  pg.locator('.fastGrid61 .tabulator-row').first.wait_for();pg.wait_for_timeout(450);pg.screenshot(path=str(out/f'{name}.png'));results[name]=pg.evaluate('''()=>{let w=document.querySelector('.gridWrap28'),b=w.parentElement,rect=w.getBoundingClientRect();return {rows:grid28.rows.length,textarea:w.querySelectorAll('textarea').length,visibleControls:[...b.querySelectorAll('button')].filter(e=>e.getClientRects().length&&!w.contains(e)).length,aboveGrid:Math.round(rect.top-b.getBoundingClientRect().top),gridHeight:Math.round(rect.height),gridWidth:Math.round(rect.width)}}''');print(name,results[name],flush=True);pg.close()
 b.close();(out/'measurements.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
