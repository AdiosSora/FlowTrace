// FlowTrace v0.74 共通の枠組み（ヘッダーのロゴと作業工程）
//
// - ヘッダーにロゴ（FlowTrace）と作業の工程（ホーム → 定義 → 設計 → 実施 → 確認 → 出力）を置き、左ナビの代わりにする。
// - 工程のボタンは従来と同じ data-act="page" を使い、画面の切り替えは既存の処理に任せる。
// - 各工程には、その工程の状況を表す小さな件数を出す（例：実施は「判定済み / 全件」）。
(function () {
  'use strict';

  // ロゴは体験版（1ファイル）でも表示できるよう、SVG をそのまま埋め込む
  const LOGO = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" aria-hidden="true" class="ft-logo"><g fill="none" stroke="#7CC4FA" stroke-width="3" stroke-linecap="round" stroke-dasharray="0.1 5.2"><path d="M14 14 H34 V32"/><path d="M14 14 V50 H34"/><path d="M34 32 V50 H50"/></g><g fill="#0E2A47" stroke="#3D9BF0" stroke-width="3"><rect x="7" y="7" width="14" height="14" rx="4"/><rect x="27" y="25" width="14" height="14" rx="4"/><rect x="43" y="43" width="14" height="14" rx="4"/></g></svg>';

  const STEPS = [
    { page: 'home42', label: 'ホーム', icon: 'home' },
    { page: 'assets', label: '定義', icon: 'screen' },
    { page: 'design', label: '設計', icon: 'design' },
    { page: 'run', label: '実施', icon: 'run' },
    { page: 'summary', label: '未実施・NG', icon: 'summary', desc: '未実施と NG の試験、証跡不足を見る' },
    { page: 'io', label: '出力', icon: 'io' },
  ];

  function stepInfo(step) {
    try {
      if (step.page === 'assets') {
        const n = D.assets31?.nodes?.length || 0;
        return n ? { text: String(n), cls: '' } : null;
      }
      if (step.page === 'design') {
        const rows = ordered();
        if (!rows.length) return null;
        const bad = rows.filter(q => typeof issues23 === 'function' && issues23(q.c).length).length;
        return bad ? { text: String(bad), cls: 'warn', title: `設計の要確認 ${bad} 件` } : { text: String(rows.length), cls: '', title: `試験 ${rows.length} 件` };
      }
      if (step.page === 'run') {
        const rows = ordered();
        if (!rows.length) return null;
        const done = rows.filter(q => ['OK', 'NG', '保留'].includes(state(q.c))).length;
        return { text: `${done}/${rows.length}`, cls: done === rows.length ? 'done' : '', title: `判定済み ${done} / ${rows.length} 件` };
      }
      if (step.page === 'summary') {
        const ng = ordered().filter(q => ['NG', '保留'].includes(state(q.c))).length;
        return ng ? { text: String(ng), cls: 'warn', title: `NG・保留 ${ng} 件` } : null;
      }
    } catch (err) {
      console.warn('shell74 step', step.page, err);
    }
    return null;
  }

  const BASKET_ASSET_TABS = new Set(['edges', 'flows', 'changes', 'add']);

  function showBasket() {
    if (typeof page === 'undefined') return false;
    if (page === 'design' || page === 'summary') return true;
    if (page === 'assets') return typeof assetTab31 !== 'undefined' && BASKET_ASSET_TABS.has(assetTab31);
    return false;
  }

  function currentTitle() {
    if (typeof page === 'undefined') return '';
    if (page === 'home42') return '試験の進捗';
    if (page === 'assets') {
      const formTitle = document.querySelector('#assetForm312 .assetTitle312')?.textContent?.trim();
      if (formTitle) return formTitle;
      const found = typeof assetTabs312 !== 'undefined' && typeof assetTab31 !== 'undefined'
        ? assetTabs312.find(x => x[0] === assetTab31)?.[1]
        : '';
      return found || 'システム定義';
    }
    if (page === 'design') {
      const detailH1 = document.querySelector('.workspace.detail30 > section > .head h1')?.textContent?.trim();
      return detailH1 || 'シナリオ設計';
    }
    if (page === 'run') return '試験実施';
    if (page === 'summary') {
      const main = $('main');
      if (main?.classList.contains('qualityMode52')) return '品質確認';
      if (main?.classList.contains('summaryFlow48')) return 'シナリオの流れ';
      return '試験サマリー';
    }
    if (page === 'io') return '成果物';
    if (page === 'scenarios') return 'シナリオ一覧';
    if (page === 'other') return '共通設定';
    return '';
  }

  function syncOverviewFlag() {
    const form = $('assetForm312');
    if (!form) return;
    const isOverview = !form.querySelector('button[type="submit"]') && !form.querySelector('[data-act="assetBack312"]');
    if (isOverview) form.dataset.overview79 = '1';
    else delete form.dataset.overview79;
  }

  function syncHeaderRight(header) {
    const row = header.querySelector(':scope > .row');
    if (!row) return;
    const sub = $('sub');

    // 保存表示（#saveLabel）をヘッダー右側へ集約する（render ごとに #sub へ作られる重複は取り除く）
    let saveLabel = row.querySelector('#saveLabel');
    const subSaveLabel = sub?.querySelector('#saveLabel');
    if (subSaveLabel && subSaveLabel !== saveLabel) {
      if (saveLabel) {
        if (subSaveLabel.textContent) saveLabel.textContent = subSaveLabel.textContent;
        if (subSaveLabel.dataset.state) saveLabel.dataset.state = subSaveLabel.dataset.state;
        else delete saveLabel.dataset.state;
        subSaveLabel.remove();
      } else {
        saveLabel = subSaveLabel;
        row.prepend(saveLabel);
      }
    }
    if (saveLabel && typeof updateSaveLabel === 'function') updateSaveLabel();

    // 保存ボタン（#manualSave42）をヘッダー右側へ集約する
    let saveBtn = row.querySelector('#manualSave42');
    const subSaveBtn = sub?.querySelector('#manualSave42');
    if (subSaveBtn && subSaveBtn !== saveBtn) {
      if (saveBtn) {
        subSaveBtn.remove();
      } else {
        saveBtn = subSaveBtn;
        row.append(saveBtn);
      }
    }
    if (saveBtn) {
      saveBtn.title = '保存 (Ctrl+S)';
      if (!saveBtn.getAttribute('aria-label')) saveBtn.setAttribute('aria-label', '保存');
    }

    // 開始ガイド（[data-act="home25"]）をヘッダー右側へ集約する（重複する ? アイコンを避けるため info アイコンを使う）
    let guideBtn = row.querySelector('[data-act="home25"]');
    const extraGuides = [...document.querySelectorAll('[data-act="home25"]')].filter(el => el !== guideBtn);
    if (!guideBtn && extraGuides.length) {
      guideBtn = extraGuides.shift();
      row.append(guideBtn);
    }
    for (const dup of extraGuides) dup.remove();
    if (guideBtn) {
      guideBtn.dataset.icon63 = 'info';
      guideBtn.title = '開始ガイド';
      guideBtn.setAttribute('aria-label', '開始ガイド');
      if (!guideBtn.querySelector('.ft-hdr-label')) {
        const svg = guideBtn.querySelector('svg');
        const label = document.createElement('span');
        label.className = 'ft-hdr-label';
        label.textContent = '開始ガイド';
        guideBtn.replaceChildren(...(svg ? [svg, label] : [label]));
      }
    }

    // かごを使わない画面では試験追加かごを隠す（文言は変えない）
    const basket = $('basketButton42');
    if (basket) {
      const visible = showBasket();
      basket.hidden = !visible;
      // 開いた状態（ux42 の openBasket）まで閉じる。隠すだけだと、かごの画面へ戻ったときに勝手に開き直す
      if (!visible) window.ux42?.closeBasket();
    }

    // 右側の並び順を全画面でそろえる
    const palette = $('paletteButton41') || $('searchButton41');
    const help = row.querySelector('.globalMenu45');
    const settings = $('settings');
    const desired = [saveLabel, saveBtn, guideBtn, basket, palette, help, settings].filter(Boolean);
    const children = [...row.children];
    let needsReorder = false;
    let lastIdx = -1;
    for (const el of desired) {
      const idx = children.indexOf(el);
      if (idx === -1 || idx < lastIdx) { needsReorder = true; break; }
      lastIdx = idx;
    }
    if (needsReorder) {
      for (const el of desired) row.append(el);
    }
  }

  function paint() {
    const header = document.querySelector('header.top');
    if (!header) return;
    let left = $('ftHeaderLeft');
    if (!left) {
      left = document.createElement('div');
      left.id = 'ftHeaderLeft';
      left.className = 'ft-header-left';
      const fill = header.querySelector(':scope > .ft-run-fill');
      if (fill) fill.after(left);
      else header.prepend(left);
    }
    let brand = $('ftBrand');
    if (!brand) {
      left.insertAdjacentHTML('afterbegin', `<button type="button" id="ftBrand" class="ft-brand" data-act="page" data-page="home42" title="ホームへ" aria-label="FlowTrace ホームへ">${LOGO}<b>FlowTrace</b></button>`);
      brand = $('ftBrand');
    } else if (brand.parentElement !== left) {
      left.prepend(brand);
    }
    let titleEl = $('ftPageTitle');
    if (!titleEl) {
      titleEl = document.createElement('span');
      titleEl.id = 'ftPageTitle';
      titleEl.className = 'ft-page-title';
      brand.after(titleEl);
    } else if (titleEl.parentElement !== left || titleEl.previousElementSibling !== brand) {
      brand.after(titleEl);
    }
    const titleText = currentTitle();
    if (titleEl.textContent !== titleText) titleEl.textContent = titleText;
    if (titleEl.title !== titleText) titleEl.title = titleText;

    const runBadge = header.querySelector('.runBadge78');
    if (runBadge && runBadge.parentElement !== left) {
      titleEl.after(runBadge);
    }
    const ws = $('workspaceName54');
    if (ws && ws.parentElement !== left) {
      left.append(ws);
    }

    let steps = $('ftSteps');
    if (!steps) {
      steps = document.createElement('nav');
      steps.id = 'ftSteps';
      steps.className = 'ft-steps';
      steps.setAttribute('aria-label', '作業の工程');
      const right = header.querySelector(':scope > .row');
      header.insertBefore(steps, right || null);
    }
    // v0.75 段階3: ボタンを作り直さず、変わった件数や今の工程の印だけを書き換える（押している途中のボタンやフォーカスが崩れない）
    const html = STEPS.map(step => {
      const info = stepInfo(step);
      return `<button type="button" class="ft-step" data-act="page" data-page="${step.page}" data-k75="step-${step.page}" ${page === step.page ? 'aria-current="page"' : ''} title="${esc(step.desc ? step.desc + (info?.title ? `（${info.title}）` : '') : (info?.title || step.label))}">${I(step.icon)}<span class="ft-label">${step.label}</span>${info ? `<span class="ft-n ${info.cls}">${esc(info.text)}</span>` : ''}</button>`;
    }).join('');
    const next = steps.cloneNode(false);
    next.innerHTML = html;
    if (!(window.morph75 && morph75(steps, next))) steps.innerHTML = html;

    syncOverviewFlag();
    syncHeaderRight(header);
  }

  let syncPending = false;
  function schedulePaint() {
    if (syncPending) return;
    syncPending = true;
    requestAnimationFrame(() => {
      syncPending = false;
      try { paint(); } catch (err) { console.error('shell74', err); }
    });
  }

  const baseRender = render;
  render = function (...args) {
    const result = baseRender.apply(this, args);
    try { paint(); } catch (err) { console.error('shell74', err); }
    schedulePaint();
    return result;
  };
  if (typeof assetMenu31 === 'function') {
    const baseAssetMenu = assetMenu31;
    assetMenu31 = function (...args) {
      const result = baseAssetMenu.apply(this, args);
      try { paint(); } catch (err) { console.error('shell74 assetMenu', err); }
      schedulePaint();
      return result;
    };
  }
  if (typeof assetForm312 === 'function') {
    const baseAssetForm = assetForm312;
    assetForm312 = function (...args) {
      const result = baseAssetForm.apply(this, args);
      try { paint(); } catch (err) { console.error('shell74 assetForm', err); }
      schedulePaint();
      return result;
    };
  }
  // v0.74 V-1: 定義の編集などは画面の一部だけを描き直し、render を通らない。
  // データを変える操作は必ず save を呼ぶので、保存のたびに工程の件数も描き直す
  const baseSave = save;
  save = function (...args) {
    const result = baseSave.apply(this, args);
    try { paint(); } catch (err) { console.error('shell74 save', err); }
    return result;
  };
  const mainEl = $('main');
  if (mainEl) {
    // 同じ値を付け直すだけの class 更新にも反応すると、描き直し同士が呼び合って止まらなくなる。値が変わったときだけ描く
    let mainClass = mainEl.className;
    new MutationObserver(() => {
      if (mainEl.className === mainClass) return;
      mainClass = mainEl.className;
      schedulePaint();
    }).observe(mainEl, { attributes: true, attributeFilter: ['class'] });
  }
  paint();
})();

// ホームに「サンプルで試す」を置く（初めての人が、画面遷移図・業務フロー・試験がそろった状態をすぐ見られるように）
(function () {
  'use strict';
  function addSampleCard() {
    if (page !== 'home42' || $('ftSample')) return;
    $('main').insertAdjacentHTML('beforeend', `<section class="ft-sample" id="ftSample">
      <div><b>サンプルで試す</b><span>画面遷移図から業務フローと試験までそろった「植物の観察記録」を開けます。${HOST ? '今のプロジェクトはそのまま残し、新しいプロジェクトとして開きます。' : '体験版では今のデータを置き換えます。'}</span></div>
      <button type="button" class="primary" id="ftSampleOpen">${I('folderOpen')}サンプルを開く</button></section>`);
  }
  document.addEventListener('click', e => {
    if (!e.target.closest('#ftSampleOpen')) return;
    if (HOST) { send({ type: 'openSample' }); return; }
    if (!confirm('今のデータをサンプル（植物の観察記録）で置き換えます。よろしいですか？')) return;
    buildFlowTraceSample();
    setPage('home42');
    notify('サンプル（植物の観察記録）を開きました');
  });
  const baseRender = render;
  render = function (...args) {
    const result = baseRender.apply(this, args);
    try { addSampleCard(); } catch (err) { console.warn('shell74 sample', err); }
    return result;
  };
})();
