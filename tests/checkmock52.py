# v0.74: 左ナビは作業工程の表示（#ftSteps）に置き換えたため、画面の切り替えは工程のボタンで行う
from playwright.sync_api import sync_playwright
from ui_source import review_mock73
# 体験版の外枠の iframe では、画面切り替えの動きの間に Chromium が落ちる（Target crashed）。そのため動きを減らして開く（通常の設定の画面切り替えは motion75.py が外枠なしで確かめる）
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']); pg=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce'); errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.set_content(review_mock73());f=pg.frame_locator('#app');f.locator('.home54').wait_for(timeout=15000);assert f.locator('#ftSteps [data-page]').count()>=6;f.locator('#ftSteps [data-page=summary]').click();f.locator('#review52').wait_for();assert f.locator('#review52 .reviewRow54').count()>0;assert not errs,errs;print('PASS standalone generated HTML, sample fixture, workflow, quality panel');b.close()
