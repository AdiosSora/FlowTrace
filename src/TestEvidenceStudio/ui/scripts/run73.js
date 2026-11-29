// v0.73 試験実施画面（新レイアウト）と試験番号の体系。
//
// 方針
// - 画面の見た目だけを置き換える。判定・撮影・貼り付け・DB登録・NG理由・自動送りなどの業務処理は、
//   既存の data-act と既存の id（auto26 / policy293 / phase26）をそのまま使い、既存の処理に任せる。
// - 「撮る → 判定 → 次へ」を下の操作バー1本にまとめ、次にやる1手だけを強調する。
// - 試験番号は「シナリオ番号＋実施順」（S1-02）、証跡は「試験番号＋試験内の番号」（S1-02-01）。
//   旧項番（利用者-画面-操作-試験）は分類番号として表示に残す。
//   設計中は実施順に合わせて振り直し、いずれかの試験に証跡か判定が入った時点でシナリオの番号を確定する。
//   確定後に差し込んだ試験は枝番（S1-02a）。番号は再利用しない。
// - localStorage の run73.layout が '0' のときは従来の画面を使う（切り替えは画面内から行える）。
(function () {
  'use strict';

  const FLAG = 'run73.layout';
  const { html, raw, render: draw, signal } = window.ui75;
  const ui = { q: signal(''), filter: signal('all'), menu: signal('') };
  const pad2 = n => String(n).padStart(2, '0');
  const enabled = () => { try { return localStorage.getItem(FLAG) !== '0'; } catch { return true; } };
  const setEnabled = v => { try { localStorage.setItem(FLAG, v ? '1' : '0'); } catch { /* 端末設定の保存不可時は今回だけ切り替える */ } };

  /* ===== 試験番号 ===== */
  const autoNo = (s, i) => `S${s.no}-${pad2(i + 1)}`;
  // 確定済みシナリオで番号が未付与の試験は、直前の確定番号に枝番（a〜z）を付ける
  function numberMap(s) {
    const rows = ordered(s), map = new Map();
    if (!s.lock73) { rows.forEach((q, i) => map.set(q.c.id, autoNo(s, i))); return map; }
    const used = new Set(rows.map(q => q.c.no73).filter(Boolean));
    let base = `S${s.no}-00`;
    for (const q of rows) {
      if (q.c.no73) { base = q.c.no73.replace(/[a-z]+$/, ''); map.set(q.c.id, q.c.no73); continue; }
      let k = 0, no;
      do { no = base + String.fromCharCode(97 + k++); } while (used.has(no) && k < 26);
      used.add(no); map.set(q.c.id, no);
    }
    return map;
  }
  // 着手したら確定する。データを変えたときだけ true を返す
  function settleNumbers(s) {
    const rows = ordered(s);
    let changed = false;
    if (!s.lock73) {
      if (!rows.some(q => executed17(q.c))) return false;
      rows.forEach((q, i) => { if (!q.c.no73) q.c.no73 = autoNo(s, i); });
      s.lock73 = true;
      return true;
    }
    const map = numberMap(s);
    for (const q of rows) {
      if (!q.c.no73 && executed17(q.c)) { q.c.no73 = map.get(q.c.id); changed = true; }
    }
    return changed;
  }
  function testNo(c, s = S()) { return numberMap(s).get(c.id) || ''; }
  window.testNo73 = testNo;
  window.evidenceNo73 = (c, z, s = S()) => `${testNo(c, s)}-${pad2(z.n)}`;
  // v0.75 段階7: 試験実施以外の画面（シナリオ設計・品質確認・Excel 出力・取り込み）にも新しい番号を出す。
  // 旧項番（q.num）は分類番号として括弧で添える。保存データには何も足さない（no73 / lock73 は v0.73 からあるもの）。
  window.testLabel75 = q => { const n = q?.c ? testNo(q.c, q.s) : ''; return n ? `${n}（${q.num}）` : q?.num || ''; };
  // 取り込みで受け付ける番号の書き方: 旧項番「1-2-1-1」、出力した「S1-02（1-2-1-1）」、Excel のセル内改行「S1-02\n1-2-1-1」。
  // どれも分類番号（旧項番）を返す。新しい番号だけでは階層が分からないので、そのまま返して呼び出し元の検査に任せる
  const COMBINED = /^S\d+-\d+[a-z]*\s*[（(\n]\s*([1-9]\d*(?:-[1-9]\d*){3})\s*[)）]?$/;
  window.classNo75 = v => { const t = String(v ?? '').trim(), m = t.match(COMBINED); return m ? m[1] : t; };

  /* ===== 状態 ===== */
  const started = c => c.shots.length > 0 || c.expected.some(e => e.result);
  const statusKey = c => {
    const s = state(c);
    if (s === 'OK') return 'ok';
    if (s === 'NG') return 'ng';
    if (s === '保留') return 'hold';
    return started(c) ? 'part' : 'none';
  };
  const STATUS_LABEL = { ok: 'OK', ng: 'NG', hold: '保留', part: '判定中', none: '未判定' };
  const STATUS_ICON = { ok: 'check', ng: 'close', hold: 'hold', part: '', none: '' };
  const judged = c => ['ok', 'ng', 'hold'].includes(statusKey(c));
  const lacking = c => started(c) && !evidenceOK13(c);
  const FILTERS = [['all', 'すべて', 'list'], ['todo', '未判定', 'un'], ['ng', 'NG', 'ng'], ['hold', '保留', 'hold'], ['lack', '証跡不足', 'warning']];
  function matches(q, no, f, query) {
    const k = statusKey(q.c);
    if (f === 'todo' && judged(q.c)) return false;
    if ((f === 'ng' || f === 'hold') && k !== f) return false;
    if (f === 'lack' && !lacking(q.c)) return false;
    if (!query) return true;
    const text = [no, q.num, q.a.name, q.b.name, q.g.name, q.c.name, q.c.action].join(' ').toLowerCase();
    return text.includes(query.toLowerCase());
  }
  /* ===== 描画（v0.75 段階4: Preact の部品） ===== */
  // 画面の要素・class・data-act は v0.73 の HTML と同じにしている。判定・撮影などの処理は既存の data-act の処理に任せる。
  // 検索・絞り込み・メニューの開閉は signals で持ち、その部品だけを描き直す（入力中のフォーカスやスクロールが崩れない）。
  const ic = name => raw(I(name));
  const countOf = (rows, k) => rows.filter(q => statusKey(q.c) === k).length;

  function StatusDot({ c }) {
    const k = statusKey(c);
    return html`<span class=${`r73-st ${k}`} title=${STATUS_LABEL[k]}>${STATUS_ICON[k] ? ic(STATUS_ICON[k]) : ''}<span class="r73-sr">${STATUS_LABEL[k]}</span></span>`;
  }
  function ResultBadge({ e }) {
    if (!e.result) return html`<span class="r73-badge none">未判定</span>`;
    const k = e.result === 'OK' ? 'ok' : e.result === 'NG' ? 'ng' : 'hold';
    return html`<span class=${`r73-badge ${k}`}>${ic(STATUS_ICON[k])}${e.result}</span>`;
  }

  function List({ rows, map, c }) {
    const done = rows.filter(q => judged(q.c)).length;
    const allDone = rows.length > 0 && done === rows.length;
    const allOk = allDone && countOf(rows, 'ok') === rows.length;
    const width = k => rows.length ? countOf(rows, k) / rows.length * 100 : 0;
    const filterCount = {
      all: rows.length, todo: rows.filter(q => !judged(q.c)).length,
      ng: countOf(rows, 'ng'), hold: countOf(rows, 'hold'), lack: rows.filter(q => lacking(q.c)).length,
    };
    const filter = ui.filter.value, query = ui.q.value;
    const visible = rows.filter(q => q.c === c || matches(q, map.get(q.c.id), filter, query));
    return html`
      <div class=${`r73-listhead${allDone ? ' ft-alldone' : ''}${allOk ? ' ft-allok' : ''}`}>
        <div class="r73-lhrow">${allDone ? html`<span class="ft-done-badge" aria-hidden="true"><svg viewBox="0 0 16 16"><path d="M3.5 8.5l3 3 6-7"/></svg></span>` : ''}<b class="r73-lhtitle">試験</b><span class="r73-lhcount">${`${done} / ${rows.length} 判定済み`}</span></div>
        <div class="r73-prog" aria-hidden="true"><i class="ok" style=${`width:${width('ok')}%`}></i><i class="ng" style=${`width:${width('ng')}%`}></i><i class="hold" style=${`width:${width('hold')}%`}></i></div>
        ${allDone ? html`<div class="ft-done-msg" role="status">${`全 ${rows.length} 件 済み`}</div>` : ''}
        <label class="r73-search">${ic('search')}<span class="r73-sr">試験を検索</span><input id="r73q" value=${query} placeholder="番号・担当・操作で検索" autocomplete="off" onInput=${e => { ui.q.value = e.currentTarget.value; }}/></label>
        <div class="r73-chips" role="group" aria-label="絞り込み">${FILTERS.map(([k, l, icon]) => html`<button type="button" class="r73-chip" data-r73f=${k} aria-pressed=${String(filter === k)}>${ic(icon)}${`${l} ${filterCount[k]}`}</button>`)}</div>
      </div>
      <div class="r73-rows" id="r73rows">${visible.length ? visible.map(q => html`
        <button type="button" class="r73-row" data-act="select" data-id=${q.c.id} data-k75=${`row-${q.c.id}`} key=${q.c.id} aria-current=${String(q.c === c)}>
          <${StatusDot} c=${q.c}/>
          <span><span class="r73-meta">${`${map.get(q.c.id)}・${q.a.name}`}${lacking(q.c) ? html`<span class="r73-lack">証跡不足</span>` : ''}</span>
          <span class="r73-name" title=${q.c.action || q.c.name}>${q.c.action || q.c.name}</span></span>
        </button>`) : html`<div class="r73-empty">条件に合う試験はありません</div>`}</div>`;
  }

  function Check({ c, i, no }) {
    const e = c.expected[i], sel = i === (c.focus || 0), d = proofDetail293(c, i);
    const ev = d.good
      ? html`<span class="r73-badge none">${`証跡 ${d.linked.length}`}</span>`
      : html`<span class="r73-badge warn">${`証跡 ${d.linked.length}・不足`}</span>`;
    const reason = e.reason25?.reason ? html`<span class="r73-reason">${`理由：${e.reason25.reason}`}</span>` : '';
    const ocr = sel ? window.ocr75?.hint(c, i) : null;
    const suggest = ocr ? html`<div class="r73-ocr" role="status" key="ocr">${ic('check')}<span>${`画面の文字に${ocr.map(p => `「${p}」`).join('')}が見つかりました。OK にしますか？`}</span>
        <button type="button" class="r73-btn s" data-act="judge26" data-index=${i} data-result="OK">OK にする</button></div>` : '';
    const body = sel ? html`<div class="r73-ev">${suggest}<div class="r73-gallery">${d.linked.map(z => html`
        <button type="button" class="r73-shot" data-act="editShot" data-n=${z.n} data-k75=${`shot-${z.n}`} key=${`shot-${z.n}`} title=${`${no}-${pad2(z.n)} を開いて注釈を編集`}>
          ${raw(shotPreview(z))}<span class="r73-cap">${`${no}-${pad2(z.n)}${z.kind === 'table' ? '・表' : ''}`}</span></button>`)}
        <div class=${`r73-drop ${d.good ? '' : 'need'}`} id="r73drop" key="drop">${ic('upload')}
          <span>${d.good ? '' : html`<b>証跡が必要です</b><br/>`}${HOST ? 'F8 撮影' : '撮影'}・Ctrl+V 貼り付け<br/>または画像をドロップ</span></div>
      </div></div>` : '';
    return html`<section class="r73-check" aria-current=${String(sel)} data-k75=${`check-${i}`}>
      <button type="button" class="r73-checktop" data-act="check26" data-index=${i} aria-expanded=${String(sel)}>
        <span class="r73-checkno">${i + 1}</span><span class="r73-checktext">${e.text}</span>${ev}<${ResultBadge} e=${e}/>${reason}
      </button>${body}</section>`;
  }

  function Head({ c }) {
    return html`<div class="r73-head">
        <h1>${c.action || c.name}</h1>
        <button type="button" class="r73-btn s ghost icon" data-r73menu="test" aria-label="この試験の操作" title="この試験の操作">${ic('more')}</button>
        ${ui.menu.value === 'test' ? html`<${Menu} kind="test"/>` : ''}
      </div>`;
  }

  function Work({ s, rows, map, x }) {
    const c = x.node, idx = rows.findIndex(q => q.c === c), no = map.get(c.id);
    const prev = rows[idx - 1], next = rows[idx + 1];
    const loose = c.shots.filter(z => !c.expected.some(e => e.links.includes(z.id)));
    const pre = [s.pre, c.condition].filter(Boolean).join(' ／ ');
    const phase = c.phases.length > 1
      ? html`<label class="r73-phase">工程 <select id="phase26" aria-label="登録工程">${c.phases.map((p, j) => html`<option value=${j} selected=${j === c.phase}>${p.name}</option>`)}</select></label>` : '';
    return html`
      <div class="r73-crumb">
        ${prev ? html`<button type="button" data-act="select" data-id=${prev.c.id} aria-label=${`前の試験 ${map.get(prev.c.id)}`}>${ic('left')}${map.get(prev.c.id)}</button>` : ''}
        <span class="r73-here" title=${`分類番号（旧項番）${x.num}`}>${no}</span>
        ${next ? html`<button type="button" data-act="select" data-id=${next.c.id} aria-label=${`次の試験 ${map.get(next.c.id)}`}>${map.get(next.c.id)}${ic('right')}</button>` : ''}
        ${window.trace75 ? html`<${window.trace75.Mini} x=${x}/>` : ''}
        <span class="r73-pos">${`${idx + 1} / ${rows.length}`}</span>
      </div>
      <${Head} c=${c}/>
      <div class="r73-who">
        <span>${ic('user')}${x.parents[0].name}</span><span>${ic('screen')}${x.parents[1].name}</span><span>${ic('edit')}${x.parents[2].name}</span>${phase}
      </div>
      <details class="r73-card r73-pre"><summary>${ic('right')}<b>前提・テストデータ</b><span class="r73-peek">${pre || s.data || '指定なし'}</span></summary>
        <dl><dt>前提条件</dt><dd>${pre || '指定なし'}</dd><dt>テストデータ</dt><dd>${s.data || '指定なし'}</dd>
        <dt>試験名</dt><dd>${c.name}</dd><dt>分類番号</dt><dd>${`${x.num}（利用者-画面-操作-試験。旧項番）`}</dd></dl></details>
      <h2 class="r73-sectitle">確認すること <span>選ぶと証跡が開きます。[ と ] で切り替え</span></h2>
      <div class="r73-checks">${c.expected.length ? c.expected.map((e, i) => html`<${Check} c=${c} i=${i} no=${no} key=${`check-${i}`}/>`) : html`<p class="r73-empty">確認観点がありません。シナリオ設計で追加してください。</p>`}</div>
      ${loose.length ? html`<p class="r73-loose">${`どの確認にも関連付いていない証跡が ${loose.length} 件あります。`}<button type="button" data-act="manage27">証跡を管理</button></p>` : ''}`;
  }

  function Act({ c, rows }) {
    const f = c.focus || 0, e = c.expected[f], d = e ? proofDetail293(c, f) : null;
    let step = 'none', hint = '';
    if (!e) hint = '確認観点がありません';
    else if (!d.good && !e.result) { step = 'capture'; hint = 'まず証跡を撮影'; }
    else if (!e.result) { step = 'judge'; hint = '結果を判定'; }
    else { step = 'next'; hint = f < c.expected.length - 1 ? '次の確認へ' : '次の試験へ'; }
    const judgeBtn = (r, key, icon) => html`<button type="button" class=${`r73-btn l r73-j ${r === 'OK' ? 'ok' : r === 'NG' ? 'ng' : 'hold'} ${e?.result === r ? 'on' : ''} ${step === 'judge' && r === 'OK' ? 'focus' : ''}`} data-act="judge26" data-index=${f} data-result=${r} disabled=${!e} aria-pressed=${String(e?.result === r)}>${ic(icon)}${r}<kbd>${key}</kbd></button>`;
    const pos = rows.findIndex(q => q.c === c);
    const nextAct = e?.result && f < c.expected.length - 1
      ? { 'data-act': 'check26', 'data-index': f + 1, disabled: false }
      : { 'data-act': 'next', 'data-index': undefined, disabled: pos >= rows.length - 1 };
    const menu = ui.menu.value;
    return html`
      <div class="r73-grp" aria-label="証跡">
        <button type="button" class=${`r73-btn l ${step === 'capture' ? 'primary' : ''}`} data-act="capture26" title=${HOST ? `画面を撮影（F8・${CAPTURE_MODES75[captureMode75()]}）` : '画面を撮影（F8）'}>${ic('camera')}${HOST ? '撮影' : '模擬撮影'}<kbd>F8</kbd></button>
        <button type="button" class="r73-btn l" data-act="paste26" title="クリップボードから貼り付け（Ctrl+V）">${ic('copy')}<span class="r73-lbl">貼り付け</span></button>
        <button type="button" class="r73-btn l icon" data-r73menu="ev" aria-label="その他の証跡" title="その他の証跡（DB・表、画像ファイル、遷移先、管理）">${ic('more')}</button>
      </div>
      <span class="r73-sep"></span>
      <div class="r73-grp r73-judge" aria-label="判定">${judgeBtn('OK', '1', 'check')}${judgeBtn('NG', '2', 'close')}${judgeBtn('保留', '3', 'hold')}</div>
      <div class="r73-grp r73-push">
        <span class="r73-hint">${hint}</span>
        <button type="button" class="r73-btn l icon" data-act="prev" disabled=${pos <= 0} title="前の試験（K）" aria-label="前の試験">${ic('left')}</button>
        <button type="button" class=${`r73-btn l ${step === 'next' ? 'primary' : ''}`} ...${nextAct} title="次へ（J）">次へ${ic('right')}<kbd>J</kbd></button>
        <button type="button" class="r73-btn l icon ghost" data-r73menu="set" aria-label="実施設定" title="実施設定">${ic('settings')}</button>
      </div>${menu === 'ev' || menu === 'set' ? html`<${Menu} kind=${menu}/>` : ''}`;
  }

  function Menu({ kind }) {
    const item = (act, icon, label, key = '') => html`<button type="button" data-act=${act}>${ic(icon)}${label}${key ? html`<span class="r73-k">${key}</span>` : ''}</button>`;
    if (kind === 'ev') return html`<div class="r73-menu up" role="menu"><div class="r73-mcap">証跡を追加</div>
      ${item('data26', 'db', 'DB・表を登録（更新前後）', 'B')}${item('pickImage', 'image', '画像ファイルを選ぶ')}${item('transition13', 'arrow', '遷移先を撮影', 'Ctrl+Shift+F8')}
      ${HOST ? html`<label>撮影する範囲<select id="captureMode75" aria-label="撮影する範囲">${Object.entries(CAPTURE_MODES75).map(([v, t]) => html`<option value=${v} selected=${captureMode75() === v}>${t}</option>`)}</select></label>` : ''}
      <hr/>${item('manage27', 'list', '証跡を管理（並べ替え・削除）')}</div>`;
    if (kind === 'test') return html`<div class="r73-menu down" role="menu">
      ${item('runLanes31', 'flow', '業務遷移図で位置を見る')}${item('fullFlow293', 'route', 'シナリオ全体の流れ')}
      ${item('queue26', 'right', '次の対象へ（巡回条件）', 'U')}${item('retake', 'clock', '再試験を開始')}
      ${currentCase()?.history?.length ? item('retest29', 'compare', '前回の証跡と比べる') : ''}
      ${HOST ? html`<hr/>${item('nativeMini', 'screen', 'ミニコントローラーで続ける')}` : ''}</div>`;
    if (kind === 'set') {
      const policy = D.judgePolicy293 || 'standard';
      return html`<div class="r73-menu up right" role="menu"><div class="r73-mcap">実施設定（この端末）</div>
      <label>判定後の移動<select id="auto26" aria-label="判定後の移動">
        <option value="off" selected=${prefs26.auto === 'off'}>移動しない</option>
        <option value="check" selected=${prefs26.auto === 'check'}>次の未判定確認</option>
        <option value="case" selected=${prefs26.auto === 'case'}>次の未判定確認・試験</option></select></label>
      <label>証跡不足のOK<select id="policy293" aria-label="証跡不足時の判定">
        <option value="strict" selected=${policy === 'strict'}>OKにできない</option>
        <option value="standard" selected=${policy === 'standard'}>確認してOK</option>
        <option value="relaxed" selected=${policy === 'relaxed'}>そのままOK</option></select></label>
      <hr/>${item('keys26', 'keyboard', '操作キーの一覧', '?')}
      <button type="button" data-r73legacy="1">${ic('back')}従来の画面で表示</button></div>`;
    }
    return '';
  }

  // 撮影する範囲の切り替え（端末の設定。試験データは変えない）
  document.addEventListener('change', ev => {
    if (ev.target?.id !== 'captureMode75') return;
    if (setCaptureMode75(ev.target.value)) notify(`撮影する範囲を「${CAPTURE_MODES75[ev.target.value]}」にしました。`);
  });

  function Run({ s, rows, map, x }) {
    return html`
        <aside class="r73-list" aria-label="試験一覧"><${List} rows=${rows} map=${map} c=${x.node}/></aside>
        <section class="r73-work" aria-label="試験の実施">
          <div class="r73-scroll"><div class="r73-in"><${Work} s=${s} rows=${rows} map=${map} x=${x}/></div></div>
          <div class="r73-act"><${Act} c=${x.node} rows=${rows}/></div>
        </section>`;
  }

  function paint() {
    const main = $('main'), s = S();
    if (settleNumbers(s)) save();
    const rows = ordered(s), map = numberMap(s);
    let x = find(selection);
    if (!x || x.level !== 3) { selection = rows[0]?.c.id; x = find(selection); }
    document.body.classList.add('run73-on');
    if (!x) {
      main.innerHTML = '<div class="run73"><div class="r73-empty big">試験がありません。シナリオ設計で試験を作成してください。</div></div>';
      return;
    }
    const keepList = scroll75?.list ?? $('r73rows')?.scrollTop, keepWork = scroll75?.work ?? main.querySelector('.r73-scroll')?.scrollTop, sameCase = main.dataset.r73case === x.node.id;
    scroll75 = null;
    main.dataset.r73case = x.node.id;
    // 部品の入れ物（#run73）は作り直さない。Preact が前に描いた要素と比べて、変わったところだけを書き換える
    if (!root75) { root75 = document.createElement('div'); root75.className = 'run73'; root75.id = 'run73'; }
    main.replaceChildren(root75);
    draw(html`<${Run} s=${s} rows=${rows} map=${map} x=${x}/>`, root75);
    listMotion();
    fitHeight();
    if (keepList != null) $('r73rows').scrollTop = keepList;
    if (sameCase && keepWork != null) main.querySelector('.r73-scroll').scrollTop = keepWork;
    $('r73rows').querySelector('[aria-current=true]')?.scrollIntoView({ block: 'nearest' });
  }

  // 一覧の出入り・並べ替えに AutoAnimate を付ける。証跡の追加は motion74 の弾む動きがあるので、追加の動きは付けない
  let root75 = null, scroll75 = null;
  function listMotion() {
    const A = window.motion75?.animateList;
    if (!A) return;
    A($('r73rows'));
    A(root75.querySelector('.r73-checks'));
    const gallery = root75.querySelector('.r73-gallery');
    if (gallery) A(gallery, { animations: { add: false } });
  }

  function fitHeight() {
    const root = $('run73');
    if (!root) return;
    const top = root.getBoundingClientRect().top + window.scrollY;
    root.style.height = `calc(100dvh - ${Math.max(0, Math.round(top))}px)`;
  }

  function legacyButton() {
    const main = $('main');
    if (page !== 'run' || $('r73Switch')) return;
    main.insertAdjacentHTML('afterbegin', `<div class="r73-switchbar"><span>従来の試験実施画面を表示しています。</span><button type="button" id="r73Switch" class="r73-switch" data-r73legacy="0">${I('fit')}新しい実施画面に切り替え</button></div>`);
  }

  /* ===== 既存の render への接続 ===== */
  const baseRender = render;
  render = function (...args) {
    // 元の render が main を書き換える前に、スクロール位置を控える（書き換えのあと、外した要素からは読めない）
    if (root75?.isConnected) scroll75 = { list: $('r73rows')?.scrollTop, work: root75.querySelector('.r73-scroll')?.scrollTop };
    const result = baseRender.apply(this, args);
    try {
      if (page === 'run' && enabled()) paint();
      else {
        document.body.classList.remove('run73-on');
        ui.menu.value = '';
        if (page === 'run') legacyButton();
      }
    } catch (err) {
      console.error('run73', err);
      setEnabled(false);
      notify('新しい実施画面を表示できなかったため、従来の画面に戻しました');
      baseRender.apply(this, args);
    }
    return result;
  };

  /* ===== 操作 ===== */
  document.addEventListener('click', e => {
    if (!document.body.classList.contains('run73-on') && !e.target.closest('#r73Switch')) return;
    const t = e.target;
    const sw = t.closest('[data-r73legacy]');
    if (sw) { setEnabled(sw.dataset.r73legacy === '0'); ui.menu.value = ''; render(); return; }
    // 絞り込みとメニューは signals を変えるだけ。読んでいる部品だけが描き直される
    const chip = t.closest('[data-r73f]');
    if (chip) { ui.filter.value = chip.dataset.r73f; return; }
    const opener = t.closest('[data-r73menu]');
    if (opener) { ui.menu.value = ui.menu.value === opener.dataset.r73menu ? '' : opener.dataset.r73menu; return; }
    if (ui.menu.value && !t.closest('.r73-menu select, .r73-menu label')) ui.menu.value = '';
  }, true);

  // 検索欄の入力は、部品の onInput が ui.q を変える（一覧の部品だけが描き直され、欄のフォーカスとカーソルはそのまま）

  // 証跡の領域へ画像をドロップしたら、既存の「画像ファイルを選ぶ」と同じ経路で登録する
  document.addEventListener('dragover', e => { const d = e.target.closest?.('#r73drop'); if (d) { e.preventDefault(); d.classList.add('over'); } });
  document.addEventListener('dragleave', e => { e.target.closest?.('#r73drop')?.classList.remove('over'); });
  document.addEventListener('drop', e => {
    const d = e.target.closest?.('#r73drop');
    if (!d) return;
    e.preventDefault();
    d.classList.remove('over');
    const input = $('imageFile'), files = e.dataTransfer?.files;
    if (!input || !files?.length) return;
    const dt = new DataTransfer();
    [...files].filter(f => f.type.startsWith('image/')).slice(0, 1).forEach(f => dt.items.add(f));
    if (!dt.files.length) { notify('画像ファイルをドロップしてください'); return; }
    input.files = dt.files;
    input.dispatchEvent(new Event('change', { bubbles: true }));
  });

  // キー操作。入力中・ダイアログ・画像編集中・IME変換中は何もしない
  const typing = el => !!el?.closest?.('input,textarea,select,[contenteditable]');
  window.addEventListener('keydown', e => {
    if (!document.body.classList.contains('run73-on') || page !== 'run') return;
    if (e.isComposing || e.keyCode === 229 || dlg.open || !$('editorOverlay').hidden) return;
    if (e.key === 'Escape' && ui.menu.value) { ui.menu.value = ''; return; }
    if (typing(e.target) || e.ctrlKey || e.metaKey || e.altKey) return;
    const c = currentCase();
    if (!c) return;
    const f = c.focus || 0;
    const click = sel => { const b = $('run73')?.querySelector(sel); if (b && !b.disabled) b.click(); };
    const keys = {
      '1': () => click('.r73-judge [data-result="OK"]'),
      '2': () => click('.r73-judge [data-result="NG"]'),
      '3': () => click('.r73-judge [data-result="保留"]'),
      j: () => click('.r73-push [title^="次へ"]'),
      k: () => click('.r73-push [data-act="prev"]'),
      '[': () => { if (f > 0) action({ dataset: { act: 'check26', index: String(f - 1) } }); },
      ']': () => { if (f < c.expected.length - 1) action({ dataset: { act: 'check26', index: String(f + 1) } }); },
      u: () => action({ dataset: { act: 'queue26' } }),
      b: () => action({ dataset: { act: 'data26' } }),
      '/': () => $('r73q')?.focus(),
      '?': () => action({ dataset: { act: 'keys26' } }),
    };
    const run = keys[e.key.toLowerCase()] || keys[e.key];
    if (!run) return;
    e.preventDefault();
    e.stopImmediatePropagation();
    run();
  }, true);

  window.addEventListener('resize', () => { if (document.body.classList.contains('run73-on')) fitHeight(); });
})();
