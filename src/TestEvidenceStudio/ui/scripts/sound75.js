// v0.75 段階5: 効果音。初期値はオフ。「表示・操作設定」で選ぶ（この端末の設定。プロジェクトのデータ D には入れない）。
// 音は Web Audio で短い音を合成して鳴らす（音のファイルは持たない）。鳴らすのは次のときだけ。
// - 判定を付けたとき（OK・NG・保留で音を変える）
// - 証跡を撮影・登録したとき
(() => {
  'use strict';
  const KEY = 'ux75.sound';
  const LEVELS = { off: 0, soft: 0.04, standard: 0.09 };
  const read = () => { try { const v = localStorage.getItem(KEY); return v in LEVELS ? v : 'off'; } catch { return 'off'; } };
  let level = read();
  let ctx = null;

  function audio() {
    if (ctx) return ctx;
    const A = window.AudioContext || window.webkitAudioContext;
    if (!A) return null;
    try { ctx = new A(); } catch (err) { console.warn('sound75', err); ctx = null; }
    return ctx;
  }

  // notes: [周波数, 始まり(秒), 長さ(秒)] の並び
  function tone(notes, type = 'sine') {
    const gain = LEVELS[level] || 0;
    if (!gain) return false;
    const a = audio();
    if (!a) return false;
    if (a.state === 'suspended') a.resume().catch(() => {});
    const t0 = a.currentTime + 0.01;
    for (const [freq, at, len] of notes) {
      const o = a.createOscillator();
      const g = a.createGain();
      o.type = type;
      o.frequency.value = freq;
      g.gain.setValueAtTime(0.0001, t0 + at);
      g.gain.exponentialRampToValueAtTime(gain, t0 + at + 0.012);
      g.gain.exponentialRampToValueAtTime(0.0001, t0 + at + len);
      o.connect(g).connect(a.destination);
      o.start(t0 + at);
      o.stop(t0 + at + len + 0.02);
    }
    return true;
  }

  const SOUNDS = {
    ok: () => tone([[660, 0, 0.09], [880, 0.07, 0.14]]),
    ng: () => tone([[330, 0, 0.12], [247, 0.1, 0.18]], 'triangle'),
    hold: () => tone([[523, 0, 0.12]], 'triangle'),
    shot: () => tone([[1400, 0, 0.03], [900, 0.03, 0.05]], 'square')
  };
  let played = [];   // 試験で鳴った音を確かめるための記録（最後の20件）
  function play(name) {
    const f = SOUNDS[name];
    if (!f || !f()) return false;
    played = [...played.slice(-19), name];
    return true;
  }

  // 判定のボタン（試験実施の画面）。押したあと、判定が付いたことを確かめてから鳴らす
  const RESULT = { OK: 'ok', NG: 'ng', '保留': 'hold' };
  document.addEventListener('click', e => {
    const b = e.target.closest?.('[data-act="judge26"][data-result]');
    if (!b || b.disabled || !level || level === 'off') return;
    setTimeout(() => play(RESULT[b.dataset.result] || 'hold'), 0);
  });

  // 撮影・画像の登録。証跡の数が増えたときだけ鳴らす
  const shots = () => { try { return currentCase()?.shots?.length ?? 0; } catch { return 0; } };
  if (typeof registerShot === 'function') {
    const base = registerShot;
    registerShot = function (...args) {
      const before = shots();
      const r = base.apply(this, args);
      const after = () => { if (shots() > before) play('shot'); };
      if (r && typeof r.then === 'function') r.then(after, () => {}); else after();
      return r;
    };
  }

  /* ===== 表示・操作設定 ===== */
  function fields() {
    return `<label class="field">効果音<select name="sound75"><option value="off">なし</option><option value="soft">小さめ</option><option value="standard">標準</option></select></label>`
      + `<p class="muted sound75Note">判定を付けたときと、証跡を撮影したときに短い音を鳴らします。<button type="button" class="small" data-sound75-try>試しに鳴らす</button></p>`;
  }
  function set(v) {
    level = v in LEVELS ? v : 'off';
    try { localStorage.setItem(KEY, level); } catch (err) { console.warn('sound75 save', err); }
  }
  const A60 = window.appearance60;
  if (A60) {
    const { fields: f0, initForm: i0, saveForm: s0 } = A60;
    window.appearance60 = {
      ...A60,
      fields: () => (f0?.() || '') + fields(),
      initForm: d => {
        i0?.(d);
        const sel = d.querySelector('[name=sound75]');
        if (sel) sel.value = level;
        d.querySelector('[data-sound75-try]')?.addEventListener('click', () => {
          const keep = level;
          level = sel?.value || keep;
          if (!play('ok')) notify?.('効果音が「なし」になっています');
          level = keep;
        });
      },
      saveForm: form => { s0?.(form); if (form.has('sound75')) set(String(form.get('sound75'))); }
    };
  }

  window.sound75 = { play, set, get level() { return level; }, get played() { return [...played]; } };
})();
