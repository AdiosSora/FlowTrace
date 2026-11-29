// プロジェクトの切り替え中は画面の操作を止める。開始と解除はホスト（WithSwitchAsync）が知らせる。
// ほかの画面の処理より先に入力を受けるため、このファイルは最初に読み込む。
(function () {
  'use strict';
  let current = 0, locked = false;
  const swallow = e => { if (locked && e.isTrusted) { e.preventDefault(); e.stopImmediatePropagation(); } };
  for (const type of ['keydown', 'keypress', 'keyup', 'beforeinput', 'pointerdown', 'pointerup', 'mousedown', 'mouseup', 'click', 'dblclick', 'auxclick', 'contextmenu', 'dragstart', 'dragover', 'drop', 'paste', 'cut'])
    window.addEventListener(type, swallow, true);
  const hold = on => { locked = on; document.documentElement.inert = on; };
  const unfinished = () => !$('editorOverlay').hidden || assetDirty312 || imageBusy || nativeBusy || !!document.querySelector('dialog[open],.flowBuilderOverlay71');
  const OPEN = '編集画面や入力中の内容を閉じるか保存してから、もう一度操作してください。';
  const UNSAVED = '保存できなかったため中止しました。';
  // 戻り値: '' は操作を止めた。文字列は中止の理由。null は返事の前に解除された。
  async function begin(seq) {
    current = seq;
    if (!hostReady) { hold(true); return ''; } // 読み込み失敗の画面には、保存する入力がない
    if (unfinished()) return OPEN;
    if (storageError) return UNSAVED;
    document.activeElement?.blur?.(); // 入力欄の確定（change）を先に済ませる
    if (!flush() || unfinished()) return OPEN;
    hold(true);
    const saved = await save();
    if (current !== seq) return null;
    if (saved === false) { hold(false); return UNSAVED; }
    return '';
  }
  function end(seq) { if (seq !== current) return; current = 0; hold(false); }
  window.switchLock80 = { begin, end };
})();
