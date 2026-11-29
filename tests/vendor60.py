# v0.71: 「機能・データを探す」は新しいコマンドパレット（#cmdkInput71）で開く
from pathlib import Path
from playwright.sync_api import sync_playwright
from ui_source import load_ui
import shutil,json
R=Path(__file__).resolve().parents[1]; out=R/'tests/ui60';out.mkdir(exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);pg=b.new_page(viewport={'width':1440,'height':900});err=[];external=[];pg.on('pageerror',lambda e:err.append(str(e)));pg.on('request',lambda r:external.append(r.url) if r.url.startswith(('http://','https://')) else None);pg.context.set_offline(True);pg.set_default_timeout(7000);pg.set_content(load_ui(R/'src/TestEvidenceStudio/ui/index.html').replace('<head>','<head><script>const mem60=new Map();Object.defineProperty(window,"localStorage",{value:{getItem:k=>mem60.get(k)||null,setItem:(k,v)=>mem60.set(k,v),removeItem:k=>mem60.delete(k)}});</script>',1));pg.evaluate((R/'mock/patch/demo_fixture.js').read_text());pg.wait_for_timeout(200)
 assert pg.evaluate('typeof anime.animate==="function"&&typeof Sortable.create==="function"&&typeof FloatingUIDOM.computePosition==="function"&&typeof Fuse==="function"&&typeof driver.js.driver==="function"&&Object.keys(lucide60).length>=30');assert pg.evaluate('I("home").includes(lucide60.home)');print('PASS local vendor APIs, Lucide actual geometry',flush=True)
 pg.evaluate('motion58.set("rich");motion58.pulse(document.querySelector("#workspaceName54"))');assert pg.evaluate('vendor60.stats.anime')>0;pg.evaluate('motion58.set("off")');assert pg.evaluate('motion58.activeCount')==0;assert pg.evaluate('document.querySelector("#workspaceName54").style.opacity')=='';pg.evaluate('motion58.set("rich")');print('PASS Anime actual invocation and cancellation',flush=True)
 pg.locator('#paletteButton41').click();pg.locator('#cmdkInput71').fill('Excle');pg.wait_for_timeout(100);print('fuzzy results:',pg.locator('#cmdkList71').inner_text(),flush=True);assert 'Excel出力' in pg.locator('#cmdkList71').inner_text();pg.keyboard.press('Escape');pg.locator('#cmdkBackdrop71').wait_for(state='hidden');print('PASS Fuse typo search on real command palette',flush=True)
 pg.locator('.globalMenu45 summary').click();pg.locator('#guideButton41').click();pg.get_by_role('button',name='画面を見ながら操作ガイド').click();pg.locator('.driver-popover').wait_for();assert pg.evaluate('vendor60.stats.driver')==1;pg.screenshot(path=str(out/'guide.png'));pg.locator('.driver-popover-next-btn').click();pg.locator('.driver-popover-close-btn').click();pg.locator('.driver-popover').wait_for(state='detached');print('PASS Driver guide start, advance and close',flush=True)
 pg.evaluate('setPage("design")')
 rows=pg.locator('.designRow54');rows.first.wait_for()
 before=pg.evaluate('ordered().map(q=>q.c.id)')
 grip=rows.first.locator('.dragHandle54').bounding_box();target=rows.nth(2).bounding_box()
 x=grip['x']+grip['width']/2;y=grip['y']+grip['height']/2
 pg.mouse.move(x,y);pg.mouse.down()
 pg.mouse.move(x+10,y+12,steps=5)
 pg.mouse.move(x,target['y']+target['height']*.8,steps=20)
 pg.mouse.up();pg.wait_for_timeout(250)
 after=pg.evaluate('ordered().map(q=>q.c.id)')
 assert after[2]==before[0] and pg.evaluate('vendor60.stats.sortable')==1
 assert sorted(before)==sorted(after)
 print('PASS Sortable real drag persists exact IDs',flush=True)
 pg.evaluate('setPage("assets");assetMenu31("edges")');pg.locator('.grouped40[data-layout40=ready]').wait_for(timeout=20000);pg.locator('[data-zoom32=fit]').click();pg.locator('[data-diagram-node31]').first.click(button='right');pg.locator('.context51[data-floating60="1"]').wait_for();assert pg.evaluate('vendor60.stats.floating')>0;assert pg.locator('.context51').evaluate('e=>{let r=e.getBoundingClientRect();return r.left>=0&&r.top>=0&&r.right<=innerWidth+1&&r.bottom<=innerHeight+1}');pg.screenshot(path=str(out/'context.png'));pg.keyboard.press('Escape');print('PASS Floating UI menu position, real menu',flush=True)
 pg.evaluate('document.querySelector(".diagram31")._applyZoom50(2)');pg.locator('#mini43 summary').click();pg.wait_for_timeout(300);a=pg.evaluate('ux43.miniMetrics60()');pg.evaluate('''async()=>{let sc=document.querySelector('.diagram31');for(let i=0;i<12;i++){sc.scrollLeft=100+i*15;await new Promise(requestAnimationFrame)}}''');pg.wait_for_timeout(200);z=pg.evaluate('ux43.miniMetrics60()');assert z['frames']>a['frames'] and z['rebuilds']==a['rebuilds'],(a,z);print('PASS minimap cache avoids rebuild on scroll',a,z,flush=True)
 assert not err,err;assert not external,external;print('PASS browser offline and no external requests',flush=True);b.close()
