from pathlib import Path
import re


def wait_ui_idle(page):
    """残像・有限の動き・図の配置と、描画後の DOM の書き換えが終わるまで待つ。"""
    page.evaluate('''() => {
      window.__idleUi?.observer.disconnect();
      const state = window.__idleUi = {frames: 0};
      state.observer = new MutationObserver(records => {
        if (records.some(r => !r.target.closest?.('#sonner71') &&
          (r.type !== 'attributes' || r.oldValue !== r.target.getAttribute(r.attributeName)))) state.frames = 0;
      });
      state.observer.observe(document.documentElement, {
        subtree: true, childList: true, attributes: true, attributeOldValue: true, characterData: true
      });
    }''')
    try:
        page.wait_for_function('''() => {
          const state = window.__idleUi;
          const busy = document.querySelector('.ft-slide-ghost, [data-layout40="loading"], [data-layout-motion59="running"]')
            || document.documentElement.dataset.vt75
            || document.fonts.status !== 'loaded'
            || document.getAnimations().some(a =>
              !a.effect?.target?.closest?.('#sonner71') &&
              a.effect?.getComputedTiming().endTime !== Infinity &&
              (a.playState === 'running' || a.pending));
          if (busy) state.frames = 0;
          return !busy && ++state.frames >= 3;
        }''', polling='raf')
    finally:
        page.evaluate('window.__idleUi.observer.disconnect();delete window.__idleUi')


def _css(file):
    # v0.75 段階2: @import url("...") layer(名前); は、読み込み先の中身を @layer 名前 { } に入れて展開する（ブラウザーの読み込みと同じ結果）
    text = file.read_text(encoding="utf-8")
    return re.sub(r'@import url\("([^"]+)"\) layer\(([\w-]+)\);',
                  lambda m: "@layer " + m[2] + "{" + _css(file.parent / m[1]) + "}", text)


def load_ui(path):
    path=Path(path); html=path.read_text(encoding="utf-8")
    html=re.sub(r'<link rel="stylesheet" href="([^"]+)">',lambda m:"<style>"+_css(path.parent/m[1])+"</style>",html)
    return re.sub(r'<script src="([^"]+)"></script>',lambda m:"<script>"+(path.parent/m[1]).read_text(encoding="utf-8")+"</script>",html)


def review_mock73():
    """今の src から、v0.73 の体験版（レビュー用の外枠と追加データつき）を一時フォルダーに作り、その HTML を返す。
    mock/ の体験版は古いバージョンのまま残るので、今の画面を確かめる試験はこちらを読む（v0.75 段階7）。"""
    import subprocess, sys, tempfile
    root = Path(__file__).resolve().parents[1]
    dst = Path(tempfile.mkdtemp(prefix='mock73_')) / 'mock73.html'
    subprocess.run([sys.executable, str(root / 'mock/patch/build_mock73.py'), str(dst)], check=True)
    return dst.read_text(encoding='utf-8')
