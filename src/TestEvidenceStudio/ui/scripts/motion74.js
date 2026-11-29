(function () {
  'use strict';
  if (!window.motion58) return;
  const M = window.motion58;
  const EO = 'cubic-bezier(.2,.8,.2,1)';
  const PAGE_ORDER = ['home42', 'assets', 'design', 'run', 'summary', 'io', 'scenarios', 'other'];
  const SVG_NS = 'http://www.w3.org/2000/svg';
  const TRG_ICO = {
    press: '<circle class="rp" cx="8" cy="8" r="6"/><path d="M8 2.5v1.5M2.5 8H4M4.2 4.2l1 1"/><path class="pt" d="M9 9l10 4.2-4.1 1.5L13.4 19z"/>',
    input: '<rect x="2.5" y="6.5" width="19" height="11" rx="2"/><path class="tx" d="M6 12h7"/><path class="caret" d="M14.5 9.5v5"/>',
    time: '<circle cx="12" cy="12" r="8.5"/><path d="M12 12V7.5"/><path class="hand" d="M12 12l3.6 2.1"/>',
    ext: '<path d="M15 4h4a1.5 1.5 0 0 1 1.5 1.5v13A1.5 1.5 0 0 1 19 20h-4"/><g class="ar"><path d="M3 12h11"/><path d="M10 8l4 4-4 4"/></g>'
  };
  const TRG_LABEL = { press: '押す', input: '変える', time: '時間・自動', ext: '受ける' };
  const TRG_WIDTH = { press: 72, input: 87, time: 117, ext: 87 };
  let lastPage = null;
  let snap = null;
  let pendingTab = null;
  let pendingSave = null;
  let saveSeq = 0;
  let miniFaded = false;
  const marks = new Map();
  const activeGhosts = new Set();

  const reduced = () => matchMedia('(prefers-reduced-motion: reduce)').matches || document.documentElement.dataset.motion58 === 'off' || !M.enabled('micro');

  function anim(el, frames, duration, opt = {}) {
    if (!el?.isConnected || !el.animate || reduced()) return null;
    return el.animate(frames, Object.assign({ easing: EO, fill: 'none' }, opt, { duration }));
  }

  function markClass(el, cls, ms) {
    if (!el?.isConnected) return;
    let set = marks.get(el);
    if (!set) { set = new Map(); marks.set(el, set); }
    clearTimeout(set.get(cls));
    el.classList.remove(cls);
    void el.offsetWidth;
    el.classList.add(cls);
    set.set(cls, setTimeout(() => {
      el.classList.remove(cls);
      set.delete(cls);
      if (!set.size) marks.delete(el);
    }, ms));
  }

  function syncMarks() {
    for (const [el, set] of [...marks]) {
      if (!el.isConnected) { marks.delete(el); continue; }
      for (const cls of set.keys()) el.classList.add(cls);
    }
  }

  function clearGhosts() {
    for (const g of activeGhosts) g.remove();
    activeGhosts.clear();
  }

  function opaqueBg(el) {
    for (let n = el; n && n.nodeType === 1; n = n.parentElement) {
      const bg = getComputedStyle(n).backgroundColor;
      if (bg && bg !== 'transparent' && bg !== 'rgba(0, 0, 0, 0)') return bg;
    }
    return '';
  }

  const GHOST_STYLE_DATA = new Set(('add291 cell13 close33 closed44 closed78 cmp75 col13 compact65 copy27 count69 coverage43 density43 density65 ' +
    'diagram-edge31 diagram-node31 dock62 dock64 er49 floating62 flow55 flow75 hint75 icon63 impact311 impact43 kind kind71 kind78 label52 max41 metric ' +
    'mode45 mode53 mode75 motion43 motion58 motion75 overview79 page page32 phase-state result role78 screen40 split41 st75 state state78 status tab44 theme62 tone ' +
    'vt75 vt-dir workspace54 zoom32').split(' ').map(a => `data-${a}`));

  function stripGhostAttrs(el) {
    for (const n of [el, ...el.querySelectorAll('*')]) {
      for (const a of n.getAttributeNames()) {
        if (a === 'id' || a === 'name' || (a.startsWith('data-') && !GHOST_STYLE_DATA.has(a))) n.removeAttribute(a);
      }
    }
  }

  function captureGhost(el, clipEl, host) {
    if (!el?.isConnected || reduced()) return null;
    const r = el.getBoundingClientRect();
    if (!r.width || !r.height) return null;
    const cr = (clipEl?.isConnected ? clipEl : el).getBoundingClientRect();
    if (!cr.width || !cr.height) return null;
    const cl = el.cloneNode(true);
    stripGhostAttrs(cl);
    cl.querySelectorAll('.ft-vf, .ft-flash, .ft-shot-fly, .ft-slide-ghost').forEach(n => n.remove());
    return {
      cl,
      r,
      cr,
      bg: opaqueBg(el),
      scrollTop: el.scrollTop || 0,
      scrollLeft: el.scrollLeft || 0,
      host: host || null,
    };
  }

  function slideOut(ghost, dir) {
    if (!ghost || reduced()) return;
    const host = ghost.host?.isConnected ? ghost.host : document.body;
    const useAbs = host !== document.body;
    let clLeft, clTop, clW, clH, inLeft, inTop;
    if (useAbs) {
      const hr = host.getBoundingClientRect();
      clLeft = ghost.cr.left - hr.left;
      clTop = ghost.cr.top - hr.top;
      clW = ghost.cr.width;
      clH = ghost.cr.height;
      inLeft = ghost.r.left - ghost.cr.left;
      inTop = ghost.r.top - ghost.cr.top;
    } else {
      const sub = $('sub');
      const topBar = document.querySelector('header.top');
      const floorTop = Math.max(0, sub ? sub.getBoundingClientRect().bottom : 0, topBar ? topBar.getBoundingClientRect().bottom : 0);
      clLeft = Math.max(0, ghost.cr.left);
      clTop = Math.max(floorTop, ghost.cr.top);
      clW = Math.min(window.innerWidth, ghost.cr.right) - clLeft;
      clH = Math.min(window.innerHeight, ghost.cr.bottom) - clTop;
      inLeft = ghost.r.left - clLeft;
      inTop = ghost.r.top - clTop;
    }
    if (clW <= 0 || clH <= 0) return;
    const wrap = document.createElement('div');
    wrap.className = 'ft-slide-ghost';
    wrap.setAttribute('aria-hidden', 'true');
    wrap.inert = true;
    wrap.dataset.ftSlideDir = dir < 0 ? 'back' : 'fwd';
    wrap.style.cssText = `position:${useAbs ? 'absolute' : 'fixed'};left:${clLeft}px;top:${clTop}px;width:${clW}px;height:${clH}px;overflow:hidden;pointer-events:none;z-index:${useAbs ? 24 : 20};`;
    const inner = ghost.cl;
    inner.style.position = 'absolute';
    inner.style.left = `${inLeft}px`;
    inner.style.top = `${inTop}px`;
    inner.style.width = `${ghost.r.width}px`;
    inner.style.height = `${ghost.r.height}px`;
    inner.style.margin = '0';
    inner.style.boxSizing = 'border-box';
    if (ghost.bg && (!inner.style.backgroundColor || inner.style.backgroundColor === 'transparent')) {
      inner.style.backgroundColor = ghost.bg;
    }
    wrap.append(inner);
    host.append(wrap);
    if (ghost.scrollTop) inner.scrollTop = ghost.scrollTop;
    if (ghost.scrollLeft) inner.scrollLeft = ghost.scrollLeft;
    activeGhosts.add(wrap);
    const done = () => {
      wrap.remove();
      activeGhosts.delete(wrap);
    };
    const a = anim(inner, [{ opacity: 1, transform: 'none' }, { opacity: 0, transform: `translateX(${-16 * dir}px)` }], 220, { fill: 'forwards' });
    if (a) a.finished.then(done, done);
    else done();
  }

  function slideIn(el, dir) {
    if (!el?.isConnected) return;
    el.classList.add('ft-slide-in');
    el.dataset.ftSlideDir = dir < 0 ? 'back' : 'fwd';
    anim(el, [{ opacity: 0, transform: `translateX(${16 * dir}px)` }, { opacity: 1, transform: 'none' }], 220);
  }

  function activeTabIndex(bar) {
    if (!bar) return -1;
    const btns = [...bar.querySelectorAll(':scope > button')];
    return btns.findIndex(b => b.getAttribute('aria-current') === 'page' || b.getAttribute('aria-pressed') === 'true' || b.getAttribute('aria-selected') === 'true' || b.classList.contains('primary') || b.classList.contains('active'));
  }

  function tabPane(bar) {
    if (!bar) return null;
    if (bar.matches('.definitionTabs54')) {
      return bar.closest('.definitionDetail53')?.querySelector('.definitionRelated54:not([hidden]), .hierList48:not([hidden])') || null;
    }
    if (bar.matches('.assetNav312')) return document.querySelector('.assetBody31');
    return document.querySelector('#main section.panel > .pad');
  }

  function tagWindows() {
    document.querySelectorAll('dialog, #editorOverlay, #cmdkBackdrop71, .flowBuilderOverlay71, #basketPanel42').forEach(el => {
      if (!el.classList.contains('ft-win-fade')) el.classList.add('ft-win-fade');
    });
  }

  function edgeTrigger(m, e) {
    const src = m.nodes.find(n => n.id === e.from);
    const dst = typeof target51 === 'function' ? target51(m, e.to) : m.nodes.find(n => n.id === e.to);
    const text = `${e.type || ''} ${e.def?.action || ''} ${src?.feature || ''}`;
    if (src?.type === 'バッチ' || /バッチ|夜間|定期|自動|時間/.test(text)) return 'time';
    if (src?.type === 'API' || src?.type === '外部システム' || dst?.type === 'API' || dst?.type === '外部システム' || e.type === '呼出' || /API|外部|連携|受信/.test(text)) return 'ext';
    if ((/検索|入力|変更|絞り込|編集|条件/.test(text) && !/ボタン.*押|を押す/.test(text)) || ['更新', '参照', 'DB確認'].includes(e.type)) return 'input';
    return 'press';
  }

  function decorateTriggers() {
    const box = document.querySelector('.diagram31.grouped40');
    if (!box || box.dataset.layout40 === 'loading') return;
    const svg = box.querySelector('svg');
    if (!svg || svg.dataset.ftTrg === '1') return;
    const m = typeof model31 === 'function' ? model31() : null;
    if (!m?.edges?.length) return;
    const byId = new Map(m.edges.map(e => [e.id, e]));
    svg.dataset.ftTrg = '1';
    for (const g of svg.querySelectorAll('g.edge40[data-diagram-edge31]')) {
      if (g.querySelector('.ft-trg')) continue;
      const e = byId.get(g.dataset.diagramEdge31);
      if (!e) continue;
      const kind = edgeTrigger(m, e);
      let x = 0, y = 0, ok = false;
      const oldCircle = g.querySelector(':scope > g > circle');
      if (oldCircle) {
        x = parseFloat(oldCircle.getAttribute('cx'));
        y = parseFloat(oldCircle.getAttribute('cy'));
        oldCircle.parentElement.classList.add('ft-trg-old');
        ok = Number.isFinite(x) && Number.isFinite(y);
      }
      if (!ok) {
        const path = g.querySelector(':scope > path:not([stroke="transparent"])');
        if (path?.getTotalLength) {
          const len = path.getTotalLength();
          if (len > 0) {
            const pt = path.getPointAtLength(len * 0.5);
            x = pt.x;
            y = pt.y;
            ok = true;
          }
        }
      }
      if (!ok) continue;
      const w = TRG_WIDTH[kind] || 87;
      const wrap = document.createElementNS(SVG_NS, 'g');
      wrap.setAttribute('class', 'ft-trg');
      wrap.setAttribute('data-trigger', kind);
      wrap.setAttribute('transform', `translate(${x.toFixed(1)}, ${y.toFixed(1)})`);
      wrap.innerHTML = `<g class="ft-trg-pill"><rect class="ft-trg-bg" x="${(-w / 2).toFixed(1)}" y="-15" width="${w}" height="30" rx="15"/><svg class="ft-trg-ico i-${kind}" x="${(-w / 2 + 8).toFixed(1)}" y="-9" width="18" height="18" viewBox="0 0 24 24" aria-hidden="true">${TRG_ICO[kind]}</svg><text class="ft-trg-label" x="${(-w / 2 + 31).toFixed(1)}" y="5.2">${TRG_LABEL[kind]}</text></g>`;
      g.append(wrap);
    }
  }

  function judgeOK42B(badge) {
    if (!badge) return;
    markClass(badge, 'ft-judge-ok', 560);
    anim(badge, [
      { transform: 'scale(.6)', opacity: 0 },
      { transform: 'scale(1.1)', opacity: 1, offset: 0.6 },
      { transform: 'none', opacity: 1 }
    ], 240);
    const ck = badge.querySelector('svg path');
    if (ck && !reduced()) {
      const len = Math.ceil(ck.getTotalLength?.() || 24);
      ck.style.strokeDasharray = String(len);
      const a = anim(ck, [{ strokeDashoffset: len }, { strokeDashoffset: 0 }], 180, { delay: 60, fill: 'backwards' });
      const clear = () => { ck.style.strokeDasharray = ''; };
      if (a) a.finished.then(clear, clear); else clear();
    }
  }

  function judgeNG42B(el) {
    if (!el) return;
    markClass(el, 'ft-judge-ng', 460);
    anim(el, [
      { transform: 'none' },
      { transform: 'translateX(-5px)' },
      { transform: 'translateX(5px)' },
      { transform: 'translateX(-3px)' },
      { transform: 'translateX(2px)' },
      { transform: 'none' }
    ], 260, { easing: 'ease-out' });
    const reason = el.querySelector('.r73-reason');
    if (reason) {
      markClass(reason, 'ft-reason-open', 600);
      anim(reason, [{ opacity: 0, transform: 'translateY(-4px)' }, { opacity: 1, transform: 'none' }], 200);
    }
  }

  function triggerSave45B(btn) {
    if (!btn?.isConnected) return;
    clearTimeout(btn._ftSaveT);
    clearTimeout(btn._ftRestoreT);
    if (btn._ftOrigHtml == null) btn._ftOrigHtml = btn.innerHTML;
    const w = Math.max(84, Math.ceil(btn.getBoundingClientRect().width));
    btn.style.minWidth = `${w}px`;
    btn.classList.add('ft-savebtn');
    if (!btn.querySelector('.ft-save-l1')) {
      btn.innerHTML = `<span class="ft-save-l1">${btn._ftOrigHtml}</span><span class="ft-save-l2"><svg viewBox="0 0 16 16" aria-hidden="true"><path class="ft-ck" d="M3.5 8.5l3 3 6-7"/></svg>保存済み</span>`;
    }
    void btn.offsetWidth;
    btn.classList.add('ft-saved');
    btn.style.setProperty('background', 'var(--ft-ok-bg, #E6F4EC)', 'important');
    btn.style.setProperty('border-color', 'var(--ft-ok, #2E7D4F)', 'important');
    btn.style.setProperty('color', 'var(--ft-ok, #2E7D4F)', 'important');
    const ck = btn.querySelector('.ft-ck');
    if (ck) anim(ck, [{ strokeDashoffset: 16 }, { strokeDashoffset: 0 }], 200, { delay: 80, fill: 'backwards' });
    const last = $('saveLabel');
    if (last) anim(last, [{ backgroundColor: 'var(--ft-ok-bg, #E6F4EC)' }, { backgroundColor: 'transparent' }], 900);
    btn._ftSaveT = setTimeout(() => {
      btn.classList.remove('ft-saved');
      btn.style.removeProperty('background');
      btn.style.removeProperty('border-color');
      btn.style.removeProperty('color');
      btn._ftRestoreT = setTimeout(() => {
        if (!btn.isConnected || btn.classList.contains('ft-saved')) return;
        if (btn._ftOrigHtml != null) {
          btn.innerHTML = btn._ftOrigHtml;
          delete btn._ftOrigHtml;
        }
        btn.classList.remove('ft-savebtn');
        btn.style.minWidth = '';
      }, 220);
    }, 1700);
  }

  function showSaved(req) {
    if (!req || (typeof storageError === 'boolean' && storageError)) return;
    const target = req.el?.isConnected ? req.el : (req.sel ? document.querySelector(req.sel) : null);
    if (target) triggerSave45B(target);
  }

  function runState() {
    const rows = ordered();
    const c = currentCase();
    return {
      caseId: c?.id,
      shots: c ? c.shots.length : 0,
      results: c ? c.expected.map(e => e.result || '') : [],
      done: rows.filter(q => ['OK', 'NG', '保留'].includes(state(q.c))).length,
      total: rows.length,
      status: Object.fromEntries(rows.map(q => [q.c.id, state(q.c)])),
    };
  }

  function animateRun(runGhost) {
    const root = $('run73');
    if (!root) { snap = null; return; }
    const now = runState();
    const before = snap;
    snap = now;
    if (!before) return;

    if (now.caseId !== before.caseId) {
      const rows = ordered();
      const prevIdx = rows.findIndex(q => q.c.id === before.caseId);
      const nextIdx = rows.findIndex(q => q.c.id === now.caseId);
      const dir = prevIdx >= 0 && nextIdx >= 0 && nextIdx < prevIdx ? -1 : 1;
      clearGhosts();
      if (runGhost) slideOut(runGhost, dir);
      slideIn(root.querySelector('.r73-in'), dir);
      return;
    }
    now.results.forEach((r, i) => {
      if (!r || r === before.results[i]) return;
      const card = root.querySelectorAll('.r73-check')[i];
      if (r === 'OK') judgeOK42B(card?.querySelector('.r73-badge:last-of-type'));
      else if (r === 'NG') judgeNG42B(card);
      else anim(card?.querySelector('.r73-badge:last-of-type'), [{ transform: 'scale(.85)', opacity: 0.5 }, { transform: 'none', opacity: 1 }], 180);
    });
    const row = root.querySelector(`.r73-row[data-id="${now.caseId}"]`);
    const st = now.status[now.caseId], prevSt = before.status[now.caseId];
    if (row && st !== prevSt && ['OK', 'NG', '保留'].includes(st)) {
      if (st === 'OK') {
        anim(row.querySelector('.r73-st'), [{ transform: 'scale(.6)', opacity: 0 }, { transform: 'scale(1.1)', opacity: 1, offset: 0.6 }, { transform: 'none', opacity: 1 }], 240);
      } else if (st === 'NG') {
        judgeNG42B(row);
      }
    }
    if (now.total && now.done === now.total && before.done < before.total) {
      const head = root.querySelector('.r73-listhead');
      if (head) markClass(head, 'ft-alldone-pop', 650);
      notifySaved75('すべての試験の判定が終わりました。おつかれさまでした');
    }
  }

  document.addEventListener('click', e => {
    const tabBtn = e.target.closest?.('.assetNav312 > button, .summaryTabs48 > button, .definitionTabs54 > button, .tabs > button[data-tab]');
    if (tabBtn && !tabBtn.disabled) {
      const bar = tabBtn.parentElement;
      const btns = [...bar.querySelectorAll(':scope > button')];
      const cur = activeTabIndex(bar);
      const nx = btns.indexOf(tabBtn);
      if (cur >= 0 && nx >= 0 && cur !== nx) {
        const prevPane = tabPane(bar);
        const barSel = bar.matches('.definitionTabs54') ? '.definitionTabs54'
          : bar.matches('.assetNav312') ? '.assetNav312'
          : bar.matches('.summaryTabs48') ? '.summaryTabs48'
          : '.tabs';
        pendingTab = {
          dir: nx > cur ? 1 : -1,
          at: performance.now(),
          barSel,
          prevIdx: cur,
          prevPane,
          ghost: captureGhost(prevPane, prevPane?.parentElement || prevPane),
        };
        scheduleDecorations();
      }
    }
    const saveBtn = e.target.closest?.('#manualSave42, [data-act="saveCase"], [data-act="saveNode"]');
    if (saveBtn && !saveBtn.disabled) {
      const sel = saveBtn.id ? `#${saveBtn.id}` : `[data-act="${saveBtn.dataset.act}"]`;
      pendingSave = { el: saveBtn, sel, at: performance.now() };
    }
    const miniBtn = e.target.closest?.('[data-act="nativeMini"]');
    if (miniBtn && !miniBtn.disabled) {
      miniFaded = true;
      anim($('main'), [{ opacity: 1 }, { opacity: 0 }], 240);
    }
  }, true);

  document.addEventListener('pointerdown', e => {
    if (e.pointerType === 'mouse' || reduced()) return;
    const trg = e.target.closest?.('.ft-trg');
    if (!trg) return;
    trg.classList.remove('hov');
    void trg.getBoundingClientRect();
    trg.classList.add('hov');
    clearTimeout(trg._ftHov);
    trg._ftHov = setTimeout(() => trg.classList.remove('hov'), 900);
  }, true);

  document.addEventListener('keydown', e => {
    if (!e.isComposing && (e.ctrlKey || e.metaKey) && !e.altKey && !e.shiftKey && e.key.toLowerCase() === 's') {
      if (dlg?.open || ($('editorOverlay') && !$('editorOverlay').hidden)) return;
      const btn = $('manualSave42');
      if (btn) pendingSave = { el: btn, sel: '#manualSave42', at: performance.now() };
    }
  }, true);

  window.addEventListener('focus', () => {
    if (!miniFaded) return;
    miniFaded = false;
    anim($('main'), [{ opacity: 0 }, { opacity: 1 }], 220);
  });

  if (typeof save === 'function') {
    const baseSave = save;
    save = function (...args) {
      const req = pendingSave && performance.now() - pendingSave.at <= 800 ? pendingSave : null;
      if (req) queueMicrotask(() => { if (pendingSave === req) pendingSave = null; });
      const res = baseSave.apply(this, args);
      if (req) {
        const seq = ++saveSeq;
        if (res && typeof res.then === 'function') {
          res.then(ok => {
            if (ok === true && seq === saveSeq) requestAnimationFrame(() => { if (seq === saveSeq) showSaved(req); });
          }, () => {});
        } else if (res === true) {
          requestAnimationFrame(() => { if (seq === saveSeq) showSaved(req); });
        }
      }
      return res;
    };
  }

  let obsFrame = 0;
  function refreshDecorations() {
    obsFrame = 0;
    try { tagWindows(); } catch (err) { console.warn('motion74 win', err); }
    try { decorateTriggers(); } catch (err) { console.warn('motion74 trg', err); }
    if (pendingTab && performance.now() - pendingTab.at < 350) {
      const { dir, barSel, prevIdx, prevPane, ghost } = pendingTab;
      pendingTab = null;
      const bar = document.querySelector(barSel);
      const pane = tabPane(bar);
      const curNow = activeTabIndex(bar);
      if (pane && (pane !== prevPane || (curNow >= 0 && curNow !== prevIdx))) {
        clearGhosts();
        if (ghost) slideOut(ghost, dir);
        slideIn(pane, dir);
      }
    }
  }
  const scheduleDecorations = () => { if (!obsFrame) obsFrame = requestAnimationFrame(refreshDecorations); };
  new MutationObserver(scheduleDecorations).observe(document.body, { childList: true, subtree: true, attributes: true, attributeFilter: ['data-layout40'] });

  const baseRender = render;
  render = function (...args) {
    const pageChanged = lastPage !== null && page !== lastPage;
    const pageGhost = pageChanged && document.documentElement.dataset.vt75 !== 'page'
      ? captureGhost($('main')?.firstElementChild, $('main'))
      : null;
    const runCase = page === 'run' && lastPage === 'run' && snap?.caseId ? currentCase() : null;
    const runGhost = runCase && runCase.id !== snap.caseId
      ? captureGhost($('run73')?.querySelector('.r73-in'), $('run73')?.querySelector('.r73-scroll'), $('run73')?.querySelector('.r73-work'))
      : null;
    const result = baseRender.apply(this, args);
    try {
      if (page !== lastPage) {
        const prevPage = lastPage;
        lastPage = page;
        snap = null;
        if (document.documentElement.dataset.vt75 !== 'page') {
          clearGhosts();
          M.stop($('main'));
          const a = PAGE_ORDER.indexOf(prevPage), b = PAGE_ORDER.indexOf(page);
          const dir = a >= 0 && b >= 0 && b < a ? -1 : 1;
          if (pageGhost) slideOut(pageGhost, dir);
          slideIn($('main')?.firstElementChild, dir);
        }
      }
      if (page === 'run') animateRun(runGhost); else snap = null;
      syncMarks();
      scheduleDecorations();
    } catch (err) {
      console.warn('motion74', err);
    }
    return result;
  };
  scheduleDecorations();
})();
