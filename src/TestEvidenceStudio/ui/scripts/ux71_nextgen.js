/* v0.72: Next-Gen Workflow Engine (100% SVG-Unified, Zero Emojis, Clean Command Palette)
 * 1. Future-sharing foundation (UUID + updatedAt/By + SHA-256 content-addressed image index)
 * 2. Visual Business Flow Builder (Select from Screen Diagram + Non-system/Mail/Batch/File/API/DB steps)
 * 3. Raycast/cmdk-grade Command Palette + Interactive Tutorial Launcher
 * 4. Zero-Friction Evidence Capture (Edit-Skip toggle, Auto-OK, Drag&Drop, Editor 1-5/Ctrl+S shortcuts)
 * 5. First-Class Tabular Bulk Test Design (Tabulator grid28 promotion)
 * 6. Sonner-Style Stacked Desktop Notifications with Action Buttons
 */
(() => {
  'use strict';

  const qs = (s, r = document) => r.querySelector(s);
  const qsa = (s, r = document) => [...r.querySelectorAll(s)];
  const UNKNOWN_ACTOR75 = '未指定（遷移定義）';
  const E = (tag, text, cls) => {
    const e = document.createElement(tag);
    if (text != null) e.textContent = text;
    if (cls) e.className = cls;
    return e;
  };

  /* =========================================================================
     0. Unified Lucide-Compatible SVG Icon Registry (Zero Emojis)
     ========================================================================= */
  const EXTRA_SVG = {
    mail: '<rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>',
    plug: '<path d="M12 22v-5"/><path d="M9 8V2"/><path d="M15 8V2"/><path d="M18 8v5a4 4 0 0 1-4 4h-4a4 4 0 0 1-4-4V8Z"/>',
    fileOut: '<path d="M14 2v4a2 2 0 0 0 2 2h4"/><path d="M4 7V4a2 2 0 0 1 2-2h9l5 5v13a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2v-3"/><path d="M2 12h10"/><path d="m9 9 3 3-3 3"/>',
    fileIn: '<path d="M14 2v4a2 2 0 0 0 2 2h4"/><path d="M4 7V4a2 2 0 0 1 2-2h9l5 5v13a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2v-3"/><path d="M12 12H2"/><path d="m5 9-3 3 3 3"/>',
    cpu: '<rect width="16" height="16" x="4" y="4" rx="2"/><rect width="6" height="6" x="9" y="9" rx="1"/><path d="M15 2v2"/><path d="M15 20v2"/><path d="M2 15h2"/><path d="M2 9h2"/><path d="M20 15h2"/><path d="M20 9h2"/><path d="M9 2v2"/><path d="M9 20v2"/>',
    book: '<path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H19a1 1 0 0 1 1 1v18a1 1 0 0 1-1 1H6.5a1 1 0 0 1 0-5H20"/>',
    zap: '<path d="M4 14a1 1 0 0 1-.78-1.63l9.9-10.2a.5.5 0 0 1 .86.46l-1.92 6.02A1 1 0 0 0 13 10h7a1 1 0 0 1 .78 1.63l-9.9 10.2a.5.5 0 0 1-.86-.46l1.92-6.02A1 1 0 0 0 11 14z"/>',
    layers: '<path d="m12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83Z"/><path d="m22 17.65-9.17 4.16a2 2 0 0 1-1.66 0L2 17.65"/><path d="m22 12.65-9.17 4.16a2 2 0 0 1-1.66 0L2 12.65"/>',
    grid: '<rect width="7" height="7" x="3" y="3" rx="1"/><rect width="7" height="7" x="14" y="3" rx="1"/><rect width="7" height="7" x="14" y="14" rx="1"/><rect width="7" height="7" x="3" y="14" rx="1"/>',
    command: '<path d="M15 6v12a3 3 0 1 0 3-3H6a3 3 0 1 0 3 3V6a3 3 0 1 0-3 3h12a3 3 0 1 0-3-3"/>',
    sparkle: '<path d="M9.937 15.5A2 2 0 0 0 8.5 14.063l-6.135-1.582a.5.5 0 0 1 0-.962L8.5 9.936A2 2 0 0 0 9.937 8.5l1.582-6.135a.5.5 0 0 1 .963 0L14.063 8.5A2 2 0 0 0 15.5 9.937l6.135 1.581a.5.5 0 0 1 0 .964L15.5 14.063a2 2 0 0 0-1.437 1.437l-1.582 6.135a.5.5 0 0 1-.963 0z"/>',
    report: '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/><path d="M8 13h8"/><path d="M8 17h5"/><path d="M8 9h2"/>',
    uploadCloud: '<path d="M12 13v8"/><path d="m8 17 4-4 4 4"/><path d="M4 14.899A7 7 0 1 1 15.71 8h1.79a4.5 4.5 0 0 1 2.5 8.242"/>',
    db: '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5v14a9 3 0 0 0 18 0V5"/><path d="M3 12a9 3 0 0 0 18 0"/>',
    circle: '<circle cx="12" cy="12" r="9"/>',
    alertCircle: '<circle cx="12" cy="12" r="10"/><path d="M12 8v4"/><path d="M12 16h.01"/>'
  };

  function svgEl(name, cls = '') {
    const geom = (window.lucide60 && window.lucide60[name]) || EXTRA_SVG[name] || (window.lucide60 && window.lucide60.info) || EXTRA_SVG.circle;
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('viewBox', '0 0 24 24');
    svg.setAttribute('aria-hidden', 'true');
    svg.setAttribute('class', `ico71 ${cls}`.trim());
    svg.innerHTML = geom;
    return svg;
  }

  function iconBtn(iconName, label, cls = 'small', onClick = null) {
    const b = E('button', null, cls);
    b.type = 'button';
    if (iconName) b.append(svgEl(iconName, 'sm71'));
    if (label) b.append(E('span', label));
    if (onClick) b.onclick = onClick;
    return b;
  }

  /* =========================================================================
     Step Kind Definitions (All SVG icon keys, zero emojis)
     ========================================================================= */
  const STEP_KINDS = [
    { id: 'screen',   icon: 'screen',  label: '画面操作',         color: '#365f9d', defaultKind: 'image', defaultTarget: '対象画面',       defaultFeature: '画面操作',   desc: '登録済み画面・機能に対するユーザー操作',             sampleOp: '画面で入力して登録ボタンを押す',         sampleCheck: '登録完了メッセージが表示されること' },
    { id: 'manual',   icon: 'user',    label: 'システム外業務',   color: '#7c3aed', defaultKind: 'none',  defaultTarget: 'システム外業務', defaultFeature: '手動確認',   desc: '電話や口頭での連絡・紙の記録・郵送・目視確認など',       sampleOp: '図鑑と実物を並べて、葉の形を目で見て確かめる', sampleCheck: '葉の形の特徴が合っていること' },
    { id: 'mail',     icon: 'mail',    label: 'メール送受信',     color: '#0284c7', defaultKind: 'image', defaultTarget: 'メール通知',     defaultFeature: '送受信確認', desc: '自動通知メール受信・手動メール送信・本文/添付確認', sampleOp: '通知メールの受信を確認する',             sampleCheck: '宛先・件名・本文が仕様通りであること' },
    { id: 'batch',    icon: 'cpu',     label: 'バッチ処理',       color: '#d97706', defaultKind: 'text',  defaultTarget: '夜間バッチ',     defaultFeature: 'ジョブ実行', desc: '日次/月次バッチ起動・定期実行・終了コード/ログ確認', sampleOp: '対象バッチを実行し正常終了を確認する',   sampleCheck: '終了コード0で対象件数が処理されること' },
    { id: 'file_out', icon: 'fileOut', label: '外部ファイル出力', color: '#0f766e', defaultKind: 'file',  defaultTarget: '外部ファイル',   defaultFeature: '出力',       desc: 'CSV/TSV/Excel/連携ファイルのエクスポート確認',      sampleOp: '連携ファイルを出力する',                 sampleCheck: 'レイアウト・文字コード・件数が正しいこと' },
    { id: 'file_in',  icon: 'fileIn',  label: '外部ファイル取込', color: '#0d9488', defaultKind: 'image', defaultTarget: '外部ファイル',   defaultFeature: '取込',       desc: 'CSV/Excel等のアップロード・一括インポート処理',     sampleOp: '外部ファイルを選択して取り込む',         sampleCheck: 'エラーなく全件取り込まれること' },
    { id: 'api',      icon: 'plug',    label: 'API・外部連携',    color: '#4f46e5', defaultKind: 'text',  defaultTarget: '外部API連携',    defaultFeature: '電文送受信', desc: 'REST/Webhook/外部サービスへの送信・応答確認',       sampleOp: '外部連携APIを呼び出しレスポンスを確認する', sampleCheck: 'HTTP 200で期待する値が返却されること' },
    { id: 'db',       icon: 'db',      label: 'DB確認',           color: '#059669', defaultKind: 'table', defaultTarget: 'データベース',   defaultFeature: 'テーブル確認', desc: 'テーブル登録・更新・削除結果のSQL/TSV検証',        sampleOp: '対象テーブルを検索して更新内容を確認する', sampleCheck: '対象レコードが期待値に更新されていること' },
    { id: 'report',   icon: 'report',  label: '帳票出力',         color: '#be123c', defaultKind: 'image', defaultTarget: '帳票出力',       defaultFeature: 'PDF/印刷',   desc: '観察しおり・季節のまとめ・PDF帳票の出力内容確認',             sampleOp: '帳票を出力し記載内容を確認する',         sampleCheck: '呼び名・写真・日付が正しく印字されること' }
  ];
  const KIND_MAP = new Map(STEP_KINDS.map(k => [k.id, k]));

  function inferStepKind(d) {
    if (d?.stepKind71 && KIND_MAP.has(d.stepKind71)) return d.stepKind71;
    const text = `${d?.target || ''} ${d?.feature || ''} ${d?.action || ''}`;
    if (/システム外|手動|電話|承認|郵送|口頭|目視/.test(text)) return 'manual';
    if (/メール|mail|通知送信/i.test(text)) return 'mail';
    if (/バッチ|ジョブ|batch|夜間/i.test(text)) return 'batch';
    if (/ファイル.*出力|CSV出力|エクスポート|export/i.test(text)) return 'file_out';
    if (/ファイル.*取込|インポート|アップロード|import/i.test(text)) return 'file_in';
    if (/API|連携|webhook/i.test(text)) return 'api';
    if (/DB|テーブル|SQL/i.test(text)) return 'db';
    if (/帳票|しおり|レポート|PDF|印刷/i.test(text)) return 'report';
    return 'screen';
  }

  /* =========================================================================
     1. Future-Sharing Foundation (UUID, updatedAt/By, SHA-256 Image Hash Index)
     ========================================================================= */
  function genUUID() {
    if (window.crypto?.randomUUID) return window.crypto.randomUUID();
    return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, c => {
      const r = (Math.random() * 16) | 0;
      return (c === 'x' ? r : (r & 0x3) | 0x8).toString(16);
    });
  }

  function currentUserLabel() {
    return (typeof D !== 'undefined' && (D?.project42?.author || D?.author)) || 'ローカル端末';
  }

  // v0.75: 各データの「前回見た中身」を覚えておき、保存のときに中身が変わったものだけ更新日時を進める。
  // 覚えるだけでデータには書き込まない（画面を開いただけでデータが変わらないようにする）
  const META_KEYS = new Set(['uuid71', 'updatedAt71', 'updatedBy71', 'sha256_71', 'byteSize71']);
  const lastSig = new WeakMap();
  function signature(obj, skipKeys) {
    try {
      return JSON.stringify(obj, (k, v) => {
        if (META_KEYS.has(k) || skipKeys?.has(k)) return undefined;
        if (k === 'imageData') return typeof v === 'string' ? v.length + ':' + v.slice(-64) : v;
        return v;
      });
    } catch { return ''; }
  }
  // シナリオは子（担当・試験）の中身を含めない。試験の変更は試験の更新日時に出す
  const OWN_ONLY = new Set(['actors']);
  // プロジェクト全体は、再開位置（どの画面を開いていたか）と画像の集計を除いた中身で比べる。
  // 再開位置は「続きから再開」のためにデータに残すが、画面を移っただけで更新日時は進めない
  const PROJECT_SKIP = new Set(['resume', 'resume25', 'blobIndex71']);
  function skipFor(obj) {
    if (typeof D !== 'undefined' && obj === D) return PROJECT_SKIP;
    return Array.isArray(obj?.actors) ? OWN_ONLY : null;
  }
  function remember(obj) {
    if (obj && typeof obj === 'object' && !lastSig.has(obj)) lastSig.set(obj, signature(obj, skipFor(obj)));
  }

  function stampMeta(obj) {
    if (!obj || typeof obj !== 'object') return false;
    let changed = false;
    const now = new Date().toISOString();
    if (!obj.uuid71) { obj.uuid71 = genUUID(); changed = true; }
    if (!obj.updatedAt71) { obj.updatedAt71 = now; changed = true; }
    if (!obj.updatedBy71) { obj.updatedBy71 = currentUserLabel(); changed = true; }
    const sig = signature(obj, skipFor(obj));
    const before = lastSig.get(obj);
    if (before !== undefined && before !== sig && !changed) {
      obj.updatedAt71 = now;
      obj.updatedBy71 = currentUserLabel();
      changed = true;
    }
    lastSig.set(obj, sig);
    return changed;
  }

  // 読むだけで、データの各要素の今の中身を覚える（render のたびに呼ぶ。初めて見る要素だけ計算する）
  function rememberAll() {
    if (typeof D === 'undefined' || !D) return;
    remember(D);
    for (const s of D.scenarios || []) {
      remember(s);
      for (const a of s.actors || []) for (const b of a.children || []) for (const g of b.children || []) for (const c of g.children || []) {
        remember(c);
        for (const z of c.shots || []) remember(z);
      }
    }
    const m = D.assets31;
    if (m) {
      for (const arr of [m.nodes, m.edges, m.flows, m.changes]) for (const x of arr || []) {
        remember(x);
        for (const act of x?.actions || []) remember(act);
      }
    }
  }

  function fastFallbackHash(str) {
    let h1 = 0xdeadbeef ^ str.length, h2 = 0x41c6ce57 ^ str.length;
    for (let i = 0; i < str.length; i++) {
      const ch = str.charCodeAt(i);
      h1 = Math.imul(h1 ^ ch, 2654435761);
      h2 = Math.imul(h2 ^ ch, 1597334677);
    }
    h1 = Math.imul(h1 ^ (h1 >>> 16), 2246822507) ^ Math.imul(h2 ^ (h2 >>> 13), 3266489909);
    h2 = Math.imul(h2 ^ (h2 >>> 16), 2246822507) ^ Math.imul(h1 ^ (h1 >>> 13), 3266489909);
    return ('fnv-' + (h2 >>> 0).toString(16).padStart(8, '0') + (h1 >>> 0).toString(16).padStart(8, '0'));
  }

  async function computeSha256(str) {
    try {
      if (window.crypto?.subtle) {
        const buf = new TextEncoder().encode(str);
        const digest = await window.crypto.subtle.digest('SHA-256', buf);
        return [...new Uint8Array(digest)].map(b => b.toString(16).padStart(2, '0')).join('');
      }
    } catch {}
    return fastFallbackHash(str);
  }

  let hashQueueRunning = false;
  function hydrateShareMetadata(touchNow = false) {
    if (typeof D === 'undefined' || !D) return;
    // v0.75: 以前は保存のたびに D.updatedAt71 を進めていた（touchNow）。今は stampMeta が中身の変化を見て進める
    void touchNow;
    stampMeta(D);

    const pendingShots = [];
    for (const s of D.scenarios || []) {
      stampMeta(s);
      for (const a of s.actors || []) {
        for (const b of a.children || []) {
          for (const g of b.children || []) {
            for (const c of g.children || []) {
              stampMeta(c);
              for (const z of c.shots || []) {
                stampMeta(z);
                if (z.imageData && !z.sha256_71) {
                  const key75 = typeof captureKey75 === 'function' ? captureKey75(z.imageData) : '';
                  if (key75) z.sha256_71 = z.imageKey || key75;
                  else pendingShots.push(z);
                }
              }
            }
          }
        }
      }
    }
    const m = D.assets31;
    if (m) {
      for (const n of m.nodes || []) stampMeta(n);
      for (const e of m.edges || []) stampMeta(e);
      for (const f of m.flows || []) {
        stampMeta(f);
        for (const act of f.actions || []) stampMeta(act);
      }
      for (const ch of m.changes || []) stampMeta(ch);
    }

    if (pendingShots.length && !hashQueueRunning) {
      hashQueueRunning = true;
      (async () => {
        try {
          for (const z of pendingShots) {
            if (!z.imageData || z.sha256_71) continue;
            const key75 = typeof captureKey75 === 'function' ? captureKey75(z.imageData) : '';
            if (key75) { z.sha256_71 = z.imageKey || key75; continue; }
            let data;
            try { data = typeof toDataUrl75 === 'function' ? await toDataUrl75(z.imageData) : z.imageData; } catch (e) { console.warn('画像のハッシュを計算できませんでした', e); continue; }
            z.sha256_71 = await computeSha256(data);
            z.byteSize71 = data.length;
          }
          rebuildBlobIndex();
        } finally {
          hashQueueRunning = false;
        }
      })();
    } else {
      rebuildBlobIndex();
    }
  }

  // sha256_71 は、data URL の文字列から計算した値と imageKey（PNG の SHA-256）の2方式が混じる。
  // 重複の集計は、URL で参照している画像なら imageKey でそろえる。保存している値は変えない
  function imageGroupKey71(z) {
    return (typeof captureKey75 === 'function' && captureKey75(z.imageData)) || z.sha256_71 || '';
  }

  function rebuildBlobIndex() {
    if (typeof D === 'undefined' || !D) return;
    const idx = {};
    let total = 0;
    for (const s of D.scenarios || []) {
      for (const q of (typeof flat === 'function' ? flat(s) : [])) {
        for (const z of q.c.shots || []) {
          if (!z.imageData) continue;
          total++;
          const key = imageGroupKey71(z);
          if (key) idx[key] = (idx[key] || 0) + 1;
        }
      }
    }
    // v0.75: 件数が変わらないときは書き換えない（毎回の時刻で、データが変わったように見えていた）
    const prev = D.blobIndex71;
    const unique = Object.keys(idx).length;
    if (prev && prev.unique === unique && prev.total === total) return;
    D.blobIndex71 = { unique, total, updatedAt: new Date().toISOString() };
  }

  function getShareReadinessStats() {
    if (typeof D === 'undefined' || !D) return { entities: 0, stamped: 0, images: 0, hashed: 0, unique: 0 };
    let entities = 0, stamped = 0, images = 0, hashed = 0;
    const hashes = new Set();
    const count = o => { entities++; if (o?.uuid71) stamped++; };
    count(D);
    for (const s of D.scenarios || []) {
      count(s);
      for (const q of (typeof flat === 'function' ? flat(s) : [])) {
        count(q.c);
        for (const z of q.c.shots || []) {
          if (z.imageData) {
            images++;
            if (z.sha256_71) { hashed++; hashes.add(imageGroupKey71(z)); }
          }
        }
      }
    }
    const m = D.assets31;
    if (m) {
      for (const arr of [m.nodes, m.edges, m.flows, m.changes]) {
        for (const x of arr || []) count(x);
      }
    }
    return { entities, stamped, images, hashed, unique: hashes.size };
  }

  /* =========================================================================
     2. Sonner-Style Stacked Desktop Notifications (100% SVG)
     ========================================================================= */
  let sonnerRoot = null;
  function ensureSonner() {
    if (!sonnerRoot || !sonnerRoot.isConnected) {
      sonnerRoot = E('div', null, '');
      sonnerRoot.id = 'sonner71';
      sonnerRoot.setAttribute('aria-live', 'polite');
      sonnerRoot.setAttribute('role', 'region');
      sonnerRoot.setAttribute('aria-label', '通知');
      document.body.append(sonnerRoot);
    }
    return sonnerRoot;
  }

  function toast71(message, opts = {}) {
    const text = String(message || '').trim();
    if (!text) return;
    const root = ensureSonner();
    const kind = opts.kind || (/失敗|エラー|できません|不正/.test(text) ? 'error' : /注意|警告|不足|未入力/.test(text) ? 'warn' : /保存|登録|追加|完了|判定|変更|出力|作成/.test(text) ? 'ok' : 'info');
    const ms = opts.duration ?? (kind === 'error' ? 5200 : opts.action ? 4600 : 2800);
    const iconName = { ok: 'check', info: 'info', warn: 'warning', error: 'close' }[kind] || 'info';

    const item = E('div', null, 'sonnerItem71');
    item.dataset.kind = kind;
    item.style.setProperty('--ms71', ms + 'ms');

    const iconWrap = E('span', null, 'sonnerIcon71');
    iconWrap.append(svgEl(iconName, 'sm71'));

    const body = E('div', null, 'sonnerText71');
    body.textContent = text;
    if (opts.sub) body.append(E('span', opts.sub, 'sonnerSub71'));

    const actions = E('div', null, 'sonnerActions71');
    const dismiss = () => {
      if (item.dataset.closing) return;
      item.dataset.closing = '1';
      item.classList.add('leaving71');
      setTimeout(() => item.remove(), 170);
    };

    if (opts.action?.label && typeof opts.action.onClick === 'function') {
      const ab = E('button', opts.action.label, 'small sonnerActionBtn71');
      ab.type = 'button';
      ab.onclick = () => { dismiss(); opts.action.onClick(); };
      actions.append(ab);
    }
    const closeBtn = E('button', null, 'sonnerClose71');
    closeBtn.type = 'button';
    closeBtn.setAttribute('aria-label', '通知を閉じる');
    closeBtn.append(svgEl('close', 'sm71'));
    closeBtn.onclick = dismiss;
    actions.append(closeBtn);

    const bar = E('span', null, 'sonnerBar71');
    item.append(iconWrap, body, actions, bar);
    // v0.74: 同じ文の通知は重ねず、新しい1件に置き換える。表示は最大2件（撮影・判定のたびに積み重なって騒がしかったため）
    for (const old of [...root.children]) if (old.querySelector('.sonnerText71')?.firstChild?.textContent === text) old.remove();
    root.append(item);

    while (root.children.length > 2) root.firstElementChild.remove();

    let remaining = ms;
    let startAt = Date.now();
    let timer = setTimeout(dismiss, remaining);
    item.addEventListener('mouseenter', () => {
      clearTimeout(timer);
      remaining = Math.max(400, remaining - (Date.now() - startAt));
    });
    item.addEventListener('mouseleave', () => {
      startAt = Date.now();
      timer = setTimeout(dismiss, remaining);
    });
  }

  if (typeof notify === 'function') {
    const prevNotify = notify;
    notify = function (t) {
      const res = prevNotify(t);
      toast71(t);
      return res;
    };
  }

  /* =========================================================================
     3. Visual Business Flow Builder (Screen Diagram + Non-System Steps, 100% SVG)
     ========================================================================= */
  let builderOverlay = null;

  function makeStepAction(step) {
    const kindDef = KIND_MAP.get(step.stepKind71) || STEP_KINDS[0];
    const evidenceKind = step.evidenceKind || kindDef.defaultKind || 'image';
    const none = evidenceKind === 'none';
    const checkText = (step.check || kindDef.sampleCheck || '期待結果を確認').trim();
    const opText = (step.action || kindDef.sampleOp || '操作を実施する').trim();
    return {
      actor: (step.actor || '担当者').trim(),
      target: (step.target || kindDef.defaultTarget).trim(),
      feature: (step.feature || kindDef.defaultFeature).trim(),
      env: (step.env || (step.stepKind71 === 'manual' ? 'システム外' : '結合試験環境')).trim(),
      pre: '',
      data: '',
      condition: (step.condition || '').trim(),
      action: opText,
      checks: [checkText],
      views: [],
      method: step.stepKind71 === 'db' ? 'DB確認' : '画面確認',
      category: none ? 'エビデンス不要' : kindDef.label,
      dbMode: '登録結果',
      min: none ? 0 : 1,
      phases: [{ name: '結果確認', required: !none, kind: none ? 'any' : (['image', 'table', 'text', 'file'].includes(evidenceKind) ? evidenceKind : 'any'), db: '', table: '', sql: '' }],
      steps: [{ check: checkText, operation: opText, kind: Object.hasOwn(kinds23 || {}, evidenceKind) ? evidenceKind : 'any', phase: -1, phaseName: '', sameOperation24: false, guide25: '' }],
      stepKind71: step.stepKind71 || 'screen',
      sourceNodeId71: step.sourceNodeId71 || '',
      uuid71: step.uuid71 || genUUID(),
      updatedAt71: new Date().toISOString(),
      updatedBy71: currentUserLabel()
    };
  }

  const STEP_FIELDS71 = ['stepKind71', 'actor', 'target', 'feature', 'action', 'check', 'condition', 'env', 'evidenceKind', 'sourceNodeId71', 'uuid71'];
  const stepFields71 = st => Object.fromEntries(STEP_FIELDS71.map(f => [f, st[f]]));

  function keepStepAction(st, kept = new Set()) {
    if (!st.orig) return makeStepAction(st);
    const changed = new Set(STEP_FIELDS71.filter(f => st[f] !== st.base[f]));
    const d = clone(st.orig);
    if (!changed.size) return d;
    const made = makeStepAction(st);
    for (const f of ['actor', 'target', 'feature', 'condition', 'env', 'sourceNodeId71']) if (changed.has(f)) d[f] = made[f];
    if (changed.has('action')) {
      const steps = d.steps || [];
      const heads = new Set();
      steps.forEach((s, i) => {
        if (s.operation !== d.action) return;
        let h = i;
        while (h > 0 && steps[h].sameOperation24) h--;
        heads.add(h);
      });
      if (heads.size === 1) {
        for (const s of steps) if (s.operation === d.action) s.operation = made.action;
      } else if (heads.size > 1) kept.add(st);
      d.action = made.action;
    }
    if (changed.has('check')) {
      const steps = Array.isArray(d.steps) ? d.steps : null;
      if (steps && steps[0]?.check !== d.checks?.[0]) kept.add(st);
      else {
        if (steps) steps[0].check = made.checks[0];
        d.checks = [made.checks[0], ...(d.checks || []).slice(1)];
      }
    }
    if (changed.has('stepKind71')) Object.assign(d, { stepKind71: made.stepKind71, method: made.method, category: made.category });
    if (changed.has('evidenceKind')) {
      if ((d.steps || []).length <= 1 && (d.phases || []).length <= 1) {
        for (const s of d.steps || []) s.kind = made.steps[0].kind;
        Object.assign(d, { min: made.min, category: made.category });
        if (d.phases?.[0]) Object.assign(d.phases[0], { required: made.phases[0].required, kind: made.phases[0].kind });
      } else kept.add(st);
    }
    return Object.assign(d, { uuid71: made.uuid71, updatedAt71: made.updatedAt71, updatedBy71: made.updatedBy71 });
  }

  function closeFlowBuilder() {
    if (builderOverlay) {
      builderOverlay.remove();
      builderOverlay = null;
    }
  }

  function openVisualFlowBuilder(flowId = null) {
    if (window.systems80ui?.canEdit() === false) return;
    if (typeof ready17 === 'function' && !ready17()) return;
    closeFlowBuilder();
    const m = model31();
    const existing = flowId ? m.flows.find(f => f.id === flowId) : null;

    let flowName = existing ? existing.name : `新規業務フロー ${m.flows.length + 1}`;
    let leftTab = 'screens';
    let screenQuery = '';
    let steps = existing
      ? existing.actions.map(d => ({
          orig: d,
          uid: genUUID(),
          stepKind71: inferStepKind(d),
          actor: d.actor || '担当者',
          target: d.target || '',
          feature: d.feature || '',
          action: d.action || '',
          check: (d.checks && d.checks[0]) || '',
          condition: d.condition || '',
          env: d.env || '',
          evidenceKind: (d.steps && d.steps[0]?.kind) || (d.min === 0 ? 'none' : 'image'),
          sourceNodeId71: d.sourceNodeId71 || (m.nodes.find(n => n.target === d.target && n.feature === d.feature)?.id || ''),
          uuid71: d.uuid71 || genUUID()
        })).map(st => ({ ...st, base: stepFields71(st) }))
      : [];

    const overlay = E('div', null, 'flowBuilderOverlay71');
    overlay.setAttribute('role', 'dialog');
    overlay.setAttribute('aria-modal', 'true');
    overlay.setAttribute('aria-label', 'ビジュアル業務フロー作成');
    builderOverlay = overlay;

    // Header
    const head = E('div', null, 'fbHead71');
    const h2 = E('h2');
    h2.append(svgEl('flow', 'lg71'), E('span', existing ? '業務フローをビジュアル編集' : '業務フローをビジュアル作成'));
    const nameInput = E('input', null, 'fbNameInput71');
    nameInput.value = flowName;
    nameInput.placeholder = '業務ケース名（例：同じ区画の花を前の年と見くらべる）';
    nameInput.setAttribute('aria-label', '業務フロー名');
    nameInput.oninput = () => { flowName = nameInput.value; };
    const closeBtn = iconBtn('close', '閉じる (Esc)', 'small', closeFlowBuilder);
    head.append(h2, nameInput, closeBtn);

    // Body
    const body = E('div', null, 'fbBody71');
    const left = E('div', null, 'fbLeft71');
    const right = E('div', null, 'fbRight71');

    const leftTabs = E('div', null, 'fbPaneTabs71');
    const tabScreens = iconBtn('screen', '画面遷移図・機能から追加', 'small');
    const tabParts = iconBtn('layers', 'システム外・メール・バッチ・ファイル', 'small');
    leftTabs.append(tabScreens, tabParts);
    const leftScroll = E('div', null, 'fbLeftScroll71');
    left.append(leftTabs, leftScroll);

    const rightHead = E('div', null, 'fbRightHead71');
    const rightCount = E('strong', '');
    const quickManualBtn = iconBtn('user', 'システム外業務を挟む', 'small', () => addPartStep(KIND_MAP.get('manual')));
    rightHead.append(rightCount, quickManualBtn);
    const timeline = E('div', null, 'fbTimeline71');
    right.append(rightHead, timeline);

    body.append(left, right);

    // Footer
    const foot = E('div', null, 'fbFoot71');
    const footHint = E('small', '左から画面・機能やシステム外業務をクリックして業務順に並べてください。保存後にそのまま試験シナリオへ変換できます。', 'muted');
    const footActions = E('div', null, 'row');
    const saveOnlyBtn = iconBtn('save', '業務フローを保存', 'small', () => persistFlow(false));
    const saveAndTestBtn = iconBtn('plus', '保存して試験シナリオへ追加', 'primary', () => persistFlow(true));
    footActions.append(saveOnlyBtn, saveAndTestBtn);
    foot.append(footHint, footActions);

    overlay.append(head, body, foot);
    document.body.append(overlay);

    // v0.75 D-14: 担当が未指定の遷移から手順を作るときは、直前の手順の担当を引き継ぐ
    let badSteps75 = new Set();
    function lastActor() {
      const known = steps.map(s => (s.actor || '').trim()).filter(a => a && a !== UNKNOWN_ACTOR75);
      return known.length ? known[known.length - 1] : (D.catalog30?.actors?.[0] || '観察する人');
    }
    const knownActor75 = a => (a && a !== UNKNOWN_ACTOR75 ? a : '');
    const defaultAction75 = st => `${st.target}で「${st.feature}」を実行する`;
    const defaultCheck75 = st => `${st.target}の${st.feature}が正常に完了すること`;

    function addScreenNodeStep(node, edge = null) {
      const kind = node.type === 'バッチ' ? 'batch' : node.type === 'DB' ? 'db' : node.type === 'API' ? 'api' : node.type === '帳票' ? 'report' : 'screen';
      // v0.75 F-3: 遷移の def は「遷移元の画面での操作」（例：はじめの画面 → 観察カード作成画面 の def は「新しいカードを開く」）。
      // 足す手順は遷移先の画面なので、操作文・確認観点は遷移先の既定の文にする。
      // 遷移元の手順（1つ前）の文が既定のままなら、def の操作文・確認観点をそちらに入れる（入力済みの文は上書きしない）
      const def = edge?.def;
      const prev = edge ? steps[steps.length - 1] : null;
      if (prev && def) {
        if (def.action && prev.action === defaultAction75(prev)) prev.action = def.action;
        if (def.checks?.[0] && prev.check === defaultCheck75(prev)) prev.check = def.checks[0];
        if (def.condition && !prev.condition) prev.condition = def.condition;
      }
      const step = {
        uid: genUUID(),
        stepKind71: kind,
        actor: knownActor75(def?.actor) || lastActor(),
        target: node.target,
        feature: node.feature,
        action: '',
        check: '',
        condition: '',
        env: def?.env || '結合試験環境',
        evidenceKind: KIND_MAP.get(kind)?.defaultKind || 'image',
        sourceNodeId71: node.id,
        uuid71: genUUID()
      };
      step.action = defaultAction75(step);
      step.check = defaultCheck75(step);
      steps.push(step);
      renderTimeline(true);
    }

    function addPartStep(kindDef) {
      steps.push({
        uid: genUUID(),
        stepKind71: kindDef.id,
        actor: kindDef.id === 'batch' || kindDef.id === 'api' ? 'システム' : lastActor(),
        target: kindDef.defaultTarget,
        feature: kindDef.defaultFeature,
        action: kindDef.sampleOp,
        check: kindDef.sampleCheck,
        condition: '',
        env: kindDef.id === 'manual' ? 'システム外' : '結合試験環境',
        evidenceKind: kindDef.defaultKind,
        sourceNodeId71: '',
        uuid71: genUUID()
      });
      renderTimeline(true);
    }

    /* v0.75 段階4: 左の一覧と手順の一覧は Preact の部品で描く。描き直しても要素は残り、変わったところだけが書き換わる
       F-2: 「次の遷移候補」は左の一覧の上ではなく、手順の一覧の末尾（次に足す位置）に出す。手順を足しても左の一覧はずれない */
    const { html, raw, render: draw } = window.ui75;
    const ic = (name, cls = 'sm71') => raw(svgEl(name, cls).outerHTML);

    function PartsPane() {
      return html`
        <small class="muted">システム画面を通らない業務や、メール・バッチ・外部ファイル・API連携を1クリックで追加します。</small>
        <div class="fbPaletteGrid71">${STEP_KINDS.map(k => html`
          <button type="button" class="fbPartBtn71" key=${k.id} style=${{ '--kindColor71': k.color }} onClick=${() => addPartStep(k)}>
            <span class="fbPartTitle71">${ic(k.icon)}<span>${k.label}</span></span>
            <span class="fbPartSub71">${k.desc}</span>
          </button>`)}</div>`;
    }

    function ScreenPicker() {
      const q = screenQuery.trim().toLowerCase();
      const byGroup = new Map();
      for (const n of m.nodes) {
        const hay = `${n.group} ${n.target} ${n.feature} ${n.type}`.toLowerCase();
        if (q && !hay.includes(q)) continue;
        if (!byGroup.has(n.group)) byGroup.set(n.group, new Map());
        const byScreen = byGroup.get(n.group);
        const skey = `${n.type}::${n.target}`;
        if (!byScreen.has(skey)) byScreen.set(skey, { key: skey, type: n.type, target: n.target, nodes: [] });
        byScreen.get(skey).nodes.push(n);
      }
      if (!byGroup.size) return html`<p class="muted">一致する画面・機能がありません。「システム外・メール・バッチ・ファイル」タブから追加するか、システム定義で画面を登録してください。</p>`;
      return [...byGroup].map(([grp, screenMap]) => html`
        <div class="fbScreenGroup71" key=${grp}><h4>${grp}</h4>
          <div class="fbScreenGrid71">${[...screenMap.values()].map(scr => html`
            <div class="fbScreenCard71" key=${scr.key}>
              <header><strong>${scr.target}</strong><small class="muted">${scr.type}</small></header>
              <div class="fbFeatChips71">${scr.nodes.map(node => html`
                <button type="button" class="small fbFeatBtn71" key=${node.id} title=${`${scr.target} / ${node.feature} を業務フローへ追加`} onClick=${() => addScreenNodeStep(node)}>${ic('plus')}<span>${node.feature}</span></button>`)}</div>
            </div>`)}</div>
        </div>`);
    }

    function ScreensPane() {
      return html`
        <input type="search" placeholder="画面・機能・グループを絞り込み…" value=${screenQuery} onInput=${e => { screenQuery = e.currentTarget.value; renderLeft(); }}/>
        <div class="stack"><${ScreenPicker}/></div>`;
    }

    function renderLeft() {
      tabScreens.setAttribute('aria-pressed', String(leftTab === 'screens'));
      tabParts.setAttribute('aria-pressed', String(leftTab === 'parts'));
      // 種類の違う中身に切り替えるときは key を変えて作り直す（同じ位置の要素を別の用途に使い回さない）
      draw(leftTab === 'parts' ? html`<${PartsPane} key="parts"/>` : html`<${ScreensPane} key="screens"/>`, leftScroll);
    }

    // 最後の手順の画面から出る遷移を、次に足せる候補として出す
    function Suggest() {
      const last = steps[steps.length - 1];
      if (!last) return '';
      const lastIds = new Set(m.nodes.filter(n => n.id === last.sourceNodeId71 || n.target === last.target).map(n => n.id));
      const items = m.edges.filter(e => lastIds.has(e.from)).map(e => {
        const dest = typeof target51 === 'function' ? target51(m, e.to) : m.nodes.find(n => n.id === e.to);
        return dest ? { e, dest } : null;
      }).filter(Boolean);
      if (!items.length) return '';
      return html`<div class="fbSuggest71" key="suggest">
        <strong>${ic('sparkle')}<span>${`「${last.target}」からの画面遷移候補（クリックで追加）`}</span></strong>
        <div class="fbFeatChips71">${items.map(({ e, dest }) => html`
          <button type="button" class="small" key=${e.id || `${e.from}-${e.to}`} onClick=${() => addScreenNodeStep(dest, e)}>${ic('arrow')}<span>${`${dest.target}（${e.type}）`}</span></button>`)}</div>
      </div>`;
    }

    function Field({ label, value, onChange, cls = '' }) {
      return html`<label class=${cls}><span>${label}</span><input value=${value || ''} onInput=${e => onChange(e.currentTarget.value)}/></label>`;
    }

    function StepCard({ st, idx }) {
      const k = KIND_MAP.get(st.stepKind71) || STEP_KINDS[0];
      const swap = (a, b) => { [steps[a], steps[b]] = [steps[b], steps[a]]; renderTimeline(); };
      return html`<article class=${`fbStepCard71${badSteps75.has(st.uid) ? ' fbStepBad75' : ''}`} style=${{ '--kindColor71': k.color }}>
        <div class="fbStepTop71">
          <span class="fbStepNo71">${idx + 1}</span>
          <span class="kindBadge71">${ic(k.icon)}<span>${k.label}</span></span>
          <span style=${{ flex: '1' }}></span>
          <button type="button" class="small" disabled=${idx === 0} title="上へ移動" aria-label="上へ移動" onClick=${() => swap(idx - 1, idx)}>${ic('up')}</button>
          <button type="button" class="small" disabled=${idx === steps.length - 1} title="下へ移動" aria-label="下へ移動" onClick=${() => swap(idx + 1, idx)}>${ic('down')}</button>
          <button type="button" class="small" onClick=${() => { steps.splice(idx + 1, 0, { ...st, uid: genUUID(), uuid71: genUUID() }); renderTimeline(); }}>${ic('copy')}<span>複製</span></button>
          <button type="button" class="small" style=${{ color: '#b42332' }} onClick=${() => { steps.splice(idx, 1); renderTimeline(); }}>${ic('delete')}<span>削除</span></button>
        </div>
        <div class="fbStepFields71">
          <${Field} label="担当（アクター）" value=${st.actor} onChange=${v => {
            st.actor = v;
            if (knownActor75(v.trim()) && badSteps75.delete(st.uid)) renderTimeline();
          }}/>
          <label><span>ステップ種別</span><select value=${st.stepKind71} onChange=${e => {
            st.stepKind71 = e.currentTarget.value;
            const nk = KIND_MAP.get(st.stepKind71);
            if (nk && st.evidenceKind === 'image' && nk.defaultKind === 'none') st.evidenceKind = 'none';
            renderTimeline();
          }}>${STEP_KINDS.map(opt => html`<option value=${opt.id}>${opt.label}</option>`)}</select></label>
          <label><span>証跡</span><select value=${st.evidenceKind || 'image'} onChange=${e => { st.evidenceKind = e.currentTarget.value; }}>
            ${[['image', '画像'], ['table', 'DB・表'], ['file', '外部ファイル'], ['text', 'ログ・テキスト'], ['none', '証跡不要（省略）']].map(([ek, el]) => html`<option value=${ek}>${el}</option>`)}</select></label>
          <${Field} label="対象（画面 / 業務 / バッチ / ファイル名）" value=${st.target} cls="span2" onChange=${v => { st.target = v; }}/>
          <${Field} label="機能・区分" value=${st.feature} onChange=${v => { st.feature = v; }}/>
          <${Field} label="実施内容（業務・操作）" value=${st.action} cls="span3" onChange=${v => { st.action = v; }}/>
          <${Field} label="確認観点（期待結果）" value=${st.check} cls="span3" onChange=${v => { st.check = v; }}/>
        </div>
      </article>`;
    }

    function Timeline() {
      if (!steps.length) return html`<div class="empty" key="empty"><b>まだステップがありません</b><p class="muted">左の画面・機能、またはシステム外業務・メール・バッチ・ファイルをクリックして業務の流れを組み立ててください。</p></div>`;
      return [...steps.map((st, idx) => html`<${StepCard} st=${st} idx=${idx} key=${st.uid}/>`), html`<${Suggest} key="suggest"/>`];
    }

    function renderTimeline(scrollEnd = false) {
      rightCount.textContent = `業務フロー手順（${steps.length}ステップ）`;
      draw(html`<${Timeline}/>`, timeline);
      // 手順の出入り・並べ替えに AutoAnimate（入れ物の timeline は作り直さないので、付けるのは1回でよい）
      window.motion75?.animateList?.(timeline);
      if (scrollEnd) requestAnimationFrame(() => { timeline.scrollTop = timeline.scrollHeight; });
    }

    function persistFlow(alsoAddToTest) {
      const name = flowName.trim();
      if (!name) {
        toast71('業務フロー名を入力してください', { kind: 'warn' });
        nameInput.focus();
        return;
      }
      if (!steps.length) {
        toast71('1つ以上のステップを追加してください', { kind: 'warn' });
        return;
      }
      // v0.75 F-4: 試験へ変換できない手順（担当が未指定）があれば、保存もビルダーを閉じることもせず、その手順を赤枠で示す
      if (alsoAddToTest) {
        badSteps75 = new Set(steps.filter(s => !knownActor75((s.actor || '').trim())).map(s => s.uid));
        if (badSteps75.size) {
          renderTimeline();
          timeline.querySelector('.fbStepBad75')?.scrollIntoView({ block: 'center' });
          timeline.querySelector('.fbStepBad75 input')?.focus();
          toast71(`担当が未指定の手順が ${badSteps75.size}件 あります。赤枠の手順の「担当（アクター）」を入力してください`, { kind: 'error' });
          return;
        }
      }
      try {
        const nextM = clone(model31());
        const kept = new Set();
        const actions = steps.map(st => keepStepAction(st, kept));
        let savedFlow;
        if (existing) {
          savedFlow = nextM.flows.find(f => f.id === existing.id);
          if (savedFlow) {
            savedFlow.name = name;
            savedFlow.actions = actions;
            savedFlow.updatedAt71 = new Date().toISOString();
            savedFlow.updatedBy71 = currentUserLabel();
          }
        }
        if (!savedFlow) {
          savedFlow = {
            id: id(),
            name,
            actions,
            uuid71: genUUID(),
            updatedAt71: new Date().toISOString(),
            updatedBy71: currentUserLabel()
          };
          nextM.flows.push(savedFlow);
        }
        commit31(nextM, existing ? '業務フローを更新' : '業務フローを作成');
        assetFilter31 = savedFlow.id;
        closeFlowBuilder();

        if (alsoAddToTest && typeof import31 === 'function') {
          if (!import31([{ id: savedFlow.id, type: 'flow', defs: savedFlow.actions }], '', '', {})) return;
          notifySaved75(`「${name}」を保存し、試験シナリオへ ${savedFlow.actions.length}件 追加しました`, text => toast71(text, {
            kind: 'ok',
            action: { label: 'シナリオ設計を開く', onClick: () => setPage('design') }
          }));
        } else {
          // 通知のボタンは後から押される。通知を作ったときの場所を覚え、違う場所へは取り込まない
          const madeProject = D;
          const placeNow = () => JSON.stringify([sid, D.systems80?.active?.system || '', D.systems80?.active?.version || '']);
          const madePlace = placeNow();
          notifySaved75(`業務フロー「${name}」（${savedFlow.actions.length}ステップ）を保存しました`, text => toast71(text, {
            kind: 'ok',
            action: {
              label: '試験に追加',
              onClick: () => {
                if (typeof import31 === 'function') {
                  const flow = D === madeProject && placeNow() === madePlace && (model31().flows || []).find(f => f.id === savedFlow.id);
                  if (!flow) {
                    toast71(`「${name}」は試験に追加していません。保存したときと、開いているプロジェクト・システム・バージョン・シナリオが違うか、業務フローがなくなっています。保存したときの場所を開いて「試験に追加」の画面から追加してください`, { kind: 'warn', duration: 8000 });
                    return;
                  }
                  if (!import31([{ id: flow.id, type: 'flow', defs: flow.actions }], '', '', {})) return;
                  notifySaved75(`「${name}」から試験を ${flow.actions.length}件 追加しました`, text => toast71(text, {
                    kind: 'ok',
                    action: { label: '設計を開く', onClick: () => setPage('design') }
                  }));
                }
              }
            }
          }));
        }
        if (kept.size) toast71(`${kept.size}件の操作は、変えた実施内容・確認観点・証跡に対応する手順を一つに決められないため、手順の側は変えていません。「表で編集」などで直してください`, { kind: 'warn', duration: 6000 });
        if (page === 'assets') assetMenu31('flows');
        else render();
      } catch (err) {
        toast71(err?.message || '業務フローの保存に失敗しました', { kind: 'error' });
      }
    }

    tabScreens.onclick = () => { leftTab = 'screens'; renderLeft(); };
    tabParts.onclick = () => { leftTab = 'parts'; renderLeft(); };
    renderLeft();
    renderTimeline();
    nameInput.focus();
  }

  window.addEventListener('keydown', e => {
    if (e.key === 'Escape' && builderOverlay) {
      e.preventDefault();
      e.stopImmediatePropagation();
      closeFlowBuilder();
    }
  }, true);

  /* =========================================================================
     4. Ultimate Raycast/cmdk Command Palette (100% SVG, Zero Layout Collision)
     ========================================================================= */
  let cmdkBackdrop = null, cmdkCat = 'all', cmdkIndex = 0, cmdkFiltered = [];

  function runTutorial(kind) {
    closeCmdk();
    if (kind === 'shortcuts') {
      window.ux70?.openShortcutSheet?.();
      return;
    }
    if (kind === 'flow_builder') {
      if (typeof setPage === 'function') {
        setPage('assets');
        assetMenu31('flows');
        requestAnimationFrame(() => openVisualFlowBuilder());
        toast71('左から画面やシステム外業務をクリックして業務フローを作成できます', { kind: 'info', duration: 4200 });
      }
      return;
    }
    if (window.vendor60?.tour) window.vendor60.tour(kind);
    else toast71('操作ガイドを開きます', { kind: 'info' });
  }

  function buildCmdkEntries() {
    const items = [];
    const safeGo = (p, t) => {
      if (typeof flush === 'function' && !flush()) return;
      if (typeof setPage === 'function') setPage(p);
      if (p === 'assets' && t && typeof assetMenu31 === 'function') assetMenu31(t);
    };

    const quickCmds = [
      ['flow',     'ビジュアル業務フローを作成',   '画面遷移図を見ながらシステム外業務・メール・バッチ・ファイルを含む業務フローを作成', 'コマンド', 'cmd', () => openVisualFlowBuilder()],
      ['table',    '表形式で試験仕様を一括設計',   'Tabulator高速表でコピー＆ペースト・一括置換・Excelライク編集',                       'コマンド', 'cmd', () => { safeGo('design'); requestAnimationFrame(() => { if (typeof gridDialog28 === 'function') gridDialog28(); }); }],
      ['screen',   '画面遷移図を開く',             '画面・機能間の遷移を確認・編集・経路選択',                                             '移動',     'cmd', () => safeGo('assets', 'edges')],
      ['route',    '業務遷移図を開く',             '登録済み業務フローのスイムレーン／一覧を表示',                                       '移動',     'cmd', () => safeGo('assets', 'flows')],
      ['design',   'シナリオ設計を開く',           '試験操作の並び替え・確認観点の設定',                                                 '移動',     'cmd', () => safeGo('design')],
      ['run',      '試験実施を開く',               'キーボード1/2/3判定・ドラッグ＆ドロップ証跡登録',                                     '移動',     'cmd', () => safeGo('run')],
      ['shield',   '品質確認（NG・未設計チェック）','設計漏れ・NG・証跡不足を一覧確認',                                                    '移動',     'cmd', () => safeGo('summary')],
      ['download', '提出用Excel出力・成果物',      '試験項目表・業務フロー・エビデンスをExcel出力',                                      'コマンド', 'cmd', () => safeGo('io')],
      ['save',     'プロジェクトを保存 (Ctrl+S)',  '現在の作業内容を保存しUUID・ハッシュを更新',                                         'コマンド', 'cmd', () => { $('manualSave42')?.click(); }],
      ['moon',     'ライト／ダークテーマを切替',   '表示外観を即座に切り替え',                                                           '設定',     'cmd', () => {
        const isDark = document.documentElement.dataset.theme62 === 'dark';
        const next = isDark ? 'light' : 'dark';
        document.documentElement.dataset.theme62 = next;
        try { localStorage.setItem('ux62.theme', next); } catch {}
        toast71(next === 'dark' ? 'ダークテーマに切り替えました' : 'ライトテーマに切り替えました', { kind: 'info' });
      }]
    ];
    for (const [icon, title, desc, badge, cat, run] of quickCmds) {
      items.push({ icon, title, desc, badge, cat, search: `${title} ${desc} ${badge}`, run });
    }

    const tutorials = [
      ['book',     'チュートリアル1：全体の使い方を30秒ツアー',        'Driver.js で主要メニューと基本操作を順番にガイド',            'ガイド', 'tutorial', () => runTutorial('overview')],
      ['flow',     'チュートリアル2：業務フローをビジュアル作成',      '画面＋システム外業務・メール・バッチを組み合わせて試験化',    'ガイド', 'tutorial', () => runTutorial('flow_builder')],
      ['screen',   'チュートリアル3：画面遷移図の操作ガイド',          '閲覧・編集・試験設計の3モードと経路かご登録を学ぶ',           'ガイド', 'tutorial', () => runTutorial('graph')],
      ['run',      'チュートリアル4：試験実施の爆速操作ガイド',        '編集スキップ・自動OK・1/2/3判定の高速ループを学ぶ',           'ガイド', 'tutorial', () => runTutorial('run')],
      ['keyboard', 'キーボードショートカット一覧 (?)',                 'マウスを使わず完結する全ショートカットを表示',                'ガイド', 'tutorial', () => runTutorial('shortcuts')]
    ];
    for (const [icon, title, desc, badge, cat, run] of tutorials) {
      items.push({ icon, title, desc, badge, cat, search: `${title} ${desc} チュートリアル ガイド ヘルプ`, run });
    }

    const m = typeof model31 === 'function' ? model31() : { nodes: [], flows: [] };
    for (const f of m.flows || []) {
      items.push({
        icon: 'route',
        title: f.name,
        desc: `${f.actions.length}ステップ · クリックで業務遷移図を表示`,
        badge: '業務フロー',
        cat: 'data',
        search: `${f.name} 業務フロー ${f.actions.map(a => a.target + ' ' + a.action).join(' ')}`,
        run: () => { assetFilter31 = f.id; safeGo('assets', 'flows'); }
      });
    }

    const seenScr = new Set();
    for (const n of m.nodes || []) {
      const sk = `${n.group}/${n.target}`;
      if (!seenScr.has(sk)) {
        seenScr.add(sk);
        items.push({
          icon: n.type === 'DB' ? 'db' : n.type === 'バッチ' ? 'cpu' : n.type === '帳票' ? 'report' : n.type === 'API' ? 'plug' : 'screen',
          title: n.target,
          desc: `${n.group} / ${n.type}`,
          badge: '画面',
          cat: 'data',
          search: `${n.target} ${n.group} ${n.type}`,
          run: () => { if (typeof ux48?.screenView === 'function') { safeGo('assets', 'nodes'); ux48.screenView(n); } }
        });
      }
    }

    for (const s of (typeof D !== 'undefined' && D?.scenarios) || []) {
      for (const q of (typeof ordered === 'function' ? ordered(s) : [])) {
        const stLabel = typeof state === 'function' ? state(q.c) : '';
        items.push({
          icon: stLabel === 'NG' ? 'ng' : stLabel === 'OK' ? 'ok' : 'clock',
          tone: stLabel === 'NG' ? 'ng' : stLabel === 'OK' ? 'ok' : 'muted',
          title: `No.${q.s.no} / ${typeof testLabel75 === 'function' ? testLabel75(q) : q.num} ${q.c.action || q.c.name}`,
          desc: `${q.a.name} · ${q.b.name} / ${q.g.name} [${stLabel}]`,
          badge: '試験',
          cat: 'case',
          search: `${typeof testNo73 === 'function' ? testNo73(q.c, s) : ''} ${q.num} ${q.c.name} ${q.c.action} ${q.a.name} ${q.b.name} ${q.g.name} ${stLabel}`,
          run: () => {
            if (typeof flush === 'function' && !flush()) return;
            sid = q.s.id;
            selection = q.c.id;
            setPage('run');
          }
        });
      }
    }
    return items;
  }

  function closeCmdk() {
    if (cmdkBackdrop) cmdkBackdrop.hidden = true;
  }

  const norm75 = t => String(t || '').normalize('NFKC').toLowerCase();

  function openCmdk(initialCat = 'all') {
    if (builderOverlay || !$('editorOverlay')?.hidden) return;
    if (document.querySelector('dialog[open]')) return;
    cmdkCat = initialCat;
    cmdkIndex = 0;

    if (!cmdkBackdrop) {
      cmdkBackdrop = E('div', null, '');
      cmdkBackdrop.id = 'cmdkBackdrop71';
      const box = E('div', null, '');
      box.id = 'cmdkBox71';
      box.setAttribute('role', 'dialog');
      box.setAttribute('aria-modal', 'true');
      box.setAttribute('aria-label', 'コマンドパレット');

      const inWrap = E('div', null, 'cmdkInputWrap71');
      inWrap.append(svgEl('search', 'lg71'));
      const input = E('input');
      input.id = 'cmdkInput71';
      input.placeholder = 'コマンド・画面・業務フロー・試験・チュートリアルを検索…';
      input.autocomplete = 'off';
      // v0.75: 画面読み上げで候補の一覧として伝わるよう、combobox と listbox の組にする（v0.71 で外れていた）
      input.setAttribute('role', 'combobox');
      input.setAttribute('aria-label', 'コマンド・画面・試験を検索');
      input.setAttribute('aria-controls', 'cmdkList71');
      input.setAttribute('aria-expanded', 'true');
      input.setAttribute('aria-autocomplete', 'list');
      const escHint = E('kbd', 'Esc', 'kbd70');
      inWrap.append(input, escHint);

      const tabs = E('div', null, 'cmdkTabs71');
      for (const [k, iconName, label] of [
        ['all', 'grid', 'すべて'],
        ['cmd', 'zap', 'コマンド'],
        ['tutorial', 'book', 'チュートリアル'],
        ['data', 'screen', '画面・業務'],
        ['case', 'run', '試験ケース']
      ]) {
        const tb = iconBtn(iconName, label, 'small', () => {
          cmdkCat = k;
          cmdkIndex = 0;
          paintCmdk();
          input.focus();
        });
        tb.dataset.cmdkCat = k;
        tabs.append(tb);
      }

      const list = E('div', null, 'cmdkList71');
      list.id = 'cmdkList71';
      list.setAttribute('role', 'listbox');
      list.setAttribute('aria-label', '検索結果');

      const foot = E('div', null, 'cmdkFoot71');
      foot.innerHTML = '<span><kbd class="kbd70">↑↓</kbd> 選択　<kbd class="kbd70">Enter</kbd> 実行　<kbd class="kbd70">Tab</kbd> カテゴリ切替</span><span>Ctrl+K / / でいつでも起動</span>';

      box.append(inWrap, tabs, list, foot);
      cmdkBackdrop.append(box);
      document.body.append(cmdkBackdrop);

      cmdkBackdrop.addEventListener('pointerdown', e => {
        if (e.target === cmdkBackdrop) closeCmdk();
      });

      input.addEventListener('input', () => { cmdkIndex = 0; paintCmdk(); });
      input.addEventListener('keydown', e => {
        if (e.isComposing || e.keyCode === 229) return;
        if (e.key === 'Escape') { e.preventDefault(); closeCmdk(); return; }
        if (e.key === 'ArrowDown') {
          e.preventDefault();
          if (cmdkFiltered.length) { cmdkIndex = (cmdkIndex + 1) % cmdkFiltered.length; highlightCmdk(); }
          return;
        }
        if (e.key === 'ArrowUp') {
          e.preventDefault();
          if (cmdkFiltered.length) { cmdkIndex = (cmdkIndex - 1 + cmdkFiltered.length) % cmdkFiltered.length; highlightCmdk(); }
          return;
        }
        if (e.key === 'Tab') {
          e.preventDefault();
          const cats = ['all', 'cmd', 'tutorial', 'data', 'case'];
          cmdkCat = cats[(cats.indexOf(cmdkCat) + (e.shiftKey ? -1 : 1) + cats.length) % cats.length];
          cmdkIndex = 0;
          paintCmdk();
          return;
        }
        if (e.key === 'Enter') {
          e.preventDefault();
          const picked = cmdkFiltered[cmdkIndex];
          if (picked) { closeCmdk(); picked.run(); }
        }
      });
    }

    cmdkBackdrop.hidden = false;
    const input = $('cmdkInput71');
    input.value = '';
    paintCmdk();
    requestAnimationFrame(() => input.focus());
  }

  function paintCmdk() {
    if (!cmdkBackdrop) return;
    // v0.75: 全角・半角の違い（ＡＢＣ と ABC、ｶﾀｶﾅ とカタカナ）を NFKC でそろえてから探す
    const q = norm75(($('cmdkInput71')?.value || '').trim());
    for (const tb of qsa('.cmdkTabs71 button', cmdkBackdrop)) {
      tb.setAttribute('aria-pressed', String(tb.dataset.cmdkCat === cmdkCat));
    }
    const all = buildCmdkEntries();
    let pool = (cmdkCat === 'all' ? all : all.filter(x => x.cat === cmdkCat)).map(x => ({ ...x, search: norm75(x.search) }));

    if (q) {
      if (window.Fuse) {
        const fuse = new window.Fuse(pool, { keys: ['title', 'desc', 'badge', 'search'], threshold: 0.38, ignoreLocation: true });
        pool = fuse.search(q).map(r => r.item);
      } else {
        const low = q.toLowerCase();
        pool = pool.filter(x => x.search.toLowerCase().includes(low));
      }
    } else if (cmdkCat === 'all') {
      const cmds = pool.filter(x => x.cat === 'cmd').slice(0, 6);
      const tuts = pool.filter(x => x.cat === 'tutorial').slice(0, 4);
      const data = pool.filter(x => x.cat === 'data').slice(0, 5);
      const cases = pool.filter(x => x.cat === 'case').slice(0, 5);
      pool = [...cmds, ...tuts, ...data, ...cases];
    }

    cmdkFiltered = pool.slice(0, 40);
    const list = $('cmdkList71');
    list.replaceChildren();
    if (!cmdkFiltered.length) {
      list.append(E('p', '一致するコマンドや項目が見つかりませんでした。', 'muted'));
      $('cmdkInput71')?.removeAttribute('aria-activedescendant');
      return;
    }

    let lastCat = '';
    const catMeta = {
      cmd:      ['zap',    'クイックコマンド'],
      tutorial: ['book',   'チュートリアル・ガイド'],
      data:     ['screen', '画面・業務フロー'],
      case:     ['run',    '試験ケース']
    };
    cmdkFiltered.forEach((item, idx) => {
      if (item.cat !== lastCat) {
        lastCat = item.cat;
        const [ci, ct] = catMeta[item.cat] || ['info', 'その他'];
        const gh = E('div', null, 'cmdkGroupHead71');
        gh.setAttribute('role', 'presentation');
        gh.append(svgEl(ci, 'sm71'), E('span', ct));
        list.append(gh);
      }
      const btn = E('button', null, 'cmdkItem71');
      btn.type = 'button';
      btn.dataset.cmdkIdx = String(idx);
      btn.id = 'cmdkOpt71-' + idx;
      btn.setAttribute('role', 'option');
      btn.tabIndex = -1;
      btn.setAttribute('aria-selected', String(idx === cmdkIndex));

      const icoWrap = E('span', null, 'cmdkItemIcon71');
      if (item.tone) icoWrap.dataset.tone = item.tone;
      icoWrap.append(svgEl(item.icon));

      const body = E('span', null, 'cmdkItemBody71');
      body.append(E('span', item.title, 'cmdkItemTitle71'), E('span', item.desc, 'cmdkItemDesc71'));

      const bdg = E('span', item.badge, 'cmdkItemBadge71');
      btn.append(icoWrap, body, bdg);
      btn.onmouseenter = () => { cmdkIndex = idx; highlightCmdk(false); };
      btn.onclick = () => { closeCmdk(); item.run(); };
      list.append(btn);
    });
    highlightCmdk(false);
  }

  function highlightCmdk(scroll = true) {
    const list = $('cmdkList71');
    if (!list) return;
    for (const b of qsa('.cmdkItem71', list)) {
      const sel = Number(b.dataset.cmdkIdx) === cmdkIndex;
      b.setAttribute('aria-selected', String(sel));
      if (sel) $('cmdkInput71')?.setAttribute('aria-activedescendant', b.id);
      if (sel && scroll) b.scrollIntoView({ block: 'nearest' });
    }
  }

  window.addEventListener('keydown', e => {
    if (e.isComposing || e.keyCode === 229 || e.repeat) return;
    if ((e.ctrlKey || e.metaKey) && !e.altKey && !e.shiftKey && e.key.toLowerCase() === 'k') {
      e.preventDefault();
      e.stopImmediatePropagation();
      openCmdk('all');
    }
  }, true);

  /* =========================================================================
     5. Zero-Friction Evidence Capture (Edit-Skip, Auto-OK, Drag&Drop, Editor Keys)
     ========================================================================= */
  // v0.73: 既定は「編集を省略しない」。true だと Shift+F8（撮影して編集）でも編集画面が開かなかった
  let skipEdit71 = false;
  let autoOk71 = false;
  try {
    const savedSkip = localStorage.getItem('ux71.skipEdit');
    if (savedSkip !== null) skipEdit71 = savedSkip === '1';
    autoOk71 = localStorage.getItem('ux71.autoOk') === '1';
  } catch {}

  function syncSkipEditPref() {
    if (typeof autoAnnotate !== 'undefined') autoAnnotate = !skipEdit71;
    const oldChk = $('autoAnnotate');
    if (oldChk) oldChk.checked = !skipEdit71;
  }

  if (typeof registerShot === 'function') {
    const origRegisterShot = registerShot;
    registerShot = function (img, edit = false) {
      const effectiveEdit = skipEdit71 ? false : edit;
      const res = origRegisterShot(img, effectiveEdit);
      if (res && autoOk71 && page === 'run' && !effectiveEdit) {
        requestAnimationFrame(() => {
          const okBtn = qs('.executionFlow54 .judge291 button[data-act="judge26"][data-result="OK"]');
          if (okBtn && !okBtn.disabled) {
            okBtn.click();
            notifySaved75('証跡登録 → 自動OK判定を実行しました', text => toast71(text, { kind: 'ok', sub: '「編集を省略＋自動OK」モード中' }));
          }
        });
      }
      return res;
    };
  }

  function enhanceEditorIframe() {
    try {
      const frame = $('engineFrame');
      const doc = frame?.contentDocument;
      if (!doc || !doc.body || doc.dataset.ux71Keys) return;
      doc.dataset.ux71Keys = '1';
      doc.addEventListener('keydown', e => {
        if (e.isComposing || e.keyCode === 229) return;
        const t = e.target;
        const typingHere = !!t?.closest?.('input,textarea,select,[contenteditable]');
        const ctrl = e.ctrlKey || e.metaKey;
        // v0.75: 押す先をボタンの文字で探すと、エンジン内の別の「保存」や隠れた「試験に戻る」を押してしまい、
        // エンジン自身の Ctrl+Enter（closeEditor）と二重に動いていた。親画面の決まったボタンだけを押し、エンジンへは渡さない
        if (ctrl && (e.key === 'Enter' || (!typingHere && e.key.toLowerCase() === 's'))) {
          if ($('editorOverlay')?.hidden) return;
          const bar = $('batchBar13');
          const nextBtn = $('batchNext13');
          const doneBtn = $('batchDone13');
          e.preventDefault();
          e.stopImmediatePropagation();
          if (!typingHere && bar && !bar.hidden && nextBtn && !nextBtn.disabled) nextBtn.click();
          else doneBtn?.click();
          return;
        }
        if (typingHere) return;
        if (e.ctrlKey || e.metaKey || e.altKey) return;
        const map = { '1': 'rect', '2': 'arrow', '3': 'number', '4': 'mask', '5': 'text', v: 'select' };
        const tool = map[e.key.toLowerCase()];
        if (tool) {
          const btn = doc.querySelector(`[data-tool="${tool}"]`) ||
            [...doc.querySelectorAll('button')].find(b => b.dataset.tool === tool || (tool === 'rect' && /赤枠/.test(b.textContent)) || (tool === 'arrow' && /矢印/.test(b.textContent)) || (tool === 'number' && /番号/.test(b.textContent)) || (tool === 'mask' && /マスク|隠す/.test(b.textContent)) || (tool === 'text' && /文字/.test(b.textContent)) || (tool === 'select' && /選択/.test(b.textContent)));
          if (btn) { e.preventDefault(); btn.click(); }
        }
      }, true);
    } catch {}
  }

  /* =========================================================================
     6. View-Specific Enhancements (All SVG Icons, Zero Emojis)
     ========================================================================= */
  function enhanceHeaderAndPaletteButton() {
    const searchBtn = $('searchButton41') || $('paletteButton41');
    if (searchBtn && !searchBtn.dataset.cmdk71) {
      searchBtn.dataset.cmdk71 = '1';
      searchBtn.replaceChildren(svgEl('command', 'sm71'), E('span', 'コマンド / 検索'));
      searchBtn.title = 'コマンドパレット・横断検索・チュートリアル (Ctrl+K または /)';
      searchBtn.onclick = e => { e?.preventDefault(); openCmdk('all'); };
    }
  }

  function enhanceBusinessFlowPage() {
    if (typeof page === 'undefined' || page !== 'assets' || typeof assetTab31 === 'undefined' || assetTab31 !== 'flows') return;

    const tools = qs('.flowTools44');
    if (tools && !$('openFlowBuilder71')) {
      const createBtn = iconBtn('plus', 'ビジュアル作成', 'primary small', () => openVisualFlowBuilder(null));
      createBtn.id = 'openFlowBuilder71';
      createBtn.title = '画面遷移図とシステム外業務（メール・バッチ・外部ファイル等）から業務フローを組み立て';

      const editCurrentBtn = iconBtn('edit', '表示中を編集', 'small', () => {
        const curId = $('flowPick31')?.value || '';
        openVisualFlowBuilder(curId || null);
      });
      editCurrentBtn.id = 'editFlowBuilder71';

      const syncEditBtn = () => {
        const curId = $('flowPick31')?.value || '';
        editCurrentBtn.hidden = !curId;
      };
      $('flowPick31')?.addEventListener('change', syncEditBtn);
      syncEditBtn();

      tools.prepend(createBtn, editCurrentBtn);
    }

    const lane = $('lane31');
    if (lane && !lane.dataset.kinds71) {
      lane.dataset.kinds71 = '1';
      const f = model31().flows.find(x => x.id === $('flowPick31')?.value);
      const rows = f ? f.actions : (typeof ordered === 'function' ? ordered().map(q => def31(q)) : []);
      const cards = qsa('.laneStep31', lane);
      cards.forEach((card, i) => {
        const d = rows[i];
        if (!d) return;
        const kid = inferStepKind(d);
        const k = KIND_MAP.get(kid) || STEP_KINDS[0];
        card.dataset.kind71 = kid;
        card.style.setProperty('--kindColor71', k.color);
        const feat = card.querySelector('.featureVisit40');
        if (feat && !feat.querySelector('.laneKindTag71')) {
          const tag = E('span', null, 'laneKindTag71');
          tag.append(svgEl(k.icon, 'sm71'), E('span', k.label));
          feat.prepend(tag);
        }
      });
    }
  }

  function enhanceDiagramPage() {
    if (typeof page === 'undefined' || page !== 'assets' || typeof assetTab31 === 'undefined' || assetTab31 !== 'edges') return;
    const tools = qs('.diagramCanvas32 .floatingTools54');
    if (tools && !$('graphToFlow71')) {
      const b = iconBtn('flow', '業務フロー作成', 'small', () => openVisualFlowBuilder(null));
      b.id = 'graphToFlow71';
      b.title = '画面遷移図を見ながらシステム外業務も含む業務フローを作成';
      const fold = qs('.foldTools57', tools);
      if (fold) fold.before(b); else tools.append(b);
    }
  }

  function enhanceDesignPage() {
    if (typeof page === 'undefined' || page !== 'design') return;
    const headRow = qs('.flow30 > .head > .row');
    if (!headRow) return;

    if (!$('designViewSwitch71')) {
      const sw = E('div', null, 'designViewSwitch71');
      sw.id = 'designViewSwitch71';
      sw.setAttribute('role', 'group');
      sw.setAttribute('aria-label', '設計表示モード');

      const bCard = iconBtn('list', 'カード設計', 'small');
      bCard.setAttribute('aria-pressed', 'true');

      const bGrid = iconBtn('table', '表形式で一括設計', 'small', () => {
        if (typeof gridDialog28 === 'function') gridDialog28();
        else $('tableButton41')?.click();
      });
      bGrid.setAttribute('aria-pressed', 'false');
      bGrid.title = 'Tabulator高速表でコピー＆ペースト・一括置換・Excelライク編集';
      sw.append(bCard, bGrid);
      headRow.prepend(sw);
    }
    const oldTbl = $('tableButton41');
    if (oldTbl) oldTbl.hidden = true;
  }

  function enhanceRunPage() {
    if (typeof page === 'undefined' || page !== 'run') return;
    syncSkipEditPref();
    const conf = qs('.executionFlow54 .confirmation291');
    if (!conf) return;

    const actRow = qs('.actions291', conf);
    if (actRow && !$('evidenceFastBar71')) {
      const bar = E('div', null, 'evidenceFastBar71');
      bar.id = 'evidenceFastBar71';

      const lbSkip = E('label');
      const chkSkip = E('input');
      chkSkip.type = 'checkbox';
      chkSkip.setAttribute('role', 'switch');
      chkSkip.checked = skipEdit71;
      chkSkip.onchange = () => {
        skipEdit71 = chkSkip.checked;
        try { localStorage.setItem('ux71.skipEdit', skipEdit71 ? '1' : '0'); } catch {}
        syncSkipEditPref();
        toast71(skipEdit71 ? '証跡登録時の編集画面を省略します（爆速モード）' : 'ファイル選択・撮影後に編集画面を開きます', { kind: 'info' });
      };
      lbSkip.append(chkSkip, E('span', '編集を省略して即登録'));

      const lbOk = E('label');
      const chkOk = E('input');
      chkOk.type = 'checkbox';
      chkOk.setAttribute('role', 'switch');
      chkOk.checked = autoOk71;
      chkOk.onchange = () => {
        autoOk71 = chkOk.checked;
        try { localStorage.setItem('ux71.autoOk', autoOk71 ? '1' : '0'); } catch {}
        toast71(autoOk71 ? '証跡登録と同時に自動でOK判定します' : '自動OK判定をオフにしました', { kind: 'info' });
      };
      lbOk.append(chkOk, E('span', '登録後に自動でOK判定'));

      bar.append(lbSkip, lbOk);
      actRow.after(bar);

      const dz = E('div', null, 'dropZone71');
      dz.id = 'dropZone71';
      dz.append(svgEl('uploadCloud'), E('span', 'ここに画像をドラッグ＆ドロップ（または Ctrl+V 貼付 / F8 撮影）'));
      dz.title = 'クリックでファイル選択、または画像をドラッグ＆ドロップして即登録';
      dz.onclick = () => $('imageFile')?.click();
      dz.addEventListener('dragover', e => { e.preventDefault(); dz.classList.add('dragOver71'); });
      dz.addEventListener('dragleave', () => dz.classList.remove('dragOver71'));
      dz.addEventListener('drop', e => {
        e.preventDefault();
        dz.classList.remove('dragOver71');
        const file = [...(e.dataTransfer?.files || [])].find(f => f.type.startsWith('image/'));
        if (!file) { toast71('画像ファイルをドロップしてください', { kind: 'warn' }); return; }
        if (typeof imageFile === 'function') imageFile(file, currentCase(), !skipEdit71);
      });
      bar.after(dz);
    }
  }

  function enhanceSettingsPage() {
    if (typeof page === 'undefined' || page !== 'other') return;
    const panel = qs('#main section.panel');
    if (!panel || $('shareReadyCard71')) return;
    const stats = getShareReadinessStats();
    const card = E('div', null, 'shareReadyCard71');
    card.id = 'shareReadyCard71';
    const title = E('strong');
    title.append(svgEl('link', 'sm71'), E('span', '将来のチーム共有に向けたデータ整合ステータス（自動維持）'));
    const row = E('div', null, 'shareReadyStats71');
    row.append(
      E('span', `UUID付与済みエンティティ：${stats.stamped} / ${stats.entities} 件`),
      E('span', `画像SHA-256ハッシュ化：${stats.hashed} / ${stats.images} 枚（ユニーク ${stats.unique} 枚）`)
    );
    card.append(title, row, E('small', '※すべての定義・試験・証跡へUUIDと更新メタデータ、画像コンテンツハッシュを非破壊で自動記録しています。', 'muted'));

    const projectGroup = qsa('.settingsGroup69', panel)[1] || panel;
    projectGroup.append(card);
  }

  /* =========================================================================
     7. Hook Lifecycle Safely
     ========================================================================= */
  if (typeof save === 'function') {
    const baseSave = save;
    save = function (...a) {
      hydrateShareMetadata(true);
      return baseSave(...a);
    };
  }
  if (typeof commit31 === 'function') {
    const baseCommit = commit31;
    commit31 = function (m, ev) {
      if (m) {
        for (const arr of [m.nodes, m.edges, m.flows, m.changes]) {
          for (const x of arr || []) stampMeta(x);
        }
      }
      return baseCommit(m, ev);
    };
  }

  let pending = false;
  function apply() {
    pending = false;
    // v0.75: 描画のたびに UUID などを書き込むと、画面を開いただけでデータが変わる。描画では中身を覚えるだけにし、書き込みは保存のときに行う
    rememberAll();
    enhanceHeaderAndPaletteButton();
    enhanceBusinessFlowPage();
    enhanceDiagramPage();
    enhanceDesignPage();
    enhanceRunPage();
    enhanceSettingsPage();
    enhanceEditorIframe();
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

  $('engineFrame')?.addEventListener('load', enhanceEditorIframe);
  new MutationObserver(schedule).observe(document.body, { childList: true, subtree: true });
  schedule();

  window.ux71 = {
    openVisualFlowBuilder,
    openCmdk,
    toast: toast71,
    getShareReadinessStats,
    STEP_KINDS,
    svgEl
  };
})();
