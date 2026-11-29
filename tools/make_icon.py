"""ui/assets/flowtrace.svg から、アプリ用の flowtrace.ico と画面用の PNG を作る。

SVG の描画には Playwright の Chromium を使い、.ico への詰め合わせには Pillow を使う。
使い方: python tools/make_icon.py
"""
import base64
from io import BytesIO
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / 'src/TestEvidenceStudio'
SVG = APP / 'ui/assets/flowtrace.svg'
SIZES = [16, 20, 24, 32, 40, 48, 64, 128, 256]


def render(page, size):
    page.set_viewport_size({'width': size, 'height': size})
    page.set_content(f'<html><body style="margin:0;background:transparent">'
                     f'<img src="data:image/svg+xml;base64,{base64.b64encode(SVG.read_bytes()).decode()}" '
                     f'width="{size}" height="{size}" style="display:block"></body></html>')
    page.wait_for_timeout(50)
    return Image.open(BytesIO(page.screenshot(omit_background=True))).convert('RGBA')


with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page()
    images = {s: render(pg, s) for s in SIZES}
    b.close()

images[256].save(APP / 'flowtrace.ico', sizes=[(s, s) for s in SIZES], append_images=[images[s] for s in SIZES[:-1]])
images[64].save(APP / 'ui/assets/flowtrace-64.png')
images[256].save(ROOT / 'flowtrace.png')
print('ok', (APP / 'flowtrace.ico').stat().st_size)
