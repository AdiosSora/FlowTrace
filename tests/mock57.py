# v0.74: 左ナビは作業工程の表示（#ftSteps）に置き換えたため、画面の切り替えは工程のボタンで行う
from playwright.sync_api import sync_playwright
from ui_source import review_mock73
# 体験版の外枠の iframe では、画面切り替えの動きの間に Chromium が落ちる（Target crashed）。そのため動きを減らして開く（通常の設定の画面切り替えは motion75.py が外枠なしで確かめる）
import shutil
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);pg=b.new_page(viewport={'width':1600,'height':1000},reduced_motion='reduce');err=[];pg.on('pageerror',lambda e:err.append(str(e)));pg.set_default_timeout(10000);pg.set_content(review_mock73());f=pg.frame_locator('#app');f.locator('.home54').wait_for();f.locator('#ftSteps [data-page=assets]').click();f.locator('#assetNav312 [data-tab=edges]').click();f.locator('.grouped40[data-layout40=ready]').wait_for(timeout=20000);f.locator('[data-mode53=test]').click();f.locator('[data-zoom32=fit]').click();f.locator('[data-diagram-node31=m2]').click();f.locator('[data-diagram-node31=m1]').click();f.locator('[data-diagram-node31=m5]').click();assert f.locator('.branchCard56').count()>=2;f.locator('.branchCard56').first.click();f.locator('#branchBasket56').click();assert '1' in f.locator('#basketButton42').inner_text();assert not err,err;print('PASS standalone HTML actual sample branch selection and basket',flush=True);b.close()
