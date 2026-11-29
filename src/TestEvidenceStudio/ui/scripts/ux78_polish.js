(() => {
  'use strict';
  const tasks = [];
  let queued = false;
  const runAll = () => {
    queued = false;
    tasks.forEach(task => {
      try { task(); } catch (err) { console.warn('ux78', err); }
    });
  };
  const queue = () => {
    if (queued) return;
    queued = true;
    requestAnimationFrame(runAll);
  };
  const add = task => {
    tasks.push(task);
    try { task(); } catch (err) { console.warn('ux78', err); }
  };
  new MutationObserver(queue).observe(document.body, { childList: true, subtree: true });

  const METRIC_KIND = { '未設計': 'design', 'NG': 'ng', '証跡不足': 'setup', '設定不足': 'setup' };
  add(() => {
    document.querySelectorAll('.homeMetric53').forEach(button => {
      const label = (button.querySelector('small')?.textContent || '').trim();
      const count = parseInt(button.querySelector('strong')?.textContent || '0', 10) || 0;
      button.querySelector('small')?.style.setProperty('font-size', '15px', 'important');
      button.dataset.kind78 = METRIC_KIND[label] || 'other';
      button.dataset.state78 = count > 0 ? 'on' : 'zero';
    });
  });

  const withoutDialog = (open, name) => {
    const real = modal;
    let submit = null;
    modal = (title, body, ok, handler) => { submit = handler; };
    try { open(); } finally { modal = real; }
    if (submit) submit({ get: () => name });
  };

  const treeTarget = button => {
    const tip = button.dataset.tooltip64 || '';
    const group = /^グループ：(.*)（\d+対象）$/.exec(tip);
    if (group) return { kind: 'group', name: group[1] };
    let row = button;
    while (row && !(row.classList.contains('treeGroup53'))) row = row.previousElementSibling;
    const owner = row?.querySelector('.treeEntry53')?.dataset.tooltip64 || '';
    const parent = /^グループ：(.*)（\d+対象）$/.exec(owner);
    const at = tip.indexOf(' / ');
    if (!parent || at < 0) return null;
    return { kind: 'screen', group: parent[1], type: tip.slice(0, at), name: tip.slice(at + 3) };
  };

  const applyRename = (target, name) => {
    if (target.kind === 'group') withoutDialog(() => ux48.renameGroup(target.name), name);
    else withoutDialog(() => ux48.renameCurrentScreen({ group: target.group, target: target.name, type: target.type }), name);
  };

  let editing = null;
  const sameTarget = (a, b) => !!a && !!b && a.kind === b.kind && a.name === b.name && a.group === b.group && a.type === b.type;
  const findButton = target => [...document.querySelectorAll('.definitionTree53 .treeEntry53, .definitionTree53 .treeScreen53')]
    .find(b => sameTarget(target, treeTarget(b)));

  const startRename = (button, value) => {
    const target = treeTarget(button);
    if (!target || button.parentElement.querySelector('.treeRename78')) return;
    if (window.systems80ui?.canEdit() === false) return;
    const input = document.createElement('input');
    input.type = 'text';
    input.className = 'treeRename78';
    input.value = value ?? target.name;
    input.maxLength = 200;
    input.setAttribute('aria-label', '名称を変更（Enter で確定、Esc で取り消し）');
    editing = { target, input };
    button.style.display = 'none';
    button.after(input);
    let done = false;
    const finish = commit => {
      if (done) return;
      done = true;
      editing = null;
      const name = input.value.trim();
      input.remove();
      button.style.display = '';
      if (commit && name && name !== target.name) applyRename(target, name);
      else button.focus({ preventScroll: true });
    };
    input.addEventListener('keydown', e => {
      e.stopPropagation();
      if (e.isComposing) return;
      if (e.key === 'Enter') { e.preventDefault(); finish(true); }
      else if (e.key === 'Escape') { e.preventDefault(); finish(false); }
    });
    input.addEventListener('blur', () => { if (input.isConnected) finish(false); });
    input.focus();
    input.select();
  };

  add(() => {
    if (!editing || editing.input.isConnected) return;
    const button = findButton(editing.target);
    const value = editing.input.value;
    if (button) startRename(button, value);
    else editing = null;
  });
  const treeButton = node => node?.closest?.('.definitionTree53 .treeEntry53, .definitionTree53 .treeScreen53');
  let lastTarget = null;
  let lastAt = 0;
  document.addEventListener('click', e => {
    const hit = treeButton(e.target);
    if (!hit) return;
    lastTarget = treeTarget(hit);
    lastAt = performance.now();
  }, true);
  document.addEventListener('dblclick', e => {
    const hit = treeButton(e.target);
    const target = hit?.isConnected ? treeTarget(hit) : (performance.now() - lastAt < 700 ? lastTarget : null);
    if (!target) return;
    const button = hit?.isConnected ? hit : findButton(target);
    if (button) { e.preventDefault(); startRename(button); return; }
    if (target.kind === 'group') { const pending = document.createElement('input'); pending.value = target.name; editing = { target, input: pending }; queue(); }
  }, true);
  document.addEventListener('keydown', e => {
    if (e.key !== 'F2') return;
    const button = treeButton(document.activeElement);
    if (button) { e.preventDefault(); startRename(button); }
  });
  const NODE_KIND = { '画面': 'screen', '帳票': 'screen', 'DB': 'db', 'テーブル': 'db', 'バッチ': 'batch', 'API': 'ext' };
  const NODE_ICON = {
    screen: '<rect x="2" y="3" width="20" height="14" rx="2"/><path d="M8 21h8M12 17v4"/>',
    db: '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5v14a9 3 0 0 0 18 0V5M3 12a9 3 0 0 0 18 0"/>',
    batch: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    ext: '<path d="M12 22v-5M9 8V2M15 8V2M18 8v5a6 6 0 0 1-12 0V8z"/>',
    other: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/>'
  };
  const SVG_NS = 'http://www.w3.org/2000/svg';
  add(() => {
    document.querySelectorAll('.diagram31 g[data-screen40]').forEach(node => {
      if (node.dataset.kind78 || node.closest('.ft-slide-ghost')) return;
      let type = '';
      try { type = JSON.parse(node.dataset.screen40)[2] || ''; } catch (err) { type = ''; }
      const chip = node.querySelector(':scope > rect:nth-of-type(2)');
      const label = chip?.nextElementSibling;
      if (!chip || label?.tagName !== 'text') return;
      const kind = NODE_KIND[type] || 'other';
      node.dataset.kind78 = kind;
      chip.classList.add('nodeChip78');
      label.classList.add('nodeChipText78');
      const x = parseFloat(chip.getAttribute('x'));
      const y = parseFloat(chip.getAttribute('y'));
      chip.setAttribute('width', String(Math.ceil(label.textContent.length * 11 + 34)));
      chip.setAttribute('height', '20');
      chip.setAttribute('y', String(y - 1));
      label.setAttribute('x', String(x + 26));
      label.setAttribute('y', String(y + 12));
      const icon = document.createElementNS(SVG_NS, 'svg');
      icon.setAttribute('class', 'nodeIcon78');
      icon.setAttribute('viewBox', '0 0 24 24');
      icon.setAttribute('x', String(x + 5));
      icon.setAttribute('y', String(y));
      icon.setAttribute('width', '18');
      icon.setAttribute('height', '18');
      icon.setAttribute('aria-hidden', 'true');
      icon.innerHTML = NODE_ICON[kind];
      chip.after(icon);
    });
  });
  const PAN_SKIP = 'button,a,input,select,textarea,summary,label,[draggable="true"],[contenteditable="true"],.screenVisit40,.laneStep31,.flow75Map,.flow75Bar,.flowTools44';
  let pan = null;
  document.addEventListener('pointerdown', e => {
    if (e.button !== 0 || e.pointerType === 'touch') return;
    const scroll = e.target.closest?.('.laneScroll31');
    if (!scroll || e.target.closest(PAN_SKIP) || scroll.scrollWidth <= scroll.clientWidth) return;
    if (e.offsetX >= scroll.clientWidth) return;
    pan = { scroll, x: e.clientX, left: scroll.scrollLeft, moved: false };
  }, true);
  document.addEventListener('pointermove', e => {
    if (!pan) return;
    const dx = e.clientX - pan.x;
    if (!pan.moved && Math.abs(dx) < 4) return;
    pan.moved = true;
    pan.scroll.classList.add('panning78');
    pan.scroll.scrollLeft = pan.left - dx;
    e.preventDefault();
  }, true);
  const endPan = () => {
    if (pan) pan.scroll.classList.remove('panning78');
    pan = null;
  };
  document.addEventListener('pointerup', endPan, true);
  document.addEventListener('pointercancel', endPan, true);
  add(() => {
    document.querySelectorAll('.laneScroll31').forEach(scroll => scroll.classList.add('pannable78'));
  });
  const BARS = [
    { key: 'edges', sel: '.floatingTools54', fold: '.foldTools57', label: '図の操作バー' },
    { key: 'flows', sel: '.flowTools44', fold: null, label: 'フローの操作バー' }
  ];
  const barClosed = { edges: false, flows: false };
  const isFold = (button, bar) => bar.fold ? button.matches(bar.fold) : (button.textContent || '').trim() === '収納';
  const isReduced = () => matchMedia('(prefers-reduced-motion: reduce)').matches || document.documentElement.dataset.motion58 === 'off' || (window.motion58 && !window.motion58.enabled('micro'));
  const barBoxSize = el => {
    const r = el.getBoundingClientRect();
    const cs = getComputedStyle(el);
    if (cs.boxSizing === 'border-box') return { w: r.width, h: r.height };
    const px = parseFloat(cs.paddingLeft) + parseFloat(cs.paddingRight) + parseFloat(cs.borderLeftWidth) + parseFloat(cs.borderRightWidth);
    const py = parseFloat(cs.paddingTop) + parseFloat(cs.paddingBottom) + parseFloat(cs.borderTopWidth) + parseFloat(cs.borderBottomWidth);
    return { w: Math.max(0, r.width - px), h: Math.max(0, r.height - py) };
  };
  const clearBarAnim = root => {
    const cur = root._ftAcc78;
    if (!cur) return;
    root._ftAcc78 = null;
    cur.anim?.cancel();
    cur.itemAnims?.forEach(a => a.cancel());
    root.style.removeProperty('overflow');
  };
  const barItems = (bar, root, toggle) => {
    const collapsible = [];
    const alwaysHidden = [];
    [...root.children].forEach(child => {
      if (child === toggle) return;
      const fold = child.tagName === 'BUTTON' && isFold(child, bar);
      if (fold || child.classList.contains('restoreTools57') || child.classList.contains('restoreFlow57')) alwaysHidden.push(child);
      else collapsible.push(child);
    });
    return { collapsible, alwaysHidden };
  };
  const setBarPin = (root, pinned) => {
    if (pinned) {
      if (!root.dataset.left78) {
        const parent = root.offsetParent || root.parentElement;
        root.dataset.left78 = String(Math.round(root.getBoundingClientRect().left - parent.getBoundingClientRect().left));
      }
      root.style.setProperty('left', root.dataset.left78 + 'px', 'important');
      root.style.setProperty('right', 'auto', 'important');
      root.style.setProperty('margin-left', '0', 'important');
      root.style.setProperty('transform', 'none', 'important');
    } else if (root.dataset.left78) {
      ['left', 'right', 'margin-left', 'transform'].forEach(p => root.style.removeProperty(p));
      delete root.dataset.left78;
    }
  };
  const setBar = (bar, root) => {
    if (root.closest('.ft-slide-ghost')) return;
    const toggle = root.querySelector(':scope > .barToggle78') || (() => {
      const b = document.createElement('button');
      b.type = 'button';
      b.className = 'barToggle78';
      b.addEventListener('click', e => {
        e.stopPropagation();
        barClosed[bar.key] = !barClosed[bar.key];
        queue();
      });
      return b;
    })();
    if (root.firstElementChild !== toggle) root.prepend(toggle);
    const closed = barClosed[bar.key];
    const prevClosed = root.dataset.closed78;
    root.classList.add('ft-acc-bar');
    root.classList.toggle('ft-acc-open', !closed);
    if (!toggle.querySelector('.ft-bar-chev')) {
      toggle.innerHTML = '<svg class="ft-bar-chev" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 15l6-6 6 6"/></svg>';
    }
    if (toggle.dataset.state78 !== String(closed)) {
      toggle.dataset.state78 = String(closed);
      toggle.setAttribute('aria-expanded', String(!closed));
      toggle.setAttribute('aria-label', closed ? bar.label + 'を開く' : bar.label + 'を畳む');
      toggle.dataset.tooltip64 = closed ? bar.label + 'を開く' : bar.label + 'を畳む';
    }
    shrinkButton(toggle);
    toggle.style.setProperty('padding', '0 8px', 'important');
    const { collapsible, alwaysHidden } = barItems(bar, root, toggle);
    alwaysHidden.forEach(child => child.style.setProperty('display', 'none', 'important'));

    if (prevClosed === String(closed) && root._ftAcc78) return;
    collapsible.forEach(child => { child.inert = false; });

    const transitioning = (prevClosed === 'false' && closed) || (prevClosed === 'true' && !closed);
    if (!transitioning || isReduced() || !root.animate) {
      clearBarAnim(root);
      setBarPin(root, closed);
      root.dataset.closed78 = String(closed);
      collapsible.forEach(child => {
        child.style.setProperty('display', closed ? 'none' : '', closed ? 'important' : '');
        if (closed) return;
        const buttons = child.tagName === 'BUTTON' ? [child] : [...child.querySelectorAll('button, summary')];
        buttons.forEach(shrinkButton);
      });
      return;
    }

    const from = barBoxSize(root);
    clearBarAnim(root);
    if (!from.h || !from.w) {
      setBarPin(root, closed);
      root.dataset.closed78 = String(closed);
      collapsible.forEach(child => {
        child.style.setProperty('display', closed ? 'none' : '', closed ? 'important' : '');
        if (closed) return;
        const buttons = child.tagName === 'BUTTON' ? [child] : [...child.querySelectorAll('button, summary')];
        buttons.forEach(shrinkButton);
      });
      return;
    }

    if (closed) {
      setBarPin(root, true);
      root.dataset.closed78 = 'true';
      collapsible.forEach(child => child.style.setProperty('display', 'none', 'important'));
      const to = barBoxSize(root);
      collapsible.forEach(child => child.style.setProperty('display', '', ''));
      collapsible.forEach(child => { child.inert = true; });
      root.style.setProperty('overflow', 'hidden', 'important');
      const anim = root.animate(
        [{ height: from.h + 'px', width: from.w + 'px' }, { height: to.h + 'px', width: to.w + 'px' }],
        { duration: 220, easing: 'cubic-bezier(.2,.8,.2,1)', fill: 'forwards' }
      );
      const itemAnims = collapsible.map(item =>
        item.animate?.(
          [{ opacity: 1, transform: 'none' }, { opacity: 0, transform: 'translateY(6px)' }],
          { duration: 160, easing: 'cubic-bezier(.2,.8,.2,1)', fill: 'forwards' }
        )
      ).filter(Boolean);
      const state = { closing: true, anim, itemAnims };
      root._ftAcc78 = state;
      const done = () => {
        if (root._ftAcc78 !== state) return;
        root._ftAcc78 = null;
        anim.cancel();
        itemAnims.forEach(a => a.cancel());
        root.style.removeProperty('overflow');
        collapsible.forEach(child => child.style.setProperty('display', 'none', 'important'));
        collapsible.forEach(child => { child.inert = false; });
      };
      anim.finished.then(done, done);
      return;
    }

    const pinLeft = root.dataset.left78;
    setBarPin(root, false);
    root.dataset.closed78 = 'false';
    collapsible.forEach(child => {
      child.style.setProperty('display', '', '');
      const buttons = child.tagName === 'BUTTON' ? [child] : [...child.querySelectorAll('button, summary')];
      buttons.forEach(shrinkButton);
    });
    const to = barBoxSize(root);
    if (pinLeft) {
      root.dataset.left78 = pinLeft;
      setBarPin(root, true);
    }
    root.style.setProperty('overflow', 'hidden', 'important');
    const anim = root.animate(
      [{ height: from.h + 'px', width: from.w + 'px' }, { height: to.h + 'px', width: to.w + 'px' }],
      { duration: 220, easing: 'cubic-bezier(.2,.8,.2,1)', fill: 'none' }
    );
    const itemAnims = collapsible.map((item, idx) =>
      item.animate?.(
        [{ opacity: 0, transform: 'translateY(6px)' }, { opacity: 1, transform: 'none' }],
        { duration: 160, delay: 40 + Math.min(idx, 8) * 30, easing: 'cubic-bezier(.2,.8,.2,1)', fill: 'backwards' }
      )
    ).filter(Boolean);
    const state = { closing: false, anim, itemAnims };
    root._ftAcc78 = state;
    const done = () => {
      if (root._ftAcc78 !== state) return;
      root._ftAcc78 = null;
      root.style.removeProperty('overflow');
      setBarPin(root, false);
    };
    anim.finished.then(done, done);
  };
  const shrinkButton = button => {
    if (!button.dataset.h78) {
      const h = button.offsetHeight;
      if (!h) return;
      button.dataset.h78 = String(h);
    }
    const h = Math.round(parseFloat(button.dataset.h78) * 0.8);
    button.style.setProperty('height', h + 'px', 'important');
    button.style.setProperty('min-height', h + 'px', 'important');
    if (button.dataset.h78 >= 36 && button.querySelector('svg')) button.style.setProperty('padding-top', '1px', 'important'), button.style.setProperty('padding-bottom', '1px', 'important');
  };
  add(() => {
    BARS.forEach(bar => document.querySelectorAll(bar.sel).forEach(root => setBar(bar, root)));
  });
  const closeDialog = () => { dlg.dataset.dirty78 = ''; dlg.close(); };
  let discardReturn = null;
  const discardBox = () => dlg.querySelector('form .discard78');
  const dismissDiscard = () => {
    const box = discardBox();
    if (!box) return;
    [...box.parentElement.children].forEach(child => { if (child !== box) child.inert = false; });
    [...dlg.children].forEach(child => { if (child !== box.parentElement) child.inert = false; });
    box.remove();
    const back = discardReturn?.isConnected ? discardReturn : dlg.querySelector('form input, form select, form textarea, form button');
    discardReturn = null;
    back?.focus();
  };
  const askDiscard = () => {
    const form = dlg.querySelector('form');
    if (!form || discardBox()) return;
    discardReturn = dlg.contains(document.activeElement) ? document.activeElement : null;
    const box = document.createElement('div');
    box.className = 'discard78';
    box.setAttribute('role', 'alertdialog');
    box.setAttribute('aria-modal', 'true');
    box.setAttribute('aria-labelledby', 'discardText78');
    box.innerHTML = '<span id="discardText78">入力した内容を破棄して閉じますか？</span><button type="button" class="discardKeep78">編集に戻る</button><button type="button" class="discardGo78">破棄して閉じる</button>';
    box.querySelector('.discardKeep78').addEventListener('click', e => { e.stopPropagation(); dismissDiscard(); });
    box.querySelector('.discardGo78').addEventListener('click', e => { e.stopPropagation(); closeDialog(); });
    box.addEventListener('keydown', e => {
      if (e.key !== 'Tab') return;
      const items = [...box.querySelectorAll('button')];
      const at = items.indexOf(document.activeElement);
      const next = items[(at + (e.shiftKey ? items.length - 1 : 1)) % items.length];
      e.preventDefault();
      next.focus();
    });
    [...form.children].forEach(child => { child.inert = true; });
    [...dlg.children].forEach(child => { if (child !== form) child.inert = true; });
    form.append(box);
    box.querySelector('.discardKeep78').focus();
  };
  const arrangeDialog = () => {
    const form = dlg.querySelector('form');
    const foot = form?.querySelector('.foot');
    if (!form || !foot) return;
    dlg.dataset.dirty78 = '';
    form.classList.add('zForm78');
    [...foot.querySelectorAll('button')].forEach(button => {
      const label = (button.textContent || '').trim();
      const cancel = button.dataset.act === 'close';
      const primary = button.type === 'submit' || button.classList.contains('primary');
      const danger = !cancel && !primary && (/削除/.test(label) || button.classList.contains('danger'));
      button.dataset.role78 = primary ? 'ok' : cancel ? 'cancel' : danger ? 'delete' : 'other';
    });
  };
  if (typeof modal === 'function') {
    const base = modal;
    modal = function (...args) {
      base.apply(this, args);
      arrangeDialog();
    };
  }
  dlg.addEventListener('input', () => { dlg.dataset.dirty78 = '1'; }, true);
  dlg.addEventListener('change', () => { dlg.dataset.dirty78 = '1'; }, true);
  dlg.addEventListener('cancel', e => {
    if (discardBox()) {
      e.preventDefault();
      dismissDiscard();
      return;
    }
    if (dlg.dataset.dirty78 !== '1' || dlg.querySelector('#discard41')) return;
    e.preventDefault();
    askDiscard();
  });
  dlg.addEventListener('click', e => {
    const close = e.target.closest?.('[data-act="close"]');
    if (!close || dlg.dataset.dirty78 !== '1' || close.closest('.discard78') || dlg.querySelector('#discard41')) return;
    e.stopPropagation();
    e.preventDefault();
    askDiscard();
  }, true);
  dlg.addEventListener('keydown', e => {
    if (e.key !== 'Enter' || !(e.ctrlKey || e.metaKey) || e.isComposing) return;
    if (discardBox() || dlg.querySelector('#discard41')) {
      e.preventDefault();
      return;
    }
    const form = dlg.querySelector('form');
    const submit = form?.querySelector('button[type="submit"]');
    if (!submit || submit.disabled) return;
    e.preventDefault();
    form.requestSubmit(submit);
  });
  const IMPACT = [
    ['直接影響', '赤', 'direct'],
    ['間接影響', '黄', 'indirect'],
    ['回帰試験', '青', 'regress'],
    ['未確認', '灰', 'unknown']
  ];
  const SVGNS = 'http://www.w3.org/2000/svg';
  add(() => {
    document.querySelectorAll('.diagram31').forEach(diagram => {
      if (diagram.closest('.ft-slide-ghost')) return;
      const marked = diagram.querySelectorAll('g[data-impact43]');
      let legend = diagram.querySelector(':scope > .impactLegend78');
      if (!marked.length) {
        legend?.remove();
        return;
      }
      if (!legend) {
        legend = document.createElement('div');
        legend.className = 'impactLegend78';
        legend.setAttribute('role', 'note');
        legend.innerHTML = '<div class="impactLegendBody78"><b>色の付いた所＝今回の改修で変わる所</b>' + IMPACT.map(([kind, color, key]) => '<span data-kind78="' + key + '"><i></i>' + color + '＝' + kind + '</span>').join('') + '</div>';
        diagram.prepend(legend);
      }
      marked.forEach(g => {
        const kind = g.dataset.impact43;
        const text = kind + '：今回の改修で変わる所です';
        let title = g.querySelector(':scope > title.impactTip78');
        if (!title) {
          title = document.createElementNS(SVGNS, 'title');
          title.setAttribute('class', 'impactTip78');
          g.prepend(title);
        }
        if (title.textContent !== text) title.textContent = text;
      });
    });
    document.querySelectorAll('.diagram31 g:not([data-impact43]) > title.impactTip78').forEach(title => title.remove());
  });
  const stickSub = () => {
    const top = document.querySelector('header.top');
    const sub = document.getElementById('sub');
    if (!top || !sub) return;
    const h = top.getBoundingClientRect().height;
    const value = h + 'px';
    if (sub.style.getPropertyValue('top') !== value) sub.style.setProperty('top', value, 'important');
  };
  const fitScenario = () => {
    const sel = document.getElementById('scenario');
    if (!sel || !sel.selectedOptions[0]) return;
    const text = sel.selectedOptions[0].textContent.trim();
    if (sel.title !== text) sel.title = text;
    const cs = getComputedStyle(sel);
    const cv = fitScenario.cv || (fitScenario.cv = document.createElement('canvas'));
    const ctx = cv.getContext('2d');
    ctx.font = cs.fontStyle + ' ' + cs.fontWeight + ' ' + cs.fontSize + ' ' + cs.fontFamily;
    const w = Math.min(420, Math.max(120, Math.ceil(ctx.measureText(text).width) + 48));
    const set = (k, v) => { if (sel.style.getPropertyValue(k) !== v) sel.style.setProperty(k, v, 'important'); };
    set('flex', '0 1 ' + w + 'px');
    set('width', w + 'px');
    set('min-width', '0');
    set('max-width', '100%');
    set('text-overflow', 'ellipsis');
  };
  add(fitScenario);
  const runBar = () => {
    const top = document.querySelector('header.top');
    if (!top) return;
    let fill = top.querySelector(':scope > .ft-run-fill');
    if (!fill) {
      fill = document.createElement('span');
      fill.className = 'ft-run-fill';
      fill.setAttribute('aria-hidden', 'true');
      top.prepend(fill);
    }
    const on = document.body.classList.contains('runMode39');
    const badge = top.querySelector('.runBadge78');
    if (!on) {
      if (badge) badge.remove();
      top.style.removeProperty('background');
      const brandOff = top.querySelector('.ft-brand');
      if (brandOff) brandOff.style.removeProperty('color');
      top.classList.remove('running78', 'ft-running');
      return;
    }
    const entering = !top.classList.contains('running78');
    top.classList.add('running78', 'ft-running');
    top.style.removeProperty('background');
    const brandEl = top.querySelector('.ft-brand');
    if (brandEl) brandEl.style.setProperty('color', '#fff', 'important');
    if (!badge) {
      const b = document.createElement('span');
      b.className = 'runBadge78 ft-runlab';
      b.innerHTML = '<span class="ft-run-dot" aria-hidden="true"></span><span>試験実施中</span>';
      const title = top.querySelector('#ftPageTitle');
      const brand = top.querySelector('.ft-brand');
      if (title) title.after(b); else if (brand) brand.after(b); else fill.after(b);
      if (entering && !isReduced()) {
        b.animate?.([{ opacity: 0, transform: 'translateX(-6px)' }, { opacity: 1, transform: 'none' }], { duration: 200, delay: 90, easing: 'cubic-bezier(.2,.8,.2,1)', fill: 'backwards' });
      }
    }
  };
  add(runBar);  add(stickSub);
  window.addEventListener('resize', stickSub);
  window.ux78 = { add, queue, arrange: arrangeDialog };
})();
