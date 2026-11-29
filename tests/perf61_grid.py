"""500-row comparison. Pass v0.60 root as argv[1]; no FPS or native performance claims."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from ui_source import load_ui
import shutil,sys,json,statistics
R=Path(__file__).resolve().parents[1]; roots=[Path(sys.argv[1]),R] if len(sys.argv)>1 else [R]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
 for root in roots:
  pg=b.new_page(viewport={'width':1440,'height':900});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.set_content(load_ui(root/'src/TestEvidenceStudio/ui/index.html').replace('<head>','<head><script>const store=new Map();Object.defineProperty(window,"localStorage",{value:{getItem:k=>store.get(k)||null,setItem:(k,v)=>store.set(k,v),removeItem:k=>store.delete(k)}});</script>',1));pg.evaluate((root/'mock/patch/demo_fixture.js').read_text());pg.evaluate('''()=>{let q=ordered()[0],sc=S();let original=q.c;for(let i=ordered(sc).length;i<500;i++){let n=cloneBranch17(original,3,new Map());n.n=++q.g.next;n.name='合成試験 '+n.n;q.g.children.push(n);sc.order.push(n.id)}original.expected[0].result='OK';ensureData();setPage('design')}''');pg.wait_for_timeout(300)
  times=[];counts=[]
  for i in range(3):
   pg.evaluate('window.t61=performance.now();gridDialog28()');pg.wait_for_function('document.querySelectorAll(".gridWrap28 textarea:visible".replace(":visible"," ")).length>0' if root!=R else 'document.querySelector(".fastGrid61 .tabulator-row")!==null');r=pg.evaluate('''async()=>{await new Promise(requestAnimationFrame);return {ms:performance.now()-window.t61,rows:grid28.rows.length,editors:document.querySelectorAll('.gridWrap28 textarea').length}}''');times.append(round(r['ms'],1));counts.append(r['editors']);assert r['rows']==500;pg.locator('#dlg button[data-act=close]').last.click();pg.wait_for_timeout(120)
  print(root.name,'open ms',times,'median',statistics.median(times),'DOM textarea counts',counts,flush=True)
  if root==R:
   pg.evaluate('gridDialog28()');pg.locator('.fastGrid61 .tabulator-row').first.wait_for();assert pg.locator('.fastGrid61 [data-cell28="0,3"]').get_attribute('aria-readonly')=='true';assert pg.evaluate('grid28.rows[0].locked');assert pg.evaluate('document.querySelectorAll(".fastGrid61 textarea").length===0');pg.locator('.fastGrid61 .tabulator-tableholder').evaluate('e=>{e.scrollTop=e.scrollHeight;e.scrollLeft=e.scrollWidth}');pg.wait_for_timeout(150);last=pg.locator('.fastGrid61 [data-cell28="499,3"]');last.wait_for();last.dblclick();pg.locator('.gridEditor65').fill('最終行の編集');pg.locator('.gridEditor65').press('Enter');assert pg.evaluate('grid28.rows[499].name')=='最終行の編集';pg.locator('#gridMode61').click();assert pg.locator('#gridBody28 [data-cell28="499,3"]').input_value()=='最終行の編集';pg.locator('#dlg button[data-act=close]').last.click();assert pg.evaluate('ordered()[499].c.name!=="最終行の編集"');print('PASS 500-row virtual scroll, locked case, edit survives switch and cancel leaves project unchanged',flush=True)
  assert not errs,errs;pg.close()
 b.close()
