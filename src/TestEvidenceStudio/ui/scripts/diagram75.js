/* v0.75 段階4: 画面遷移図のツールバーとメニュー
   D-2: ツールバーが高くなる幅では、画面追加・図内検索・全体の文字を隠してアイコンだけにする（名前は title と aria-label に残す）
   D-8: 編集モードでは、機能の右の○から接続先の画面へドラッグすると、遷移の登録画面が開く（「線を接続」を選ばなくてよい）
   D-9: 「接続・整列」に混ざっていた操作を、性質ごとのメニューへ分ける
        配置（自由配置・自動整列）／線を引く（線を接続・ドラッグで接続）／登録・出力（画面・機能を登録）／図オプション（100%表示・幅を初期化） */
(() => {
  'use strict';
  const q = (s, r = document) => r.querySelector(s);
  const PATHS = {
    layout: '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>',
    link: '<path d="M3 7h7v10h11M17 13l4 4-4 4"/>'
  };
  const icon = name => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${PATHS[name]}</svg>`;
  const PORT_HIT_PX = 11;      // ○の中心からこの距離までを「○を押した」とみなす（○は半径4pxと小さいため）
  const DRAG_MIN_PX = 6;       // これより動かさずに離したら、ドラッグではなくクリックとして扱う
const ONE_ROW_MAX_PX = 52;
  const DENSE_GAP = '3px';     // 文字を隠したときのボタンの間隔（通常は 6px）

  function setSummary(summary, ico, label, title) {
    summary.dataset.glyph54 = '1';   // ux54 の glyph() に上書きさせない
    summary.title = title;
    summary.setAttribute('aria-label', label);
    summary.innerHTML = `${icon(ico)}<span class="toolLabel54">${label}</span>`;
    summary.classList.add('glyph54');
  }

  function labelButton(b, text) {
    if (!b || b.dataset.label75) return;
    b.dataset.label75 = '1';
    if (!b.getAttribute('aria-label')) b.setAttribute('aria-label', text);
    const span = b.querySelector(':scope > span');
    if (span) { span.classList.add('toolLabel54'); return; }
    const node = [...b.childNodes].find(n => n.nodeType === Node.TEXT_NODE && n.textContent.trim());
    if (!node) return;
    const wrap = document.createElement('span');
    wrap.className = 'toolLabel54';
    wrap.textContent = node.textContent.trim();
    node.replaceWith(wrap);
  }

  function menuBody(details) {
    return details && (q(':scope > .menuBody44', details) || q(':scope > div', details));
  }

  // D-9: メニューを分ける。描き直しでは、ツールバーの要素は残したまま中身だけが作り直されることがある。
  // そのため「配置」のメニューに「線を接続」が戻っていたら、古い「線を引く」を外して組み替え直す
  // ツールバーごと作り直されると古いメニューは残らないので、「線を引く」の開閉は toggle で覚えておく
  let connectOpen = false;
  // 移す先のメニュー（登録・出力、図オプション）は別の拡張が後から足すことがある。3つの移動は別々に、移せるときに移す
  function splitMenus(tools) {
    const edit = q(':scope > .editMenu44', tools);
    const editBody = menuBody(edit);
    if (!editBody) return;
    moveConnect(tools, edit, editBody);
    moveNode(tools, editBody);
    moveZoom(tools, editBody);
    // 毎回の描き直しで呼ばれるので、同じ文なら書き換えない（書き換えると、この監視がまた呼ばれる）
    const hint = q('.diagramHint32', tools);
    if (hint && hint.textContent !== HINT) hint.textContent = HINT;
  }
  const HINT = '編集モードでは、機能の右の○から接続先の画面へドラッグすると遷移を登録できます。右クリックで操作を選べます。';

  function moveConnect(tools, edit, editBody) {
    const connect = q('[data-connect33]', editBody);
    if (!connect) return;
    const drag = q('.dragConnect39', editBody);
    // 組み替え直すときは、開いていた状態を引き継ぐ（図の並び直しの直後に描き直されても、開いたメニューが閉じない）
    const wasOpen = [...tools.querySelectorAll(':scope > .connectMenu75')].some(old => old.open);
    tools.querySelectorAll(':scope > .connectMenu75').forEach(old => old.remove());

    // 配置：自由配置・自動整列だけを残す（.editMenu44 の名前は既存の拡張が使うので残す）
    setSummary(q(':scope > summary', edit), 'layout', '配置', '画面の配置（自由配置・自動整列）');

    // 線を引く：線の接続の2つの方法をまとめる
    const lines = document.createElement('details');
    lines.className = 'menu44 connectMenu75';
    const sum = document.createElement('summary');
    setSummary(sum, 'link', '線を引く', '遷移の線を引く');
    const body = document.createElement('div');
    body.className = 'menuBody44';
    connect.textContent = '線を接続（遷移元 → 遷移先の順にクリック）';
    if (drag) drag.textContent = 'ドラッグで接続（画面から画面へ）';
    const tip = document.createElement('p');
    tip.className = 'menuTip75';
    tip.textContent = '編集モードでは、機能の右の○から接続先の画面へドラッグしても線を引けます。';
    body.append(connect, ...(drag ? [drag] : []), tip);
    body.addEventListener('click', e => { if (e.target.closest('button')) lines.open = false; });
    lines.append(sum, body);
    lines.open = wasOpen || connectOpen;
    lines.addEventListener('toggle', () => { connectOpen = lines.open; });
    edit.after(lines);
  }

  function moveNode(tools, editBody) {
    // 「＋ 対象」は画面・確認先を入力して足す操作。遷移の登録と同じ「登録・出力」へ移し、名前で分かるようにする
    const node = q('[data-node33]', editBody);
    const actionBody = menuBody(q(':scope > .assetAction45', tools));
    if (node && actionBody) {
      actionBody.querySelectorAll('[data-moved75]').forEach(old => old.remove());
      node.textContent = '画面・機能を登録';
      node.title = '画面・確認先と機能を入力して登録します';
      node.dataset.moved75 = '1';
      actionBody.prepend(node);
    }
  }

  function moveZoom(tools, editBody) {
    // 倍率と幅の初期化は図の見え方の操作なので「図オプション」へ
    const optionBody = menuBody(q(':scope > .graphUtility53', tools));
    const moved = [...editBody.querySelectorAll('button')].filter(b => b.dataset.zoom32 === 'reset' || b.textContent.trim() === '幅を初期化');
    if (optionBody && moved.length) {
      optionBody.querySelectorAll('[data-moved75]').forEach(old => old.remove());
      for (const b of moved) {
        b.textContent = b.dataset.zoom32 === 'reset' ? '100%表示' : '詳細パネルの幅を初期化';
        b.dataset.moved75 = '1';
        optionBody.append(b);
      }
    }
  }

  // D-2: 折り返すときだけ文字を隠す。幅・モード・ボタンの数が変わったときだけ測り直す
  function fitOneRow(tools) {
    labelButton(q('#graphFind46', tools), '図内検索');
    labelButton(q('#graphToFlow71', tools), '業務フロー作成');
    labelButton(q('.foldTools57', tools), '収納');
    labelButton(q('#routeAdd42', tools), '経路をかごへ追加');
    const canvas = tools.closest('.diagramCanvas32');
    const key = `${canvas?.clientWidth}|${canvas?.dataset.mode53}|${tools.querySelectorAll('button,summary').length}`;
    if (tools.dataset.fit75 === key) return;
    tools.dataset.fit75 = key;
    setDense(tools, false);
    if (tools.getBoundingClientRect().height > ONE_ROW_MAX_PX) setDense(tools, true);
  }

  // 間隔は legacy 層の gap（!important）が CSS より強いので、style 属性で詰める
  function setDense(tools, on) {
    tools.classList.toggle('dense75', on);
    const route = q(':scope > #routeTools42', tools);
    for (const el of [tools, route]) {
      if (!el) continue;
      if (on) el.style.setProperty('gap', DENSE_GAP, 'important');
      else el.style.removeProperty('gap');
    }
  }

  function apply() {
    const tools = q('.diagramCanvas32 > .diagramTools32');
    if (tools) fitOneRow(tools);
  }
  let pending = false;
  const schedule = () => { if (!pending) { pending = true; requestAnimationFrame(() => { pending = false; apply(); }); } };
  // メニューの組み替えは、ツールバーが作り直された直後（次の描画を待たず）に行う。1フレーム遅れると、その間に古いメニューを押せてしまう
  // 1段に収める判定も同じ時点で行う。次の描画まで待つと、詰める前の並びで一度描かれ、ボタンの位置が押す直前にずれる
  new MutationObserver(() => {
    const tools = q('.diagramCanvas32 > .diagramTools32');
    if (tools) { splitMenus(tools); fitOneRow(tools); }
    schedule();
  }).observe(document.body, { childList: true, subtree: true, attributes: true, attributeFilter: ['data-mode53'] });
  window.addEventListener('resize', schedule);

  // D-8: ○からのドラッグで遷移を引く
  let drag = null;
  let suppressClick = false;

  function portAt(svg, x, y) {
    let best = PORT_HIT_PX, found = null;
    for (const c of svg.querySelectorAll('.featurePort40 > circle')) {
      const r = c.getBoundingClientRect();
      const d = Math.hypot(x - r.x - r.width / 2, y - r.y - r.height / 2);
      if (d < best) { best = d; found = c; }
    }
    return found;
  }

  function clear() {
    drag?.ghost.remove();
    drag?.hover?.classList.remove('connectTarget58');
    drag = null;
  }

  document.addEventListener('pointerdown', e => {
    if (e.button !== 0 || drag) return;
    const svg = e.target.closest?.('.diagram31 svg');
    const canvas = svg?.closest('.diagramCanvas32');
    if (!svg || canvas?.dataset.mode53 !== 'edit') return;
    const port = portAt(svg, e.clientX, e.clientY);
    const from = port?.closest('[data-diagram-node31]')?.dataset.diagramNode31;
    if (!from) return;
    if (window.systems80ui?.canEdit() === false) {
      e.preventDefault();
      e.stopImmediatePropagation();
      return;
    }
    e.preventDefault();
    e.stopImmediatePropagation();   // 図の移動・範囲選択・機能の選択を始めない
    const ghost = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    for (const [k, v] of [['stroke', '#0c6680'], ['stroke-width', '2.5'], ['stroke-dasharray', '5 3'], ['fill', 'none'], ['pointer-events', 'none'], ['class', 'portGhost75']]) ghost.setAttribute(k, v);
    svg.append(ghost);
    svg.setPointerCapture?.(e.pointerId);
    drag = { svg, from, ghost, hover: null, x: e.clientX, y: e.clientY, sx: +port.getAttribute('cx'), sy: +port.getAttribute('cy') };
  }, true);

  document.addEventListener('pointermove', e => {
    if (!drag) return;
    e.stopImmediatePropagation();
    const m = drag.svg.getScreenCTM();
    if (!m) return;
    let p = new DOMPoint(e.clientX, e.clientY).matrixTransform(m.inverse());
    const target = window.workspace58?.connectionTarget(drag.svg, e.clientX, e.clientY);
    if (drag.hover !== (target?.g || null)) {
      drag.hover?.classList.remove('connectTarget58');
      drag.hover = target?.g || null;
      drag.hover?.classList.add('connectTarget58');
    }
    if (target?.port) p = target.port;
    drag.ghost.setAttribute('d', `M${drag.sx} ${drag.sy}L${p.x} ${p.y}`);
  }, true);

  document.addEventListener('pointerup', e => {
    if (!drag) return;
    e.stopImmediatePropagation();
    const { svg, from, x, y } = drag;
    const hit = document.elementFromPoint(e.clientX, e.clientY);
    const to = hit?.closest('[data-diagram-node31]')?.dataset.diagramNode31;
    const screen = hit?.closest('[data-screen40]')?.dataset.screen40 || window.workspace58?.connectionTarget(svg, e.clientX, e.clientY)?.g?.dataset.screen40;
    const moved = Math.hypot(e.clientX - x, e.clientY - y) > DRAG_MIN_PX;
    clear();
    suppressClick = true;
    setTimeout(() => { suppressClick = false; }, 100);
    if (!moved || !(screen || to) || to === from || !ready17()) return;
    // ux39 の「ドラッグで接続」と同じく、遷移の登録画面に遷移元・遷移先を入れて開く
    edgeDialog31();
    const f = $('assetForm312');
    f?._endpoint39?.from(from);
    if (screen && f?._endpoint39?.screen) f._endpoint39.screen(screen);
    else if (to) f?._endpoint39?.to(to);
  }, true);

  document.addEventListener('pointercancel', () => { if (drag) clear(); }, true);
  document.addEventListener('click', e => {
    if (!suppressClick || !e.target.closest?.('.diagram31')) return;
    e.stopImmediatePropagation();
    e.preventDefault();
  }, true);
  window.addEventListener('keydown', e => { if (e.key === 'Escape' && drag) clear(); }, true);

  // 段階1で残した課題：遷移の登録画面を開くとき、呼び出し元が遷移元・遷移先を自動で入れると、
  // それが「入力あり」と数えられ、何も入力せずに戻っても「保存していない入力があります」と出ていた。
  // 開いた直後の自動の入力（同じ処理の中で行われるもの）が済んだら、入力なしの状態に戻す
  const openEdge = edgeDialog31;
  edgeDialog31 = function (...a) {
    const r = openEdge.apply(this, a);
    const form = $('assetForm312');
    if (form?.classList.contains('edgeForm50')) queueMicrotask(() => { if ($('assetForm312') === form) assetDirty312 = false; });
    return r;
  };
})();
