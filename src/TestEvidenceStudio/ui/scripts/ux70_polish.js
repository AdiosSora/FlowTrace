/* v0.70: Keyboard-first workflow (Linear/Figma/VS Code style), Space+Drag pan,
 * tactile micro-feedback & categorized shortcut guide. Preserves all existing contracts. */
(() => {
  'use strict';

  const qs = (s, r = document) => r.querySelector(s);
  const qsa = (s, r = document) => [...r.querySelectorAll(s)];
  const E = (tag, text, cls) => {
    const e = document.createElement(tag);
    if (text != null) e.textContent = text;
    if (cls) e.className = cls;
    return e;
  };

  const isTyping = el => !!el?.closest?.('input,textarea,select,[contenteditable="true"],[contenteditable=""],.ts-control');
  const isBusy = () =>
    !!document.querySelector('dialog[open]') ||
    ($('editorOverlay') && !$('editorOverlay').hidden);

  /* ---------------------------------------------------------
     1. Unobtrusive HUD (Chord hint + keyboard action confirmation)
     --------------------------------------------------------- */
  let hudRoot = null, hudTimer = null, chordEl = null;
  function ensureHud() {
    if (!hudRoot || !hudRoot.isConnected) {
      hudRoot = E('div', null, '');
      hudRoot.id = 'hud70';
      hudRoot.setAttribute('aria-live', 'polite');
      document.body.append(hudRoot);
    }
    return hudRoot;
  }
  function showHud(text, cls = '', ms = 1150) {
    const root = ensureHud();
    qsa('.hudFeedback70', root).forEach(n => n.remove());
    const chip = E('div', text, `hudChip70 hudFeedback70 ${cls}`.trim());
    root.append(chip);
    clearTimeout(hudTimer);
    hudTimer = setTimeout(() => chip.remove(), ms);
  }
  function showChordHud(show) {
    const root = ensureHud();
    if (chordEl) { chordEl.remove(); chordEl = null; }
    if (!show) return;
    chordEl = E('div', null, 'hudChip70');
    chordEl.innerHTML = '<kbd>G</kbd> 移動: <kbd>H</kbd>ホーム <kbd>A</kbd>定義 <kbd>M</kbd>遷移図 <kbd>F</kbd>業務図 <kbd>D</kbd>設計 <kbd>R</kbd>実施 <kbd>Q</kbd>品質 <kbd>O</kbd>成果物';
    root.append(chordEl);
  }

  /* ---------------------------------------------------------
     2. Categorized Shortcut Cheat-Sheet (? or F1 or Header ?)
     --------------------------------------------------------- */
  function openShortcutSheet() {
    if (typeof modal !== 'function' || document.querySelector('dialog[open]')) return;
    const sections = [
      {
        title: 'グローバル移動（G → キー）',
        rows: [
          ['G H', 'ホーム（進捗）'],
          ['G A', 'システム定義（対象・機能）'],
          ['G M', '画面遷移図'],
          ['G F', '業務遷移図'],
          ['G D', 'シナリオ設計'],
          ['G R', '試験実施'],
          ['G Q', '品質確認'],
          ['G O', '成果物'],
          ['/', '横断検索（Ctrl+K と同じ）'],
          ['Ctrl + S', '保存'],
          ['?', 'このショートカット一覧']
        ]
      },
      {
        title: '試験実施（マウス不要の高速ループ）',
        rows: [
          ['1 / O', 'OK 判定'],
          ['2 / N', 'NG 判定'],
          ['3 / H', '保留 判定'],
          ['J / K', '次 / 前の試験ケースへ'],
          ['] / [', '次 / 前の確認観点へ'],
          ['C / F8', '撮影'],
          ['P / Ctrl+V', 'クリップボードから貼付'],
          ['B', 'DB・表データ登録'],
          ['E', '証跡画像を編集']
        ]
      },
      {
        title: '画面遷移図（Figma / FigJam 操作）',
        rows: [
          ['Space + ドラッグ', 'どこからでもキャンバス移動'],
          ['ホイール', 'カーソル起点ズーム'],
          ['V / E / T', '閲覧 / 編集 / 試験設計モード'],
          ['A', '画面を追加（編集モード時）'],
          ['0', '全体表示フィット'],
          ['+ / -', 'ズームイン / アウト'],
          ['I', '詳細パネル開閉'],
          ['Alt + ドラッグ', '整列吸着を一時解除']
        ]
      },
      {
        title: 'シナリオ設計・共通',
        rows: [
          ['J / K', '操作一覧を上下移動'],
          ['Enter / E', '選択中の操作を編集'],
          ['N', '新しい操作を追加'],
          ['Shift + T', '表で一括編集を開く'],
          ['Alt + ← / →', '履歴の戻る・進む'],
          ['Esc', 'メニュー・ダイアログを閉じる']
        ]
      }
    ];
    const body = `<div class="shortcutGrid70">${sections.map(sec => `
      <section class="shortcutSec70">
        <h3>${sec.title}</h3>
        ${sec.rows.map(([keys, desc]) => `
          <div class="shortcutRow70">
            <span>${desc}</span>
            <span class="shortcutKeys70">${keys.split(' ').map(k => `<kbd>${k}</kbd>`).join('')}</span>
          </div>
        `).join('')}
      </section>
    `).join('')}</div>`;
    modal('キーボードショートカット（手を離さず操作）', body, '', null);
  }

  /* ---------------------------------------------------------
     3. Figma-style Space + Left-Drag Pan on Diagram & ER Canvas
     --------------------------------------------------------- */
  let spaceDown = false;
  let spaceDrag = null;

  function activePanContainer() {
    if (typeof page === 'undefined' || page !== 'assets') return null;
    if (typeof assetTab31 !== 'undefined' && assetTab31 === 'edges') return qs('.diagram31');
    if (typeof assetTab31 !== 'undefined' && assetTab31 === 'db49') return qs('.erCanvas49');
    return null;
  }

  function clearSpacePan() {
    spaceDown = false;
    spaceDrag = null;
    qsa('.spacePanReady70,.spacePanActive70').forEach(el => {
      el.classList.remove('spacePanReady70', 'spacePanActive70');
    });
  }

  window.addEventListener('keydown', e => {
    if (e.code === 'Space' && !e.repeat && !e.ctrlKey && !e.altKey && !e.metaKey && !isTyping(e.target) && !isBusy()) {
      const box = activePanContainer();
      if (box) {
        e.preventDefault();
        spaceDown = true;
        box.classList.add('spacePanReady70');
      }
    }
  }, true);

  window.addEventListener('keyup', e => {
    if (e.code === 'Space') clearSpacePan();
  }, true);
  window.addEventListener('blur', clearSpacePan);

  document.addEventListener('pointerdown', e => {
    if (!spaceDown || e.button !== 0) return;
    const box = activePanContainer();
    if (!box || !box.contains(e.target)) return;
    e.preventDefault();
    e.stopImmediatePropagation();
    spaceDrag = {
      box,
      id: e.pointerId,
      x: e.clientX,
      y: e.clientY,
      sl: box.scrollLeft,
      st: box.scrollTop
    };
    box.classList.add('spacePanActive70');
    try { box.setPointerCapture(e.pointerId); } catch {}
  }, true);

  document.addEventListener('pointermove', e => {
    if (!spaceDrag || e.pointerId !== spaceDrag.id) return;
    e.preventDefault();
    e.stopImmediatePropagation();
    spaceDrag.box.scrollLeft = spaceDrag.sl - (e.clientX - spaceDrag.x);
    spaceDrag.box.scrollTop = spaceDrag.st - (e.clientY - spaceDrag.y);
  }, true);

  const endSpaceDrag = e => {
    if (!spaceDrag || (e.pointerId != null && e.pointerId !== spaceDrag.id)) return;
    spaceDrag.box.classList.remove('spacePanActive70');
    spaceDrag = null;
  };
  document.addEventListener('pointerup', endSpaceDrag, true);
  document.addEventListener('pointercancel', endSpaceDrag, true);

  /* ---------------------------------------------------------
     4. Keyboard-First Navigation & Context Actions
     --------------------------------------------------------- */
  let chordPending = false;
  let chordTimer = null;

  function resetChord() {
    chordPending = false;
    clearTimeout(chordTimer);
    showChordHud(false);
  }

  function gotoPage(p, tab) {
    if (typeof ready17 === 'function' && !ready17()) return;
    if (typeof flush === 'function' && !flush()) return;
    if (typeof setPage === 'function') setPage(p);
    if (p === 'assets' && tab && typeof assetMenu31 === 'function') assetMenu31(tab);
  }

  function triggerPop(btn) {
    if (!btn) return;
    btn.classList.remove('judgePop70');
    void btn.offsetWidth;
    btn.classList.add('judgePop70');
  }

  window.addEventListener('keydown', e => {
    if (e.isComposing || e.keyCode === 229 || e.defaultPrevented) return;
    if (isBusy() || isTyping(e.target)) return;
    if (e.ctrlKey || e.metaKey || e.altKey) return;

    const key = e.key;
    const low = key.toLowerCase();

    // 1) Handle second key of "G" navigation chord
    if (chordPending) {
      e.preventDefault();
      e.stopImmediatePropagation();
      resetChord();
      const routes = {
        h: ['home42', null, 'ホーム'],
        a: ['assets', 'nodes', 'システム定義'],
        m: ['assets', 'edges', '画面遷移図'],
        g: ['assets', 'edges', '画面遷移図'],
        f: ['assets', 'flows', '業務遷移図'],
        d: ['design', null, 'シナリオ設計'],
        r: ['run', null, '試験実施'],
        q: ['summary', null, '品質確認'],
        s: ['summary', null, '品質確認'],
        o: ['io', null, '成果物']
      };
      if (routes[low]) {
        const [p, t, label] = routes[low];
        gotoPage(p, t);
        showHud(`移動 → ${label}`, '', 950);
      }
      return;
    }

    // 2) Universal keys: ? (help), / (quick search), g (start chord)
    if (key === '?' || (e.shiftKey && key === '/')) {
      e.preventDefault();
      e.stopImmediatePropagation();
      openShortcutSheet();
      return;
    }
    if (key === '/' && !e.shiftKey) {
      const searchBtn = $('searchButton41') || $('paletteButton41');
      if (searchBtn) {
        e.preventDefault();
        e.stopImmediatePropagation();
        searchBtn.click();
      }
      return;
    }
    if (low === 'g' && !e.shiftKey) {
      e.preventDefault();
      chordPending = true;
      showChordHud(true);
      clearTimeout(chordTimer);
      chordTimer = setTimeout(resetChord, 1600);
      return;
    }

    if (typeof page === 'undefined') return;

    // 3) Test Execution (run) — High-speed hands-on-keyboard loop
    if (page === 'run') {
      const judgeMap = { '1': 'OK', o: 'OK', '2': 'NG', n: 'NG', '3': '保留', h: '保留' };
      if (!e.shiftKey && judgeMap[low]) {
        const res = judgeMap[low];
        const b = qs(`.executionFlow54 .judge291 button[data-act="judge26"][data-result="${res}"]`);
        if (b && !b.disabled) {
          e.preventDefault();
          e.stopImmediatePropagation();
          b.click();
          requestAnimationFrame(() => {
            const fresh = qs(`.executionFlow54 .judge291 button[data-act="judge26"][data-result="${res}"]`);
            triggerPop(fresh);
          });
          const tone = res === 'OK' ? 'ok70' : res === 'NG' ? 'ng70' : 'hold70';
          showHud(`判定登録：${res}`, tone, 1000);
        }
        return;
      }
      if (!e.shiftKey && (low === 'j' || low === 'k')) {
        const b = qs(`.runFooter39 [data-act="${low === 'j' ? 'next' : 'prev'}"]`) ||
                  qs(`.flow291 [data-act="${low === 'j' ? 'next' : 'prev'}"]`);
        if (b && !b.disabled) {
          e.preventDefault();
          b.click();
          showHud(low === 'j' ? '次の試験へ' : '前の試験へ', '', 750);
        }
        return;
      }
      if (key === '[' || key === ']') {
        const checks = qsa('.executionFlow54 .checks291 button[data-act="check26"]');
        if (checks.length > 1) {
          const cur = checks.findIndex(b => b.getAttribute('aria-pressed') === 'true');
          const next = key === ']' ? Math.min(checks.length - 1, cur + 1) : Math.max(0, cur - 1);
          if (next !== cur && checks[next]) {
            e.preventDefault();
            checks[next].click();
            showHud(`確認観点 ${next + 1} / ${checks.length}`, '', 750);
          }
        }
        return;
      }
      if (!e.shiftKey && low === 'p') {
        const b = qs('.executionFlow54 .actions291 [data-act="paste26"]');
        if (b) { e.preventDefault(); b.click(); }
        return;
      }
      if (!e.shiftKey && low === 'c') {
        const b = qs('.executionFlow54 .actions291 [data-act="capture26"]');
        if (b) { e.preventDefault(); b.click(); }
        return;
      }
      if (!e.shiftKey && low === 'b') {
        const b = qs('.executionFlow54 .actions291 [data-act="data26"]');
        if (b) { e.preventDefault(); b.click(); }
        return;
      }
      if (!e.shiftKey && low === 'e') {
        const thumb = qs('.executionFlow54 .shots291 button[data-act="editShot"]');
        if (thumb) { e.preventDefault(); thumb.click(); }
        return;
      }
    }

    // 4) Screen Transition Diagram (assets / edges) — Figma/FigJam shortcuts
    if (page === 'assets' && typeof assetTab31 !== 'undefined' && assetTab31 === 'edges' && !$('assetForm312')?.querySelector('button[type=submit]')) {
      const modeMap = { v: ['view', '閲覧モード'], e: ['edit', '編集モード'], t: ['test', '試験設計モード'] };
      if (!e.shiftKey && modeMap[low]) {
        const [m, label] = modeMap[low];
        const b = qs(`.graphModes53 button[data-mode53="${m}"]`);
        if (b) {
          e.preventDefault();
          b.click();
          showHud(label, '', 850);
        }
        return;
      }
      if (!e.shiftKey && low === 'a') {
        const addBtn = $('addScreen49');
        if (addBtn && getComputedStyle(addBtn).display !== 'none') {
          e.preventDefault();
          addBtn.click();
        }
        return;
      }
      if (key === '0' || (e.shiftKey && key === '!')) {
        const fit = qs('.floatingTools54 [data-zoom32="fit"]');
        if (fit) { e.preventDefault(); fit.click(); showHud('全体表示', '', 700); }
        return;
      }
      if (key === '+' || key === '=' || key === '-') {
        const z = qs(`.floatingTools54 [data-zoom32="${key === '-' ? 'out' : 'in'}"]`);
        if (z) { e.preventDefault(); z.click(); }
        return;
      }
      if (!e.shiftKey && low === 'i') {
        const tog = qs('.floatingTools54 .toggle44');
        if (tog) { e.preventDefault(); tog.click(); }
        return;
      }
    }

    // 5) Scenario Design (design) — Linear-style list keyboard control
    if (page === 'design') {
      if (!e.shiftKey && (low === 'j' || low === 'k')) {
        const items = qsa('.designList54 .designPick54');
        if (items.length) {
          const cur = items.findIndex(b => b.getAttribute('aria-pressed') === 'true');
          const next = low === 'j'
            ? (cur < 0 ? 0 : Math.min(items.length - 1, cur + 1))
            : (cur < 0 ? 0 : Math.max(0, cur - 1));
          if (items[next]) {
            e.preventDefault();
            items[next].click();
            items[next].scrollIntoView({ block: 'nearest' });
          }
        }
        return;
      }
      if ((!e.shiftKey && low === 'e') || (key === 'Enter' && !e.target.closest('button,summary'))) {
        const edit = qs('.designDetail54 [data-act="flowEdit30"]');
        if (edit) { e.preventDefault(); edit.click(); }
        return;
      }
      if (!e.shiftKey && low === 'n') {
        const add = qs('.designListHead54 [data-act="addAction30"]');
        if (add) { e.preventDefault(); add.click(); }
        return;
      }
      if (e.shiftKey && low === 't') {
        const tbl = $('tableButton41');
        if (tbl) { e.preventDefault(); tbl.click(); }
        return;
      }
    }
  }, true);

  /* ---------------------------------------------------------
     5. Tactile Pop on Mouse Click of Verdict Buttons
     --------------------------------------------------------- */
  document.addEventListener('click', e => {
    const b = e.target.closest('.judge291 button[data-act="judge26"]');
    if (b && !b.disabled) {
      const res = b.dataset.result;
      requestAnimationFrame(() => {
        const fresh = qs(`.judge291 button[data-act="judge26"][data-result="${res}"]`);
        triggerPop(fresh);
      });
    }
  }, true);

  /* ---------------------------------------------------------
     6. Subtle Keycap Hints & Header "?" Trigger
     --------------------------------------------------------- */
  function attachKeyHints() {
    // Add compact "?" button inside header help menu or next to settings for instant discovery
    const helpBody = qs('.globalMenu45 .menuBody44');
    if (helpBody && !$('shortcutMenuBtn70')) {
      const b = E('button', 'ショートカット一覧 (?)', 'small');
      b.id = 'shortcutMenuBtn70';
      b.type = 'button';
      b.onclick = () => openShortcutSheet();
      helpBody.append(b);
    }

    // Add subtle keycaps on Run verdict buttons (1/2/3)
    if (typeof page !== 'undefined' && page === 'run') {
      const map = { OK: '1', NG: '2', '保留': '3' };
      for (const b of qsa('.executionFlow54 .judge291 button[data-act="judge26"]')) {
        if (b.querySelector('.kbd70')) continue;
        const k = map[b.dataset.result];
        if (k) b.append(E('kbd', k, 'kbd70'));
      }
    }

    // Add helpful tooltips on diagram mode buttons
    if (typeof page !== 'undefined' && page === 'assets' && typeof assetTab31 !== 'undefined' && assetTab31 === 'edges') {
      const tips = { view: '閲覧モード (V) ／ Space+ドラッグで移動', edit: '編集モード (E) ／ Space+ドラッグで移動', test: '試験設計モード (T)' };
      for (const b of qsa('.graphModes53 button[data-mode53]')) {
        const t = tips[b.dataset.mode53];
        if (t && b.title !== t) b.title = t;
      }
    }
  }

  let pending = false;
  function schedule() {
    if (pending) return;
    pending = true;
    requestAnimationFrame(() => {
      pending = false;
      attachKeyHints();
    });
  }

  if (typeof render === 'function') {
    const baseRender = render;
    render = function (...a) {
      const r = baseRender(...a);
      schedule();
      return r;
    };
  }
  if (typeof assetMenu31 === 'function') {
    const baseMenu = assetMenu31;
    assetMenu31 = function (...a) {
      const r = baseMenu(...a);
      schedule();
      return r;
    };
  }
  new MutationObserver(schedule).observe(document.body, { childList: true, subtree: true });
  schedule();

  window.ux70 = { openShortcutSheet, showHud };
})();
