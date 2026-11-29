"""Additional CP2 test: all supported kinds, modifier conflict and contextual settings."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from ui_source import load_ui
import shutil
R=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);pg=b.new_page(viewport={'width':1440,'height':900});pg.set_default_timeout(8000);err=[];pg.on('pageerror',lambda e:err.append(str(e)));pg.context.set_offline(True)
 pg.set_content(load_ui(R/'src/TestEvidenceStudio/ui/index.html').replace('<head>','<head><script>const store=new Map();Object.defineProperty(window,"localStorage",{value:{getItem:k=>store.get(k)||null,setItem:(k,v)=>store.set(k,v),removeItem:k=>store.delete(k)}});</script>',1));pg.evaluate((R/'mock/patch/demo_fixture.js').read_text());pg.evaluate('setPage("run");registerShot(null,false);editShot(currentCase().shots[0].n)');pg.wait_for_function("$('editorWait').hidden && !$('editorOverlay').hidden");fr=pg.frame_locator('#engineFrame');en=pg.frames[-1];fr.locator('[data-tool=select]').click()
 # The seed uses the existing document append contract; gestures below use real pointer events.
 en.evaluate('''()=>{let base={color:'#b91c1c',width:3,text:'',layout14:true,n:1};KantanEngine.append27([{...base,id:'r65',kind:'rect',x:65,y:80,w:100,h:65},{...base,id:'n65',kind:'number',x:240,y:200,w:0,h:0},{...base,id:'t65',kind:'text',x:325,y:265,w:0,h:0,tx:320,ty:265,text:'説明文',manual:true},{...base,id:'b65',kind:'boxcall',x:540,y:100,w:100,h:65,tx:530,ty:205,text:'確認',manual:true}])}''')
 def pt(x,y):
  q=en.evaluate('([x,y])=>new DOMPoint(x,y).matrixTransform(document.querySelector("#drawSvg").getScreenCTM()).toJSON()',[x,y]);r=pg.locator('#engineFrame').bounding_box();return r['x']+q['x'],r['y']+q['y']
 def click(x,y):pg.mouse.click(*pt(x,y));pg.wait_for_timeout(160)
 def drag(x,y,u,v):pg.mouse.move(*pt(x,y));pg.mouse.down();pg.mouse.move(*pt(u,v),steps=12);pg.mouse.up();pg.wait_for_timeout(160)
 def data(i):return en.evaluate('id=>JSON.parse(JSON.stringify(E().annotations.find(a=>a.id===id)))',i)
 click(240,200);assert en.evaluate('annId')=='n65';old=data('n65');drag(240,200,268,217);new=data('n65');assert abs(new['x']-old['x']-28)<4 and abs(new['y']-old['y']-17)<4,(old,new);fr.locator('[data-action=undo]').click();assert data('n65')==old
 old=data('t65');call=en.evaluate('callRect(E().annotations.find(a=>a.id==="t65"))');click(call['x']+20,call['y']+12);assert en.evaluate('annId')=='t65';drag(call['x']+20,call['y']+12,call['x']+47,call['y']+29);new=data('t65');assert abs(new['tx']-old['tx']-27)<4 and abs(new['ty']-old['ty']-17)<4,(old,new);fr.locator('[data-action=undo]').click();assert data('t65')==old
 old=data('b65');click(590,130);assert en.evaluate('annId')=='b65';drag(640,165,670,186);new=data('b65');assert new['w']>old['w']+25 and new['h']>old['h']+15 and new['id']==old['id'],new;fr.locator('[data-action=undo]').click();assert data('b65')==old;print('PASS number and text direct move, boxcall resize, undo and unchanged IDs',flush=True)
 click(105,105);assert en.evaluate('annId')=='r65';assert fr.locator('.annotationContext65 #annColor').is_visible();fr.locator('.annotationContext65 #annColor').fill('#216b9a');assert data('r65')['color']=='#216b9a';fr.locator('.annotationContext65 #annWidth').select_option('5');assert data('r65')['width']==5;fr.locator('[data-action=undo]').click();assert data('r65')['width']==3;fr.locator('[data-action=undo]').click();assert data('r65')['color']=='#b91c1c';print('PASS actual contextual color/width, one Undo for each change',flush=True)
 click(105,105);pg.keyboard.down('Shift');click(240,200);pg.keyboard.up('Shift');assert set(en.evaluate('directEditor65.selected'))=={'r65','n65'};saved=en.evaluate('JSON.stringify(E().annotations)');en.evaluate('zoom23={id:E().id,x:150,y:75,w:400,h:250};applyZoom23()');pg.wait_for_timeout(160);x=en.evaluate('zoom23.x');pg.keyboard.down('Shift');drag(400,180,365,180);pg.keyboard.up('Shift');assert en.evaluate('zoom23.x')>x+20;assert saved==en.evaluate('JSON.stringify(E().annotations)');print('PASS Shift click selects while Shift drag pans, no model changes',flush=True)
 pg.locator('#batchDone13').click();pg.wait_for_function("$('editorOverlay').hidden");assert not err,err;print('PASS save and no JS exceptions',flush=True);b.close()
