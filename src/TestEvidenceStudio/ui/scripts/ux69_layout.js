/* v0.69: User-flow driven UI/UX button rationalization & layout cleanup.
 * Preserves all existing domain commands, IDs, data-act attributes, keyboard shortcuts and test contracts. */
(() => {
  'use strict';

  const qs = (s, r = document) => r.querySelector(s);
  const E = (tag, text, cls) => {
    const e = document.createElement(tag);
    if (text != null) e.textContent = text;
    if (cls) e.className = cls;
    return e;
  };

  /* ---------------------------------------------------------
     1. Global Header: Home-link unification & 2-cluster order
     --------------------------------------------------------- */
  function organizeHeader() {
    const ws = $('workspaceName54');
    if (ws && !ws.dataset.home69) {
      ws.dataset.home69 = '1';
      ws.classList.add('homeLink69');
      ws.setAttribute('role', 'button');
      ws.setAttribute('tabindex', '0');
      const goHome = () => {
        if (typeof flush === 'function' && !flush()) return;
        if (typeof setPage === 'function') setPage('home42');
      };
      ws.addEventListener('click', goHome);
      ws.addEventListener('keydown', e => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          goHome();
        }
      });
    }
    if (ws) {
      const name = (ws.textContent || '').trim();
      const tip = name ? `${name}（クリックでホームへ）` : 'ホームへ戻る';
      if (ws.title !== tip) ws.title = tip;
    }

    const row = qs('.top > .row');
    if (!row) return;

    const saveLabel = $('saveLabel');
    const saveBtn = $('manualSave42');
    const guideBtn = qs('[data-act="home25"]', row);
    const search = $('paletteButton41') || $('searchButton41');
    const basket = $('basketButton42');
    const help = qs('.globalMenu45', row);
    const settings = $('settings');

    if (basket) {
      const m = (basket.textContent || '').match(/\d+/);
      const cnt = m ? m[0] : '0';
      if (basket.dataset.count69 !== cnt) basket.dataset.count69 = cnt;
    }

    let divider = qs('.headerDivider69', row);
    if (!divider && (search || basket) && (help || settings)) {
      divider = E('span', null, 'headerDivider69');
      divider.setAttribute('aria-hidden', 'true');
    }

    const desired = [saveLabel, saveBtn, guideBtn, basket, search, divider, help, settings].filter(el => el && el.parentElement === row);
    const children = [...row.children];
    let needsReorder = false;
    let lastIdx = -1;
    for (const el of desired) {
      const idx = children.indexOf(el);
      if (idx === -1 || idx < lastIdx) {
        needsReorder = true;
        break;
      }
      lastIdx = idx;
    }
    if (needsReorder) {
      for (const el of desired) row.append(el);
    }
  }

  /* ---------------------------------------------------------
     2. Sub-bar: Quiet environment label & clear Save tooltip
     --------------------------------------------------------- */
  function organizeSubBar() {
    const sub = $('sub');
    if (!sub) return;
    const saveBtn = $('manualSave42');
    if (saveBtn && saveBtn.title !== '保存 (Ctrl+S)') {
      saveBtn.title = '保存 (Ctrl+S)';
    }
    const env = qs('.row > span.muted.mobilehide', sub);
    if (env && !env.classList.contains('subEnv69')) {
      env.classList.add('subEnv69');
    }
  }

  /* ---------------------------------------------------------
     3. System Definition: Unwrap 1-item .menu53 & break tabs
     --------------------------------------------------------- */
  function organizeDefinition() {
    // Unwrap non-destructive single-item menus so users don't pay 2 clicks for 1 button
    for (const menu of document.querySelectorAll('details.menu53')) {
      if (
        menu.classList.contains('graphUtility53') ||
        menu.classList.contains('evidenceMenu53') ||
        menu.classList.contains('designMenu53')
      ) continue;
      const body = menu.querySelector('.menuBody53');
      if (!body) continue;
      const children = [...body.children];
      if (children.length === 1 && children[0].tagName === 'BUTTON') {
        const b = children[0];
        b.classList.add('unwrappedBtn69');
        menu.replaceWith(b);
      }
    }

    // Visually separate secondary asset tabs ("add" / "exchange") in side nav
    const nav = $('assetNav312');
    if (nav) {
      const firstSecondary = qs('[data-tab="add"]', nav);
      if (firstSecondary && !firstSecondary.classList.contains('assetGroupBreak69')) {
        firstSecondary.classList.add('assetGroupBreak69');
      }
    }
  }

  /* ---------------------------------------------------------
     4. Screen Transition Diagram: Re-measure safe area on mode change
     --------------------------------------------------------- */
  function organizeDiagram() {
    if (typeof page === 'undefined' || page !== 'assets' || typeof assetTab31 === 'undefined' || assetTab31 !== 'edges') return;
    const canvas = qs('.diagramCanvas32');
    const modes = qs('.graphModes53', canvas || document);
    if (!canvas || !modes || modes.dataset.wired69) return;
    modes.dataset.wired69 = '1';
    modes.addEventListener('click', e => {
      if (!e.target.closest('button')) return;
      requestAnimationFrame(() => {
        canvas._adjust57?.();
      });
    });
  }

  /* ---------------------------------------------------------
     5. Scenario Design: Header ordering & detail action polish
     --------------------------------------------------------- */
  function organizeDesign() {
    if (typeof page === 'undefined' || page !== 'design') return;
    const headRow = qs('.flow30 > .head > .row');
    if (headRow) {
      const fromDef = qs('.source52', headRow);
      const tableBtn = $('tableButton41');
      const moreMenu = qs('.designMenu53', headRow);
      const startBtn = qs('[data-act="startFlow30"]', headRow);

      let divider = qs('.headerDivider69', headRow);
      if (!divider && startBtn && (fromDef || tableBtn || moreMenu)) {
        divider = E('span', null, 'headerDivider69');
        divider.setAttribute('aria-hidden', 'true');
      }

      const desired = [fromDef, tableBtn, moreMenu, divider, startBtn].filter(Boolean);
      const children = [...headRow.children];
      let needsReorder = false;
      let lastIdx = -1;
      for (const el of desired) {
        const idx = children.indexOf(el);
        if (idx === -1 || idx < lastIdx) {
          needsReorder = true;
          break;
        }
        lastIdx = idx;
      }
      if (needsReorder) {
        for (const el of desired) headRow.append(el);
      }
    }

    const detail = qs('.designDetail54');
    if (detail) {
      const up = qs('[data-act="moveOrder"][data-dir="-1"]', detail);
      const down = qs('[data-act="moveOrder"][data-dir="1"]', detail);
      if (up && down && !up.parentElement.classList.contains('designOrderGroup69')) {
        const grp = E('div', null, 'designOrderGroup69');
        grp.setAttribute('role', 'group');
        grp.setAttribute('aria-label', '操作順の移動');
        up.before(grp);
        grp.append(up, down);
      }
    }
  }

  /* ---------------------------------------------------------
     6. Test Execution (Run): Clear Paste hint
     --------------------------------------------------------- */
  function organizeRun() {
    if (typeof page === 'undefined' || page !== 'run') return;
    const paste = qs('.executionFlow54 .actions291 [data-act="paste26"]');
    if (paste && paste.title !== 'クリップボードから貼り付け (Ctrl+V)') {
      paste.title = 'クリップボードから貼り付け (Ctrl+V)';
    }
  }

  /* ---------------------------------------------------------
     7. Common Settings (other): 3-Group Classification
     --------------------------------------------------------- */
  function organizeSettingsPage() {
    if (typeof page === 'undefined' || page !== 'other') return;
    const panel = qs('#main section.panel');
    if (!panel || panel.dataset.grouped69) return;
    // Wait until ux43.js has injected #prefs43 so grouping is complete in one pass
    if (!$('prefs43')) return;

    const contexts = [...panel.querySelectorAll(':scope > .context')];
    if (contexts.length < 2) return;
    panel.dataset.grouped69 = '1';

    const gDisplay = E('section', null, 'settingsGroup69');
    gDisplay.append(E('h2', '表示・操作設定（この端末）'));

    const gProject = E('section', null, 'settingsGroup69');
    gProject.append(E('h2', 'プロジェクト管理・サポート'));

    const gDanger = E('section', null, 'settingsGroup69 dangerGroup69');
    gDanger.append(E('h2', 'データ管理・初期化（注意）'));

    const notes = [];
    for (const ctx of contexts) {
      if (ctx.classList.contains('settingsAppearance66') || ctx.querySelector('#prefs43')) {
        gDisplay.append(ctx);
      } else if (ctx.querySelector('[data-act="reset"], [data-act="newBlank"], [data-act="nativePrevious"]')) {
        gDanger.append(ctx);
      } else if (ctx.querySelector('button')) {
        gProject.append(ctx);
      } else {
        ctx.classList.add('settingsNote69');
        notes.push(ctx);
      }
    }

    const h1 = panel.querySelector('h1');
    const sections = [gDisplay, gProject, gDanger].filter(g => g.children.length > 1);
    if (h1) {
      h1.after(...sections, ...notes);
    } else {
      panel.append(...sections, ...notes);
    }
  }

  /* ---------------------------------------------------------
     Lifecycle Hooks (idempotent, batched per animation frame)
     --------------------------------------------------------- */
  let pending = false;
  function apply() {
    pending = false;
    organizeHeader();
    organizeSubBar();
    organizeDefinition();
    organizeDiagram();
    organizeDesign();
    organizeRun();
    organizeSettingsPage();
    if (typeof measure34 === 'function') measure34();
  }
  function schedule() {
    if (pending) return;
    pending = true;
    requestAnimationFrame(apply);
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
})();
