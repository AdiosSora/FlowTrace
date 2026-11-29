// v0.75 段階5: 業務遷移図の見通し（F-1）。
// - 手順を横に流す表示：担当を行、手順を列にして、左から右へ並べる（縦に流す表示は今までどおり）
// - 担当の列を詰める表示：担当の列の幅を狭くして、担当していない列の空きを減らす
// - ミニマップ：図全体の縮図と、いま見えている範囲を出す。押した位置へ移る
// 業務遷移図そのもの（ux40 の描画）は変えず、描いたあとに位置の指定だけを付け直す。
// 設定はこの端末の localStorage に置き、プロジェクトのデータ D は変えない。
(() => {
  'use strict';
  const KEY = 'ux75.flowLayout';
  const DEFAULTS = { across: false, narrow: false, map: false };
  const read = () => {
    try { return { ...DEFAULTS, ...JSON.parse(localStorage.getItem(KEY) || '{}') }; } catch { return { ...DEFAULTS }; }
  };
  let prefs = read();
  function save(next) {
    prefs = { ...prefs, ...next };
    try { localStorage.setItem(KEY, JSON.stringify(prefs)); } catch (err) { console.warn('flow75 save', err); }
    apply();
  }

  const WIDE = 'minmax(260px, 300px)', NARROW = 'minmax(190px, 230px)', LINK = '30px';
  const MAP_W = 180, MAP_H = 120;

  /* ===== 切り替えのボタン（「業務遷移図」の見出しの行の右。見出しが見つからなければ図の右上） ===== */
  const BUTTONS = [
    ['down', '縦に流す', '手順を上から下へ並べる', 'down'],
    ['across', '横に流す', '手順を左から右へ並べる（担当は行）', 'right'],
    ['narrow', '列を詰める', '担当の列の幅を狭くする', 'fold'],
    ['map', 'ミニマップ', '図全体の縮図を出す', 'map']
  ];
  function bar(lane) {
    const host = document.querySelector('.assetTitle312')?.closest('.head') || lane;
    let el = host.querySelector(':scope>.flow75Bar');
    if (!el) {
      el = document.createElement('div');
      el.className = 'flow75Bar';
      el.setAttribute('role', 'group');
      el.setAttribute('aria-label', '業務遷移図の並べ方');
      el.innerHTML = BUTTONS.map(([k, t, tip, ico]) => `<button type="button" class="small" data-flow75="${k}" title="${tip}">${I(ico)}${t}</button>`).join('');
      host.append(el);
    }
    const on = { down: !prefs.across, across: prefs.across, narrow: prefs.narrow, map: prefs.map };
    for (const b of el.children) {
      const v = String(on[b.dataset.flow75]);
      if (b.getAttribute('aria-pressed') !== v) b.setAttribute('aria-pressed', v);
    }
  }
  document.addEventListener('click', e => {
    const b = e.target.closest?.('.flow75Bar [data-flow75]');
    if (b) {
      const k = b.dataset.flow75;
      if (k === 'down' || k === 'across') save({ across: k === 'across' });
      else save({ [k]: !prefs[k] });
      return;
    }
    const m = e.target.closest?.('.flow75Map');
    if (m) jump(m, e);
  });

  /* ===== 図の並べ方 ===== */
  // 図の要素を、手順と線の組に分ける。見出し（順・担当）のあとは「番号＋担当の数だけの欄」か「番号＋線」が続く
  function parse(grid) {
    const kids = [...grid.children];
    const heads = [];
    let i = 0;
    while (kids[i]?.tagName === 'B') heads.push(kids[i++]);
    const n = heads.length - 1, groups = [];
    while (i < kids.length) {
      const no = kids[i];
      if (!no.classList.contains('laneNo31')) { i++; continue; }
      if (kids[i + 1]?.classList.contains('visitLink40')) { groups.push({ link: kids[i + 1], no }); i += 2; continue; }
      groups.push({ no, cells: kids.slice(i + 1, i + 1 + n) });
      i += 1 + n;
    }
    return { heads, n, groups };
  }

  function restore(grid, g) {
    grid.setAttribute('style', grid.dataset.orig75);
    for (const el of grid.children) { el.style.gridRow = ''; el.style.gridColumn = ''; el.hidden = false; }
    for (const { link } of g.groups) {
      if (!link) continue;
      const svg = link.querySelector('svg'), path = svg?.querySelector('path'), tip = link.querySelector('span');
      link.style.removeProperty('height');
      if (svg && link.dataset.vb75) { svg.setAttribute('viewBox', link.dataset.vb75); svg.style.removeProperty('height'); }
      if (path && link.dataset.d75) path.setAttribute('d', link.dataset.d75);
      if (tip && link.dataset.tip75 != null) tip.setAttribute('style', link.dataset.tip75);
    }
  }

  function narrowDown(grid, n) {
    grid.style.gridTemplateColumns = `42px repeat(${n}, ${NARROW})`;
  }

  function across(grid, g, narrow) {
    const W = narrow ? NARROW : WIDE, cols = ['max-content'];
    let col = 2;
    g.heads.forEach((b, k) => { b.style.gridRow = String(k === 0 ? 1 : k + 1); b.style.gridColumn = '1'; });
    for (const x of g.groups) {
      if (x.link) {
        cols.push(LINK);
        x.no.hidden = true;
        x.link.style.gridColumn = String(col);
        x.link.style.gridRow = `2 / span ${g.n}`;
        turn(x.link);
      } else {
        cols.push(W);
        x.no.style.gridRow = '1';
        x.no.style.gridColumn = String(col);
        x.cells.forEach((c, k) => { c.style.gridRow = String(k + 2); c.style.gridColumn = String(col); });
      }
      col++;
    }
    grid.style.gridTemplateColumns = cols.join(' ');
    // 担当の行をすべて同じ高さにする（線の位置を行の中央に合わせるため）
    grid.style.gridTemplateRows = `auto repeat(${g.n}, minmax(0, 1fr))`;
  }

  // 縦の線（上の段の担当から下の段の担当へ）を、横の線（左の手順から右の手順へ）に描き直す
  function turn(link) {
    const svg = link.querySelector('svg'), path = svg?.querySelector('path'), tip = link.querySelector('span');
    if (!svg || !path) return;
    if (link.dataset.d75 == null) {
      link.dataset.d75 = path.getAttribute('d') || '';
      link.dataset.vb75 = svg.getAttribute('viewBox') || '';
      link.dataset.tip75 = tip?.getAttribute('style') || '';
    }
    const m = /^M([\d.]+) 0 V19 H([\d.]+) V32$/.exec(link.dataset.d75);
    if (!m) return;
    const [, from, to] = m;
    svg.setAttribute('viewBox', '0 0 30 100');
    path.setAttribute('d', `M0 ${from} H15 V${to} H23`);
    // 元の CSS の高さには !important が付いているので、こちらも !important で上書きする
    link.style.setProperty('height', 'auto', 'important');
    svg.style.setProperty('height', '100%', 'important');
    if (tip) tip.setAttribute('style', `top:${to}%`);
  }

  function layout(lane) {
    const grid = lane.querySelector('.laneScroll31 .lanes31.visitLanes40');
    if (!grid) return;
    const list = lane.dataset.flow55 === 'list';
    const mode = list ? 'list' : `${prefs.across ? 'across' : 'down'}-${prefs.narrow ? 'narrow' : 'wide'}`;
    lane.dataset.flow75 = list ? 'list' : prefs.across ? 'across' : 'down';
    lane.dataset.cols75 = prefs.narrow && !list ? 'narrow' : 'wide';
    if (grid.dataset.mode75 === mode) return;
    if (grid.dataset.orig75 == null) grid.dataset.orig75 = grid.getAttribute('style') || '';
    const g = parse(grid);
    restore(grid, g);
    grid.dataset.mode75 = mode;
    if (list || !g.n) return;
    if (prefs.across) across(grid, g, prefs.narrow);
    else if (prefs.narrow) narrowDown(grid, g.n);
  }

  /* ===== ミニマップ ===== */
  const watched = new WeakSet();
  function map(lane) {
    let box = lane.querySelector(':scope>.flow75Map');
    const scroll = lane.querySelector('.laneScroll31'), grid = scroll?.querySelector('.lanes31');
    if (!prefs.map || lane.dataset.flow55 === 'list' || !grid) { box?.remove(); return; }
    if (!box) {
      box = document.createElement('div');
      box.className = 'flow75Map';
      box.setAttribute('aria-hidden', 'true');
      box.title = '押した位置へ移る';
      lane.append(box);
    }
    const gr = grid.getBoundingClientRect();
    const sw = Math.max(grid.scrollWidth, 1), sh = Math.max(grid.scrollHeight, 1);
    const s = Math.min(MAP_W / sw, MAP_H / sh);
    box.style.width = `${Math.round(sw * s)}px`;
    box.style.height = `${Math.round(sh * s)}px`;
    box.dataset.scale75 = String(s);
    const cards = [...grid.querySelectorAll(':scope>.screenVisit40')].map(c => {
      const r = c.getBoundingClientRect();
      const kind = c.querySelector('[data-kind71]');
      const color = kind ? kind.style.getPropertyValue('--kindColor71').trim() : '';
      return `<i${kind ? ` data-kind78="${kind.dataset.kind71}"` : ''} style="${color ? `background:${color};` : ''}left:${((r.left - gr.left) * s).toFixed(1)}px;top:${((r.top - gr.top) * s).toFixed(1)}px;width:${Math.max(2, r.width * s).toFixed(1)}px;height:${Math.max(2, r.height * s).toFixed(1)}px"></i>`;
    }).join('');
    box.innerHTML = cards + '<b class="flow75View"></b>';
    view(lane);
    if (!watched.has(scroll)) {
      watched.add(scroll);
      scroll.addEventListener('scroll', () => view(lane), { passive: true });
    }
  }
  // いま見えている範囲の枠
  function view(lane) {
    const box = lane.querySelector(':scope>.flow75Map'), scroll = lane.querySelector('.laneScroll31');
    const v = box?.querySelector('.flow75View');
    if (!v || !scroll) return;
    const s = Number(box.dataset.scale75) || 0;
    v.style.left = `${(scroll.scrollLeft * s).toFixed(1)}px`;
    v.style.top = `${(scroll.scrollTop * s).toFixed(1)}px`;
    v.style.width = `${Math.min(box.clientWidth, scroll.clientWidth * s).toFixed(1)}px`;
    v.style.height = `${Math.min(box.clientHeight, scroll.clientHeight * s).toFixed(1)}px`;
  }
  // 押した位置が、見える範囲の中央に来るように移る
  function jump(box, e) {
    const lane = box.parentElement, scroll = lane?.querySelector('.laneScroll31');
    const s = Number(box.dataset.scale75) || 0;
    if (!scroll || !s) return;
    const r = box.getBoundingClientRect();
    scroll.scrollTo({
      left: Math.max(0, (e.clientX - r.left) / s - scroll.clientWidth / 2),
      top: Math.max(0, (e.clientY - r.top) / s - scroll.clientHeight / 2)
    });
    view(lane);
  }

  /* ===== 描き直しのたびに付け直す ===== */
  function apply() {
    scheduled = false;
    const lane = document.getElementById('lane31');
    if (!lane || page !== 'assets' || assetTab31 !== 'flows') return;
    bar(lane);
    layout(lane);
    map(lane);
  }
  let scheduled = false;
  function schedule() { if (!scheduled) { scheduled = true; requestAnimationFrame(apply); } }
  new MutationObserver(schedule).observe(document.body, { childList: true, subtree: true, attributes: true, attributeFilter: ['data-flow55', 'data-density65'] });

  // 「表示の初期化」では、この並べ方も初めの状態に戻す
  const reset0 = window.resetViews60;
  window.resetViews60 = (...args) => {
    const r = reset0?.(...args);
    try { localStorage.removeItem(KEY); } catch { /* 端末に残せないときは、画面の状態だけ戻す */ }
    prefs = { ...DEFAULTS };
    apply();
    return r;
  };

  window.flow75 = { apply, get prefs() { return { ...prefs }; }, set: save };
})();
