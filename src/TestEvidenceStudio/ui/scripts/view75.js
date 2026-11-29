// v0.75 段階4: 画面を部品（Preact + htm + signals）で組むための共通の入口。
// - 同梱の vendor/preact-10.29.8-signals-htm.local.js が置いた window.preact・preactHooks・preactSignals・htm をまとめて、
//   window.ui75 から使えるようにする。部品は htm のタグ付きテンプレート（html`<div>…</div>`）で書く。ビルドの手順は要らない。
// - 既存の関数（I() のアイコン、shotPreview() の画像など）は HTML の文字列を返すので、raw() で同じ要素の部品に直す。
//   dangerouslySetInnerHTML で包むと、包むための要素が1つ増えて見た目が変わるため。
(() => {
  'use strict';
  const P = window.preact, H = window.preactHooks, S = window.preactSignals, htm = window.htm;
  if (!P || !H || !S || !htm) { console.error('view75: Preact を読み込めませんでした'); return; }
  const html = htm.bind(P.h);

  // 文字列を一度だけ解析し、要素の木（タグ・属性・子）を覚えておく。部品は描くたびに新しく作る（同じ部品を2か所で使えないため）
  const parsed = new Map();
  const MAX_CACHE = 2000;
  const MAX_CACHED_LENGTH = 4096; // 画像の data URL のような長い文字列は覚えない（覚えると記憶を食うだけで、使い回されにくい）
  function tree(node) {
    if (node.nodeType === 3) return node.nodeValue;
    if (node.nodeType !== 1) return null;
    const props = {};
    for (const a of node.attributes) props[a.name] = a.value;
    return { tag: node.localName, props, kids: [...node.childNodes].map(tree).filter(k => k != null) };
  }
  function build(t) {
    return typeof t === 'string' ? t : P.h(t.tag, t.props, ...t.kids.map(build));
  }
  function raw(source) {
    const text = source == null ? '' : String(source);
    if (!text) return null;
    let t = parsed.get(text);
    if (!t) {
      const tpl = document.createElement('template');
      tpl.innerHTML = text;
      t = [...tpl.content.childNodes].map(tree).filter(k => k != null);
      if (text.length <= MAX_CACHED_LENGTH) {
        if (parsed.size >= MAX_CACHE) parsed.clear();
        parsed.set(text, t);
      }
    }
    return t.length === 1 ? build(t[0]) : t.map(build);
  }

  window.ui75 = {
    h: P.h, html, render: P.render, Fragment: P.Fragment, raw,
    useState: H.useState, useEffect: H.useEffect, useLayoutEffect: H.useLayoutEffect, useRef: H.useRef, useMemo: H.useMemo,
    signal: S.signal, computed: S.computed, effect: S.effect, batch: S.batch, useSignal: S.useSignal, useComputed: S.useComputed,
  };
})();
