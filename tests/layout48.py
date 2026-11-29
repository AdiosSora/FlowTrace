from pathlib import Path
from playwright.sync_api import sync_playwright
import shutil
from ui_source import load_ui, review_mock73
# v0.75: 試験実施は run73 の画面、Ctrl+F は新しいコマンドパレット（#cmdkInput71）。体験版は今の src から作る
R=Path(__file__).resolve().parents[1];out=R/'tests/ui48';out.mkdir(exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);pg=b.new_page(viewport={'width':1024,'height':768});pg.set_default_timeout(5000);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));policy={'accept':False};pg.on('dialog',lambda d:d.accept() if policy['accept'] else d.dismiss());pg.set_content(review_mock73());f=pg.frame_locator('#app');f.locator('.home54').wait_for();fr=pg.frames[1]
 for w,h in [(1024,768),(1280,720),(1440,900),(1920,1080)]:
  pg.set_viewport_size({'width':w,'height':h});fr.evaluate("setPage('run')");pg.wait_for_timeout(250)
  v=fr.evaluate("(()=>{let d=document.querySelector('.run73 .r73-work'),s=document.querySelector('.run73 .r73-list'),l=document.querySelector('#r73rows'),h=document.querySelector('.r73-head');return {width:innerWidth,body:document.documentElement.scrollWidth,main:d.clientHeight,mainWidth:d.clientWidth,side:s.clientHeight,list:l.clientHeight,head:h.offsetHeight,mainY:d.getBoundingClientRect().top,sideY:s.getBoundingClientRect().top}})()")
  assert v['body']<=v['width']+2 and v['main']>120 and v['mainWidth']>400 and v['list']>50 and v['head']<150,v
  print('PASS execution layout',w,h,v,flush=True)
  if w==1024:pg.screenshot(path=str(out/'run1024.png'))
 fr.evaluate("setPage('assets');assetMenu31('flows');editFlow312('flow40')");f.locator('#assetForm312 input[name=name]').fill('変更未保存');assert fr.evaluate('assetDirty312');pg.keyboard.press('Alt+ArrowLeft');pg.wait_for_timeout(150);assert f.locator('#flowRows312').count()==1 and f.locator('[name=name]').input_value()=='変更未保存';policy['accept']=True;pg.keyboard.press('Alt+ArrowLeft');pg.wait_for_timeout(200);assert f.locator('#flowPick31').is_visible();print('PASS navigation dirty draft cancel/confirm',flush=True)
 fr.evaluate("setPage('design')");pg.wait_for_timeout(150);fr.evaluate('document.activeElement&&document.activeElement.blur()');pg.keyboard.press('Control+f');f.locator('#cmdkInput71').wait_for();pg.keyboard.press('Escape');f.locator('#cmdkInput71').wait_for(state='hidden');pg.keyboard.press('F5');pg.wait_for_timeout(200);assert fr.evaluate("page==='design'&&D.scenarios.length>0");print('PASS Ctrl+F palette and F5 safe rerender',flush=True)
 fr.evaluate("setPage('run')");pg.wait_for_timeout(150);prior=fr.evaluate('selection');fr.evaluate('document.activeElement&&document.activeElement.blur()');pg.keyboard.press('Alt+Shift+ArrowRight');pg.wait_for_timeout(150);assert fr.evaluate('selection')!=prior;print('PASS separate previous/next trial shortcut',flush=True)
 assert not errors,errors;b.close()
