// v0.75 段階5: 証跡の比較スライダー。
// 「再試験エビデンス比較」（retestDialog29。前回と今回の証跡を左右に並べる画面）に、見せ方の切り替えを足す。
// - 左右に並べる：今までどおり
// - 重ねて比べる：2枚を重ね、つまみを左右に動かした位置から右を今回、左を前回として見せる
// - 違いを強調：2枚を差の合成（difference）で重ね、変わった所だけを明るく見せる
// 画像は元の画面が読み込んだもの（#oldPreview29・#newPreview29 の src）をそのまま使う。プロジェクトのデータ D は変えない。
(() => {
  'use strict';
  const KEY = 'ux75.compareMode';
  const MODES = [['side', '左右に並べる'], ['slide', '重ねて比べる'], ['diff', '違いを強調']];
  const readMode = () => {
    try { const v = localStorage.getItem(KEY); return MODES.some(([k]) => k === v) ? v : 'side'; } catch { return 'side'; }
  };
  let mode = readMode(), pos = 50;

  function build(grid) {
    const bar = document.createElement('div');
    bar.className = 'cmp75Bar';
    bar.setAttribute('role', 'group');
    bar.setAttribute('aria-label', '比べ方');
    bar.innerHTML = MODES.map(([k, t]) => `<button type="button" class="small" data-cmp75="${k}">${t}</button>`).join('');
    const stage = document.createElement('div');
    stage.className = 'cmp75Stage';
    stage.innerHTML = `<div class="cmp75View"><img class="cmp75Old" alt="前回の証跡"><img class="cmp75New" alt="今回の証跡"><i class="cmp75Handle" aria-hidden="true"></i>
      <span class="cmp75Tag l">前回</span><span class="cmp75Tag r">今回</span></div>
      <input type="range" class="cmp75Range" min="0" max="100" step="1" aria-label="前回と今回の境目の位置（左が前回、右が今回）">
      <p class="cmp75Empty" role="status">前回と今回の両方の画像を選ぶと、重ねて比べられます。</p>`;
    grid.before(bar);
    grid.after(stage);
    stage.querySelector('.cmp75Range').addEventListener('input', e => { pos = Number(e.currentTarget.value); sync(); });
    // 元の画面が画像を読み込み直したら、こちらにも映す
    const watch = new MutationObserver(sync);
    for (const id of ['oldPreview29', 'newPreview29']) {
      const img = document.getElementById(id);
      if (img) watch.observe(img, { attributes: true, attributeFilter: ['src', 'hidden'] });
    }
    sync();
  }

  function sync() {
    const bar = document.querySelector('.cmp75Bar'), stage = document.querySelector('.cmp75Stage');
    const grid = document.querySelector('.previewGrid29');
    if (!bar || !stage || !grid) return;
    for (const b of bar.children) b.setAttribute('aria-pressed', String(b.dataset.cmp75 === mode));
    const a = document.getElementById('oldPreview29'), b = document.getElementById('newPreview29');
    const both = a && b && !a.hidden && !b.hidden && a.getAttribute('src') && b.getAttribute('src');
    // 画像の選択欄は枠の中にあるので、枠は残して画像だけを隠す
    grid.dataset.cmp75 = mode;
    stage.hidden = mode === 'side';
    stage.dataset.mode75 = mode;
    stage.querySelector('.cmp75View').hidden = !both;
    stage.querySelector('.cmp75Range').hidden = !both || mode !== 'slide';
    stage.querySelector('.cmp75Empty').hidden = Boolean(both);
    if (!both) return;
    const oldImg = stage.querySelector('.cmp75Old'), newImg = stage.querySelector('.cmp75New');
    if (oldImg.getAttribute('src') !== a.getAttribute('src')) oldImg.src = a.getAttribute('src');
    if (newImg.getAttribute('src') !== b.getAttribute('src')) newImg.src = b.getAttribute('src');
    const range = stage.querySelector('.cmp75Range');
    if (range.value !== String(pos)) range.value = String(pos);
    stage.style.setProperty('--cmp75', `${pos}%`);
  }

  document.addEventListener('click', e => {
    const b = e.target.closest?.('.cmp75Bar [data-cmp75]');
    if (!b) return;
    mode = b.dataset.cmp75;
    try { localStorage.setItem(KEY, mode); } catch (err) { console.warn('compare75 save', err); }
    sync();
  });

  // 再試験比較の画面が開いたら、切り替えを足す
  new MutationObserver(() => {
    const grid = document.querySelector('.previewGrid29');
    if (grid && !document.querySelector('.cmp75Bar')) { pos = 50; build(grid); }
  }).observe(document.body, { childList: true, subtree: true });

  window.compare75 = { get mode() { return mode; }, sync };
})();
