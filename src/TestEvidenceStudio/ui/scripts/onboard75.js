// v0.75 段階5: 初回ガイドのアニメーション。
// 初めてホームを開いた人に「はじめての方へ」の案内を出し、定義 → 設計 → 実施 → 集計の流れを、順に光る動きで見せる。
// 案内から「画面を見ながら操作ガイド」（driver.js のツアー、vendor60.tour）を始められる。
// 閉じるかツアーを始めると端末（localStorage）に記録し、次からは出さない。「表示の初期化」でまた出る。
// 動きは「表示・操作設定」の動きの量に合わせ、「無効」や OS の「動きを減らす」では止めて全部を並べて見せる。
// プロジェクトのデータ D は変えない。
(() => {
  'use strict';
  const KEY = 'ux75.onboard';
  const STEPS = [
    ['定義', '画面と遷移を登録する', 'design'],
    ['設計', '試験と期待結果を決める', 'design'],
    ['実施', '画面を撮って判定する', 'run'],
    ['集計', '進み具合と成果物を見る', 'summary']
  ];
  const isDone = () => { try { return localStorage.getItem(KEY) === 'done'; } catch { return false; } };
  const markDone = () => { try { localStorage.setItem(KEY, 'done'); } catch (err) { console.warn('onboard75 save', err); } };
  const moving = () => window.motion58?.enabled ? window.motion58.enabled() : !matchMedia('(prefers-reduced-motion: reduce)').matches;
  let queued = false;

  function card() {
    const box = document.createElement('section');
    box.className = 'panel pad onboard75';
    box.setAttribute('aria-labelledby', 'onboard75Title');
    box.dataset.motion75 = moving() ? 'on' : 'off';
    box.innerHTML = `<div class="onboard75Head"><h2 id="onboard75Title">はじめての方へ：FlowTrace の流れ</h2>
      <button type="button" class="small onboard75Close" data-onboard75="close" aria-label="はじめての方への案内を閉じる">${I('close')}閉じる</button></div>
      <p class="onboard75Lead">試験の証跡は、次の4つの作業でまとめます。左から順に進めます。</p>
      <ol class="onboard75Steps">${STEPS.map(([t, d], i) => `<li style="--i75:${i}"><b><span class="onboard75No">${i + 1}</span>${t}</b><small>${d}</small></li>`).join('')}</ol>
      <div class="row onboard75Act"><button type="button" class="primary" data-onboard75="tour">${I('help')}画面を見ながら操作ガイドを始める</button>
      <button type="button" class="small" data-onboard75="close">${I('clock')}あとで見る</button></div>`;
    return box;
  }

  function mount() {
    queued = false;
    const main = document.getElementById('main');
    const has = main?.querySelector('.onboard75');
    if (page !== 'home42' || isDone()) { has?.remove(); return; }
    const home = main?.querySelector('.home42');
    if (!home || has) return;
    home.before(card());
  }

  document.addEventListener('click', e => {
    const b = e.target.closest?.('[data-onboard75]');
    if (!b) return;
    markDone();
    b.closest('.onboard75')?.remove();
    if (b.dataset.onboard75 === 'tour') window.vendor60?.tour?.();
  });

  const schedule = () => { if (!queued) { queued = true; requestAnimationFrame(mount); } };
  const base = render;
  // eslint-disable-next-line no-global-assign
  render = function (...a) { const v = base(...a); schedule(); return v; };

  // 「表示の初期化」では、案内をもう一度出す
  const reset0 = window.resetViews60;
  window.resetViews60 = (...args) => {
    const r = reset0?.(...args);
    try { localStorage.removeItem(KEY); } catch { /* 端末に残せないときは、そのまま */ }
    schedule();
    return r;
  };
  // 「表示・操作設定」に「表示の初期化」のボタンを置く。
  // 段階5で、初回ガイドと業務遷移図の並べ方を初めに戻す処理（resetViews60）は作ったが、画面から呼ぶ所がなかった。
  const A60 = window.appearance60;
  if (A60) {
    const { fields: f0, initForm: i0 } = A60;
    window.appearance60 = {
      ...A60,
      fields: () => (f0?.() || '') + '<p class="muted reset75">初回の案内と、業務遷移図の並べ方を初めの状態に戻します（この端末の表示だけ。試験のデータは変わりません）。'
        + '<button type="button" class="small" data-reset75>表示の初期化</button></p>',
      initForm: d => {
        i0?.(d);
        d.querySelector('[data-reset75]')?.addEventListener('click', () => {
          window.resetViews60?.();
          window.notify?.('表示を初めの状態に戻しました');
        });
      }
    };
  }

  schedule();
  window.onboard75 = { mount, get done() { return isDone(); } };
})();
