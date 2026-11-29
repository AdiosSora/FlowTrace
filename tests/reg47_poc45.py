from pathlib import Path
from playwright.sync_api import sync_playwright
from ui_source import load_ui
import shutil
R=Path(__file__).resolve().parents[1]; (R/'tests/ui47').mkdir(exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);pg=b.new_page(viewport={'width':1440,'height':900});pg.set_default_timeout(6000);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 pg.set_content(load_ui(R/'src/TestEvidenceStudio/ui/index.html').replace('<head>','<head><script>const mem45=new Map();Object.defineProperty(window,"localStorage",{value:{getItem:k=>mem45.get(k)||null,setItem:(k,v)=>mem45.set(k,v)}});</script>',1));pg.evaluate('''()=>{D=blankProject();sid=D.scenarios[0].id;ensureData();D.dismiss25=true;let nodes=['a','b','c','d'].map(id=>({id,target:'画面'+id,feature:'表示',group:'観察',type:'画面'}));let edges=[['a','b'],['b','c'],['c','d'],['a','b']].map(([from,to],i)=>({id:'e'+i,from,to,type:i===3?'業務引継ぎ':'画面遷移',def:transitionDef31(nodes.find(n=>n.id===from),'担当','検証','操作'+i,'期待結果'+i,'image')}));D.assets31={version:1,nodes,edges,flows:[],changes:[]};setPage('assets');assetMenu31('edges')}''');pg.wait_for_selector('.grouped40[data-layout40=ready]',timeout=20000)
 assert pg.locator('.diagram31').bounding_box()['y']<pg.locator('.diagramTools32').bounding_box()['y'];assert pg.locator('#mini43').bounding_box()['y']<pg.locator('.diagramTools32').bounding_box()['y'];assert not pg.locator('#mini43 canvas').is_visible();print('PASS bottom toolbar and independent collapsed minimap')
 result=pg.evaluate('''()=>{let p=[...document.querySelectorAll('[data-diagram-edge31=e0] path[stroke=transparent],[data-diagram-edge31=e3] path[stroke=transparent]')];return p.map(x=>x.getAttribute('d'))}''');assert len(result)==2 and result[0]!=result[1],result;print('PASS parallel edge paths distinct',result)
 pg.locator('[data-zoom32=fit]').click();pg.locator('[data-mode53=test]').click();pg.get_by_label('経路選択モード').select_option('trace');pg.locator('[data-diagram-node31=a]').click();pg.locator('[data-diagram-node31=b]').click();assert pg.locator('#routeChoices42 button').count()>=2 or pg.evaluate('ux42.getRoute().length')==1
 if pg.locator('#routeChoices42 .branchCard56').count():
  pg.locator('#routeChoices42 .branchCard56').filter(has_text='操作0').click();pg.locator('#branchConfirm56').click()
 assert pg.evaluate('ux42.getRoute().length')==1;pg.locator('#routeTools42 button').filter(has_text='解除').click();
 # fast mouse drag from title of B to title of C, where the registered link is unambiguous
 def titlepos(id):
  a=pg.locator(f'[data-diagram-node31={id}]').locator('xpath=..').locator(':scope > text').nth(2).bounding_box();return a['x']+a['width']/2,a['y']+a['height']/2
 x,y=titlepos('b');X,Y=titlepos('c');pg.mouse.move(x,y);pg.mouse.down();pg.mouse.move(X,Y,steps=2);pg.mouse.up();assert pg.evaluate('ux42.getRoute().join(",")')=='e1',pg.evaluate('ux42.getRoute()');pg.locator('#routeAdd42').click();assert pg.evaluate('D.basket42[0].refs.join(",")')=='e1';pg.screenshot(path=str(R/'tests/ui47/trace45.png'));print('PASS actual fast drag title to title, correct registered transition, basket')
 assert not errors,errors;b.close()
