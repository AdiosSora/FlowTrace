// v0.75 段階3: 動きを1つの方針にそろえる。
// - 一覧の出入りと並べ替え … AutoAnimate（vendor/auto-animate-0.11.0.local.js）。動くのは親要素の直下の子要素だけなので、
//   描き直しで親要素ごと作り直さないよう、morph75 で「変わったところだけ書き換える」。
// - 工程の切り替え … View Transitions（ヘッダーの工程ボタンを押したときだけ。プログラムからの setPage はすぐ切り替える）。
// - 画面遷移図の自動整列（D-11）… 箱と線を動かす処理は v0.59 の workspace58.js にある。View Transitions は SVG の中の要素に使えないので、
//   ここでは動かさない。ux40.js で、計算中も前回の位置に置くようにした（それまでは格子の仮配置から動き始めていた）。
// どれも「表示・操作設定」の動きの量に合わせる。無効と OS の「動きを減らす」では動かさない。
(() => {
  'use strict';
  const M = window.motion58;
  const level = () => M?.level || 'standard';
  const live = () => !M || M.enabled('micro');
  const DURATION = { minimal: 140, standard: 220, rich: 260 };
  const EASING = 'cubic-bezier(.2,.8,.2,1)';

  /* ===== 差分の書き換え ===== */
  // 子要素の対応は data-k75（なければ id）で取る。どちらもない子要素は、同じ種類のものを順番に対応させる
  const keyOf = n => n.nodeType === 1 ? (n.getAttribute('data-k75') || n.id || null) : null;
  const sameKind = (a, b) => a.nodeType === b.nodeType && (a.nodeType !== 1 || a.tagName === b.tagName);

  function syncAttributes(a, b) {
    for (const { name } of [...a.attributes]) if (!b.hasAttribute(name)) a.removeAttribute(name);
    for (const { name, value } of [...b.attributes]) if (a.getAttribute(name) !== value) a.setAttribute(name, value);
    // 入力中の欄は、打っている途中の値とカーソルを崩さない
    if (a === document.activeElement) return;
    if (a.tagName === 'INPUT') {
      if (a.value !== b.value) a.value = b.value;
      if (a.checked !== b.checked) a.checked = b.checked;
    }
    if (a.tagName === 'TEXTAREA' && a.value !== b.value) a.value = b.value;
  }

  function morphNode(a, b) {
    if (a.nodeType !== 1) {
      if (a.nodeValue !== b.nodeValue) a.nodeValue = b.nodeValue;
      return;
    }
    syncAttributes(a, b);
    morphChildren(a, b);
    if (a.tagName === 'SELECT' && a !== document.activeElement) {
      const selected = [...b.options].findIndex(o => o.selected);
      if (selected >= 0 && a.selectedIndex !== selected) a.selectedIndex = selected;
    }
  }

  function morphChildren(a, b) {
    const old = [...a.childNodes];
    const byKey = new Map();
    const loose = [];
    for (const n of old) {
      const k = keyOf(n);
      if (k && !byKey.has(k)) byKey.set(k, n); else loose.push(n);
    }
    const used = new Set();
    const next = [];
    let li = 0;
    for (const nb of [...b.childNodes]) {
      const k = keyOf(nb);
      let na = k ? byKey.get(k) : null;
      if (!k) {
        while (li < loose.length && (keyOf(loose[li]) || !sameKind(loose[li], nb))) li++;
        na = loose[li++] || null;
      }
      if (na && !used.has(na) && sameKind(na, nb)) {
        morphNode(na, nb);
        used.add(na);
        next.push(na);
      } else {
        next.push(nb);
      }
    }
    for (const n of old) if (!used.has(n)) n.remove();
    next.forEach((n, i) => { if (a.childNodes[i] !== n) a.insertBefore(n, a.childNodes[i] || null); });
  }

  // a を b と同じ中身にする。a の要素はできるだけそのまま使う（スクロール位置・フォーカス・動きの状態が残る）
  function morph75(a, b) {
    if (!a || !b || !sameKind(a, b)) return false;
    morphNode(a, b);
    return true;
  }

  /* ===== 一覧の動き（AutoAnimate） ===== */
  const lists = new Map();
  function options(extra) {
    return { duration: DURATION[level()] || DURATION.standard, easing: EASING, ...extra };
  }
  function animateList(el, extra = {}) {
    if (!el || typeof window.autoAnimate !== 'function') return null;
    let entry = lists.get(el);
    if (!entry || entry.level !== level()) {
      // 同じ要素にもう一度呼ぶと、設定だけが新しくなる（監視は重ならない）
      entry = { level: level(), extra, ctl: window.autoAnimate(el, options(extra)) };
      lists.set(el, entry);
    }
    if (live()) entry.ctl.enable(); else entry.ctl.disable();
    return entry.ctl;
  }
  function refreshLists() {
    for (const [el, entry] of [...lists]) {
      if (!el.isConnected) { entry.ctl.disable(); lists.delete(el); continue; }
      entry.level = '';
      animateList(el, entry.extra);
    }
  }
  document.addEventListener('motion58change', refreshLists);

  /* ===== 工程の切り替え（View Transitions） ===== */
  let transitioning = false;
  document.addEventListener('click', e => {
    const b = e.target.closest?.('#ftSteps .ft-step[data-act="page"]');
    if (!b || e.button !== 0 || transitioning || !document.startViewTransition || !M?.enabled('standard')) return;
    if (b.dataset.page === page || dlg.open || typeof flush !== 'function' || typeof setPage !== 'function') return;
    e.preventDefault();
    e.stopImmediatePropagation();
    if (!flush()) return;
    transitioning = true;
    const order = [...document.querySelectorAll('#ftSteps .ft-step[data-page]')].map(el => el.dataset.page);
    const fromIdx = order.indexOf(page), toIdx = order.indexOf(b.dataset.page);
    document.documentElement.dataset.vtDir = fromIdx >= 0 && toIdx >= 0 && toIdx < fromIdx ? 'back' : 'fwd';
    document.documentElement.dataset.vt75 = 'page';
    const t = document.startViewTransition(() => setPage(b.dataset.page));
    const done = () => { transitioning = false; delete document.documentElement.dataset.vt75; delete document.documentElement.dataset.vtDir; };
    t.finished.then(done, done);
    t.updateCallbackDone.catch(err => console.error('motion75 page', err));
  }, true);

  /* ===== 右下の通知（ux71 の #sonner71） ===== */
  // 出るときと消えるときは ux71 の CSS が動かすので、AutoAnimate は残った通知が詰まる動きだけを受け持つ
  function notices() {
    const root = document.getElementById('sonner71');
    if (root && !lists.has(root)) animateList(root, { animations: { add: false, remove: false } });
  }

  /* ===== 親要素ごと作り直される一覧（かご・定義の一覧） ===== */
  // この2つは描き直しのたびに親要素から作り直し、行のボタンに直接ハンドラを付けている。morph75 で要素を使い回すと
  // ハンドラが古いまま残るので使えない。代わりに、行の位置を行のキーごとに覚えておき、作り直した直後（描く前）に
  // 前の位置から新しい位置へ動かす（FLIP）。新しく増えた行だけ、ふわっと出す
  const FLIP = [
    { list: '.basketList42', row: '.basketRow42', key: r => r.dataset.candidate43 },
    // 定義の一覧（定義の画面の左の「対象・機能」）。グループの行の下に、開いたグループの画面が同じ親要素の中に並ぶ
    { list: '.treeList53', row: ':is(.treeGroup53, .treeScreen53)', key: treeKey }
  ];
  function treeKey(r) {
    const name = el => el?.querySelector(':scope > button:not(.treeExpand53)')?.textContent.trim() ?? el?.textContent.trim();
    if (r.classList.contains('treeGroup53')) return 'g:' + name(r);
    let g = r.previousElementSibling;
    while (g && !g.classList.contains('treeGroup53')) g = g.previousElementSibling;
    return 's:' + name(g) + '/' + r.textContent.trim();
  }
  const ADD_MS = 160;
  const flipLast = new Map();   // FLIP の項目 → (キー → 一覧の中での位置)

  function rowPositions(spec) {
    const out = new Map();
    for (const list of document.querySelectorAll(spec.list)) {
      const base = list.getBoundingClientRect();
      for (const r of list.querySelectorAll(':scope > ' + spec.row)) {
        const k = spec.key(r);
        if (!k) continue;
        const b = r.getBoundingClientRect();
        if (!b.width && !b.height) continue;   // 隠れている行
        out.set(k, { el: r, x: b.left - base.left + list.scrollLeft, y: b.top - base.top + list.scrollTop });
      }
    }
    return out;
  }

  const touches = (records, spec) => records.some(r => r.target.closest?.(spec.list) ||
    [...r.addedNodes, ...r.removedNodes].some(n => n.nodeType === 1 && (n.matches(spec.list) || n.querySelector(spec.list))));

  function flipLists(records) {
    for (const spec of FLIP) {
      if (!touches(records, spec)) continue;
      const before = flipLast.get(spec);
      const now = rowPositions(spec);
      flipLast.set(spec, now);
      if (!before || !before.size || !live()) continue;
      // 前と同じ行が1つもないときは、別の一覧に切り替わっただけなので動かさない
      if (![...now.keys()].some(k => before.has(k))) continue;
      const ms = DURATION[level()] || DURATION.standard;
      for (const [k, p] of now) {
        const old = before.get(k);
        if (old?.el === p.el) continue;   // 作り直していない行は動かさない
        if (!old) {
          p.el.animate([{ opacity: 0, transform: 'translateY(-4px)' }, { opacity: 1, transform: 'none' }], { duration: ADD_MS, easing: EASING });
          continue;
        }
        const dx = old.x - p.x, dy = old.y - p.y;
        if (Math.abs(dx) < 1 && Math.abs(dy) < 1) continue;
        p.el.animate([{ transform: `translate(${dx}px, ${dy}px)` }, { transform: 'none' }], { duration: ms, easing: EASING });
      }
    }
  }
  // 一覧の中のスクロールや窓の大きさが変わったら、覚えた位置を取り直す（古い位置から動き出さないように）
  const remember = () => { for (const spec of FLIP) flipLast.set(spec, rowPositions(spec)); };
  window.addEventListener('resize', remember);
  document.addEventListener('scroll', remember, { capture: true, passive: true });

  let frame = 0;
  new MutationObserver(records => {
    // 位置の比べ合わせは描く前（このコールバックの中）に行う。1フレーム待つと、新しい位置で一度描かれてしまう
    try { flipLists(records); } catch (err) { console.warn('motion75 flip', err); }
    if (frame) return;
    frame = requestAnimationFrame(() => { frame = 0; try { notices(); } catch (err) { console.warn('motion75 notices', err); } });
  }).observe(document.body, { childList: true, subtree: true });

  window.morph75 = morph75;
  window.motion75 = { morph: morph75, animateList, refreshLists, get listCount() { return lists.size; } };
})();
