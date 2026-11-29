// v0.75 段階5: 画面遷移図の上で、試験の進み具合をたどって見せる。
// - 試験がどの遷移を確かめるものかを求める（遷移から作った試験は source31 の id。業務フローから作った試験は、
//   操作・画面・機能が同じ遷移）。これを ux43 の「試験カバレッジ」でも使い、業務フローから作った試験も色に数える。
// - 画面遷移図では、実施中の試験の遷移と、操作する画面を光らせる（どの表示モードでも）。
// - 試験実施画面の右上（位置の表示の手前）に小さな地図を出す。押すと大きな地図が開き、そこから画面遷移図へ移れる。
// どれも見せ方だけで、プロジェクトのデータ D は変えない。
(() => {
  'use strict';
  const { html, signal } = window.ui75;

  /* ===== 試験と遷移の対応 ===== */
  function parentsOf(c) {
    for (const s of D.scenarios || []) for (const q of flat(s)) if (q.c === c) return q;
    return null;
  }
  // 遷移の id。決められなければ null
  function edgeOf(c, q = null) {
    const m = model31();
    if (!c) return null;
    if (c.source31?.type === 'edge') return m.edges.some(e => e.id === c.source31.id) ? c.source31.id : null;
    let cands = m.edges.filter(e => e.def?.action && e.def.action === c.action);
    if (cands.length > 1) {
      const p = q || parentsOf(c);
      const byId = new Map(m.nodes.map(n => [n.id, n]));
      const near = p ? cands.filter(e => byId.get(e.from)?.target === p.b.name && byId.get(e.from)?.feature === p.g.name) : [];
      if (near.length) cands = near;
    }
    if (cands.length > 1) {
      const first = c.expected?.[0]?.text;
      const same = cands.filter(e => e.def?.checks?.[0] === first);
      if (same.length) cands = same;
    }
    return cands[0]?.id || null;
  }
  const STATE = c => { const s = state(c); return s === 'OK' ? 'ok' : s === 'NG' ? 'ng' : s === '保留' ? 'hold' : 'pending'; };
  // 遷移ごとの状態（ux43 の stats と同じ決め方: NG があれば NG、次に保留、全部 OK なら OK）
  function statuses() {
    const m = model31(), by = new Map();
    for (const s of D.scenarios || []) for (const q of flat(s)) {
      if (window.systems80 && !window.systems80.owns(q.c.source31)) continue;
      const id = edgeOf(q.c, q);
      if (!id) continue;
      if (!by.has(id)) by.set(id, []);
      by.get(id).push(STATE(q.c));
    }
    const out = new Map();
    for (const e of m.edges) {
      const xs = by.get(e.id) || [];
      out.set(e.id, !xs.length ? 'missing' : xs.includes('ng') ? 'ng' : xs.includes('hold') ? 'hold' : xs.every(x => x === 'ok') ? 'ok' : 'pending');
    }
    return out;
  }

  // 実施中の試験。試験実施の画面で選んでいた試験を覚えておく（端末の中だけ）
  let lastCaseId = null;
  function current() {
    let c = null;
    try { c = currentCase(); } catch { c = null; }
    if (c) lastCaseId = c.id;
    else if (lastCaseId) for (const s of D.scenarios || []) for (const q of flat(s)) if (q.c.id === lastCaseId) c = q.c;
    const edge = c ? edgeOf(c) : null;
    return { c, edge };
  }

  /* ===== 地図の配置 ===== */
  // 画面遷移図をすでに並べていれば、その位置を使う。なければ、つながりの深さで列に並べる
  function layout() {
    const m = model31(), index = ui63.graphIndex(m);
    const links = m.edges.map(e => ({ id: e.id, a: index.key(e.from), b: index.key(e.to) })).filter(l => l.a && l.b);
    // 遷移の行き先が、画面の一覧（nodes）にない画面を指すことがある（実データで見つかった。`screen51:` の形の参照）。
    // その画面も地図に足す（足さないと位置がなく、地図を描けなかった）
    const keys = [...new Set([...m.nodes.map(n => index.key(n.id)), ...links.flatMap(l => [l.a, l.b])].filter(Boolean))];
    const elk = window.elk75?.last;
    if (elk?.pos && keys.length && keys.every(k => elk.pos.has(k))) {
      const pos = new Map(keys.map(k => { const p = elk.pos.get(k); return [k, { x: p.x, y: p.y, w: p.w || 120, h: p.h || 48 }]; }));
      return { keys, links, pos, w: elk.w || 400, h: elk.h || 240, index };
    }
    const depth = new Map(keys.map(k => [k, 0]));
    for (let i = 0; i < keys.length; i++) {
      let moved = false;
      for (const l of links) if (l.a !== l.b && depth.get(l.b) < depth.get(l.a) + 1 && depth.get(l.a) + 1 < keys.length) { depth.set(l.b, depth.get(l.a) + 1); moved = true; }
      if (!moved) break;
    }
    const rows = new Map(), pos = new Map();
    for (const k of keys) { const d = depth.get(k); const r = rows.get(d) || 0; rows.set(d, r + 1); pos.set(k, { x: d * 170, y: r * 80, w: 120, h: 48 }); }
    const w = Math.max(...[...pos.values()].map(p => p.x + p.w), 120), h = Math.max(...[...pos.values()].map(p => p.y + p.h), 48);
    return { keys, links, pos, w, h, index };
  }

  const LABEL = { ok: 'OK', ng: 'NG', hold: '保留', pending: '未判定', missing: '試験なし' };
  function MapSvg({ big }) {
    const L = layout(), st = statuses(), cur = current();
    const m = model31(), e = cur.edge ? m.edges.find(x => x.id === cur.edge) : null;
    const here = e ? L.index.key(e.from) : null;
    const pad = 16, vb = `${-pad} ${-pad} ${L.w + pad * 2} ${L.h + pad * 2}`;
    const mid = k => { const p = L.pos.get(k); return [p.x + p.w / 2, p.y + p.h / 2]; };
    const fs = Math.max(14, Math.min(28, L.w / 26));   // 地図の大きさに合わせた文字の大きさ
    return html`<svg class="trace75Svg" viewBox=${vb} preserveAspectRatio="xMidYMid meet" aria-hidden=${big ? null : 'true'} role=${big ? 'img' : null}
        aria-label=${big ? '画面遷移図の小さな地図。色は試験の結果、光っているのが実施中の試験' : null}>
      ${L.links.filter(l => l.a !== l.b).map(l => { const [x1, y1] = mid(l.a), [x2, y2] = mid(l.b);
        return html`<line key=${l.id} data-edge75=${l.id} data-st75=${st.get(l.id) || 'missing'} class=${l.id === cur.edge ? 'cur75' : ''} x1=${x1} y1=${y1} x2=${x2} y2=${y2} vector-effect="non-scaling-stroke"/>`; })}
      ${L.keys.map(k => { const p = L.pos.get(k);
        return html`<rect key=${k} data-screen75=${k} class=${k === here ? 'here75' : ''} x=${p.x} y=${p.y} width=${p.w} height=${p.h} rx="8" vector-effect="non-scaling-stroke"/>`; })}
      ${big ? L.keys.map(k => { const p = L.pos.get(k), n = L.index.screenByKey.get(k);
        return html`<text key=${'t' + k} x=${p.x + p.w / 2} y=${p.y + p.h / 2} dy="0.35em" font-size=${fs}>${(n?.target || k).slice(0, 8)}</text>`; }) : ''}
    </svg>`;
  }

  const open = signal(false);
  // x（描くたびに新しい試験の情報）を受け取る。signals は props が同じ部品を描き直さないので、判定の変化を拾うため
  function Mini({ x } = {}) {
    const m = model31();
    if (!m.edges?.length) return '';
    const cur = current(), st = statuses();
    const done = [...st.values()].filter(s => s === 'ok' || s === 'ng' || s === 'hold').length;
    const total = [...st.values()].filter(s => s !== 'missing').length;
    const where = cur.edge ? `実施中: ${LABEL[st.get(cur.edge)] || ''}` : 'この試験は遷移図の遷移と結び付いていません';
    return html`<span class="trace75">
      <button type="button" class="trace75Mini" data-trace75="toggle" aria-expanded=${open.value ? 'true' : 'false'}
        title=${`画面遷移図での位置（判定済み ${done}/${total} 遷移）`} aria-label=${`画面遷移図での位置を見る。判定済み ${done}/${total} 遷移`}>
        <${MapSvg} big=${false}/></button>
      ${open.value ? html`<div class="trace75Pop" role="dialog" aria-label="画面遷移図の小さな地図">
        <div class="trace75Top"><b>画面遷移図での位置</b><span>${`判定済み ${done}/${total} 遷移`}</span></div>
        <${MapSvg} big=${true}/>
        <p class="trace75Legend"><i data-st75="ok"></i>OK <i data-st75="ng"></i>NG <i data-st75="hold"></i>保留 <i data-st75="pending"></i>未判定 <i class="cur75"></i>${where}</p>
        <div class="trace75Act"><button type="button" class="r73-btn s" data-trace75="open">画面遷移図で開く</button>
          <button type="button" class="r73-btn s ghost" data-trace75="close">閉じる</button></div>
      </div>` : ''}
    </span>`;
  }

  document.addEventListener('click', e => {
    const b = e.target.closest?.('[data-trace75]');
    if (!b) { if (open.value && !e.target.closest?.('.trace75Pop')) { open.value = false; render(); } return; }
    const act = b.dataset.trace75;
    if (act === 'toggle') { open.value = !open.value; render(); return; }
    open.value = false;
    if (act === 'close') { render(); return; }
    if (act === 'open') {
      current();
      setPage('assets');
      assetMenu31('edges');
      const sel = document.getElementById('graphMode43');
      if (sel && sel.value !== 'coverage') { sel.value = 'coverage'; sel.dispatchEvent(new Event('change', { bubbles: true })); }
    }
  });
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && open.value) { open.value = false; render(); } });

  /* ===== 画面遷移図に印を付ける ===== */
  function mark() {
    const svg = document.querySelector('.grouped40 svg');
    if (!svg) return;
    const cur = current(), m = model31();
    const e = cur.edge ? m.edges.find(x => x.id === cur.edge) : null;
    const here = e ? ui63.graphIndex(m).key(e.from) : null;
    for (const g of svg.querySelectorAll('[data-diagram-edge31]')) {
      const on = g.dataset.diagramEdge31 === cur.edge;
      if (g.classList.contains('trace75Cur') !== on) g.classList.toggle('trace75Cur', on);
    }
    for (const g of svg.querySelectorAll('[data-screen40]')) {
      const on = g.dataset.screen40 === here;
      if (g.classList.contains('trace75Here') !== on) g.classList.toggle('trace75Here', on);
    }
  }
  let queued = false;
  new MutationObserver(() => {
    if (queued || page !== 'assets') return;
    queued = true;
    requestAnimationFrame(() => { queued = false; mark(); });
  }).observe(document.body, { childList: true, subtree: true });

  window.trace75 = { edgeOf, statuses, layout, mark, Mini, get current() { return current(); } };
})();
