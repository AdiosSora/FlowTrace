from pathlib import Path
import sys,json,shutil
from playwright.sync_api import sync_playwright
from ui_source import load_ui
R=Path(__file__).resolve().parents[1];out=R/'tests/checkpoint65cp4';out.mkdir(exist_ok=True)
root=Path(sys.argv[1]) if len(sys.argv)>1 else R;tag=sys.argv[2] if len(sys.argv)>2 else 'after'
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);pg=b.new_page();pg.set_content(load_ui(root/'src/TestEvidenceStudio/ui/index.html').replace('<head>','<head><script>const mem=new Map();Object.defineProperty(window,"localStorage",{value:{getItem:k=>mem.get(k)||null,setItem:(k,v)=>mem.set(k,v),removeItem:k=>mem.delete(k)}});</script>',1));pg.evaluate((root/'mock/patch/demo_fixture.js').read_text());results=[]
 for w,h in [(1024,768),(1440,900),(1920,1080)]:
  pg.set_viewport_size({'width':w,'height':h});pg.evaluate('(()=>{setPage("assets");assetMenu31("flows");let p=$("flowPick31");p.value=model31().flows[0].id;p.dispatchEvent(new Event("change"))})()');pg.wait_for_timeout(450)
  if tag=='after':pg.locator('#flowDensity65').select_option('compact');pg.wait_for_timeout(150)
  m=pg.evaluate('''()=>{let l=document.querySelector('.laneScroll31'),cards=[...l.querySelectorAll('.laneStep31')],r=l.getBoundingClientRect();return {cards:cards.length,firstHeight:cards[0].getBoundingClientRect().height,visibleCards:cards.filter(c=>{let a=c.getBoundingClientRect();return a.top>=r.top&&a.bottom<=r.bottom&&a.left>=r.left&&a.right<=r.right}).length,cardButtons:cards.flatMap(c=>[...c.querySelectorAll('button,summary')]).filter(b=>b.getClientRects().length).length,contentHeight:l.scrollHeight,viewportHeight:l.clientHeight}}''');pg.screenshot(path=str(out/f'{tag}_flow_{w}.png'));pg.evaluate('setPage("run")');pg.wait_for_timeout(350);r=pg.evaluate('''()=>{let s=document.querySelector('.executionFlow54'),e=s.querySelector('.evidenceHead291'),j=s.querySelector('.judge291');return {visibleButtons:[...s.querySelectorAll('button')].filter(b=>b.getClientRects().length).length,evidenceToJudge:Math.round(j.getBoundingClientRect().top-e.getBoundingClientRect().top),actionRows:[...s.querySelectorAll('.actions291')].filter(b=>b.getClientRects().length).length}}''');pg.screenshot(path=str(out/f'{tag}_run_{w}.png'));results.append({'width':w,'height':h,'flow':m,'run':r})
 print(json.dumps(results,ensure_ascii=False));(out/f'{tag}.json').write_text(json.dumps(results,ensure_ascii=False,indent=2));b.close()
