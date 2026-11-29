# v0.74: 左ナビは作業工程の表示（#ftSteps）に置き換えたため、画面の切り替えは工程のボタンで行う
from playwright.sync_api import sync_playwright
from ui_source import review_mock73
# 体験版の外枠の iframe では、画面切り替えの動きの間に Chromium が落ちる（Target crashed）。そのため動きを減らして開く（通常の設定の画面切り替えは motion75.py が外枠なしで確かめる）
import shutil
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);pg=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce');errors=[];requests=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.on('request',lambda r:requests.append(r.url) if r.url.startswith(('http://','https://')) else None);pg.context.set_offline(True);pg.set_content(review_mock73());f=pg.frame_locator('#app');f.locator('.home54').wait_for(timeout=20000);f.locator('#ftSteps [data-page=design]').click();# click actual command (may be in scenario menu)
 btn=f.locator('[data-act=grid28]').first
 if not btn.is_visible():
  btn.locator('xpath=ancestor::details[1]/summary').click()
 btn.click();f.locator('.fastGrid61 .tabulator-row').first.wait_for();f.locator('#dockToggle61').click();f.locator('.gridCheck61').wait_for();f.locator('#dlg button[data-act=close]').last.click();f.locator('#ftSteps [data-page=assets]').click();f.locator('#assetNav312 [data-tab=flows]').click();f.locator('.flowTools44 .ts-control').wait_for();assert not errors,errors;assert not requests,requests;print('PASS final standalone HTML actual grid, dock, Tom Select, zero external requests',flush=True);b.close()
