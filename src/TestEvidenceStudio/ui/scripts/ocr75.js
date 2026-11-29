// v0.75 段階6: 撮った画像の文字（Windows の文字認識）から、判定の候補を出す。
//
// 方針
// - アプリ（C#）が撮影のあとに読んだ文字を {type:'ocr', imageKey, text} で送ってくる。文字はこの画面のメモリにだけ置き、試験データ（D）にも保存にも入れない。
// - 確認観点の文に「」か『』で囲んだ文言があり、その確認に付いた証跡の画像に全部の文言が見つかったら、「OK にしますか」と勧める。
// - 判定は人がする。勧めるボタンは、操作バーの OK と同じ判定（data-act="judge26"）を押すだけで、証跡不足の扱いなどは既存の判定の処理に任せる。
// - 比べるときは、全角・半角をそろえ（NFKC）、空白を除く。文字認識は文字のあいだに空白を入れることがあるため。
(function () {
  'use strict';

  const MAX_IMAGES = 200; // メモリに置く画像の数の上限。古いものから捨てる
  const MIN_LENGTH = 2;   // 1文字の文言は、たまたま一致しやすいので候補にしない
  const texts = new Map(); // imageKey → 正規化した文字
  const KEY = /^[a-f0-9]{64}$/;

  // 文字認識は長音「ー」を「一」や「-」と読むことがある（実機の確認で見つかった）。カタカナの後に続くものだけを「ー」にそろえる
  // （「一覧」や「OBS-001」のように、カタカナの後でないものは変えない）
  const LONG_VOWEL = /(?<=[ァ-ヶー])[一\-‐‑–—―−]/g;
  const norm = t => String(t ?? '').normalize('NFKC').replace(/\s+/g, '').replace(LONG_VOWEL, 'ー');

  // 確認観点の文から「」『』で囲んだ文言を取り出す
  function phrases(text) {
    const out = [];
    for (const m of String(text ?? '').matchAll(/[「『]([^「」『』]{1,80})[」』]/g)) {
      const key = norm(m[1]);
      if (key.length >= MIN_LENGTH && !out.some(p => p.key === key)) out.push({ show: m[1], key });
    }
    return out;
  }

  function receive(m) {
    if (!KEY.test(m?.imageKey || '') || typeof m.text !== 'string') return;
    texts.delete(m.imageKey);
    texts.set(m.imageKey, norm(m.text));
    while (texts.size > MAX_IMAGES) texts.delete(texts.keys().next().value);
    // 編集中の窓があるときは描き直さない（次に描いたときに候補が出る）
    if (page === 'run' && !dlg.open && $('editorOverlay').hidden) render();
  }

  // 候補の文言（全部見つかったときだけ）を返す。判定済み・文言なし・文字が未着のときは null
  function hint(c, i) {
    const e = c?.expected?.[i];
    if (!e || e.result) return null;
    const ps = phrases(e.text);
    if (!ps.length) return null;
    const seen = proofDetail293(c, i).linked
      .map(z => texts.get(z.imageKey || captureKey75(z.imageData)))
      .filter(Boolean);
    if (!seen.length) return null;
    return ps.every(p => seen.some(t => t.includes(p.key))) ? ps.map(p => p.show) : null;
  }

  window.ocr75 = { receive, hint, phrases, norm, clear: () => texts.clear() };
})();
