// v0.75 段階5: 進み具合のグラフ（uPlot）。
// 試験サマリー（集計の画面）に「判定の進み具合」を足す。確認項目ごとに判定を入れた日時（expected[].at）を日ごとにまとめ、
// 判定済み・OK・NG の数をその日までの合計として線で描く。破線は確認項目の総数で、線が破線に届けば全部の判定が入ったことになる。
// 読むだけで、プロジェクトのデータ D は変えない。
(() => {
  'use strict';
  const DAY = 86400;
  const COLORS = { judged: '#245cbd', ok: '#1f8a4c', ng: '#c4352b', total: '#7a8796' };
  let plot = null, watch = null, queued = false;

  // 日付の区切り（その日の0時、秒）
  const dayOf = iso => { const d = new Date(iso); if (Number.isNaN(d.getTime())) return null; d.setHours(0, 0, 0, 0); return d.getTime() / 1000; };

  // 対象の確認項目から、日ごとの合計を作る
  function series(checks) {
    const days = new Map();
    for (const e of checks) {
      if (e.result !== 'OK' && e.result !== 'NG') continue;
      const t = e.at && dayOf(e.at);
      if (t == null) continue;
      const v = days.get(t) || { ok: 0, ng: 0 };
      v[e.result === 'OK' ? 'ok' : 'ng']++;
      days.set(t, v);
    }
    const xs = [...days.keys()].sort((a, b) => a - b);
    if (!xs.length) return null;
    // 1日だけのときも線に見えるよう、前の日を0として足す
    if (xs.length === 1) { xs.unshift(xs[0] - DAY); days.set(xs[0], { ok: 0, ng: 0 }); }
    let ok = 0, ng = 0;
    const okS = [], ngS = [], judged = [], total = [];
    for (const x of xs) {
      const v = days.get(x);
      ok += v.ok; ng += v.ng;
      okS.push(ok); ngS.push(ng); judged.push(ok + ng); total.push(checks.length);
    }
    return { data: [xs, judged, okS, ngS, total], ok, ng, total: checks.length, from: xs[0], to: xs.at(-1) };
  }

  function scopeChecks() {
    const scope = (typeof all !== 'undefined' && all) ? D.scenarios : [S()];
    return scope.flatMap(flat).flatMap(q => q.c.expected || []);
  }

  const fmt = t => { const d = new Date(t * 1000); return `${d.getMonth() + 1}/${d.getDate()}`; };

  function draw(host, s) {
    const box = host.querySelector('.chart75Plot');
    if (plot) { plot.destroy(); plot = null; }
    box.textContent = '';
    const ink = getComputedStyle(host).color || '#1b2733';
    // 合計はその日の判定が入った時点で増えるので、階段状に描く
    const step = uPlot.paths.stepped({ align: 1 });
    const axis = { stroke: ink, grid: { stroke: 'rgb(127 140 155 / 22%)' }, ticks: { stroke: 'rgb(127 140 155 / 35%)' } };
    plot = new uPlot({
      width: Math.max(280, box.clientWidth || host.clientWidth - 32),
      height: 220,
      cursor: { drag: { x: false, y: false } },
      legend: { live: true },
      scales: { x: { time: true }, y: { range: (u, lo, hi) => [0, Math.max(1, hi)] } },
      axes: [{ ...axis, incrs: [DAY, 2 * DAY, 7 * DAY, 14 * DAY, 30 * DAY, 90 * DAY], values: (u, ticks) => ticks.map(fmt), space: 60 }, { ...axis, size: 44 }],
      series: [
        { label: '日付', value: (u, v) => v == null ? '–' : fmt(v) },
        { label: '判定済み', stroke: COLORS.judged, paths: step, width: 2, fill: 'rgb(36 92 189 / 8%)' },
        { label: 'OK', stroke: COLORS.ok, paths: step, width: 2 },
        { label: 'NG', stroke: COLORS.ng, paths: step, width: 2 },
        { label: '確認の総数', stroke: COLORS.total, width: 1.5, dash: [6, 5], points: { show: false } }
      ]
    }, s.data, box);
  }

  function mount() {
    queued = false;
    const main = document.getElementById('main');
    const old = main?.querySelector('.chart75');
    if (page !== 'summary' || !main) { if (plot) { plot.destroy(); plot = null; } return; }
    const anchor = main.querySelector('.progress25') || main.querySelector('.metrics');
    if (!anchor || typeof uPlot !== 'function') return;
    const s = series(scopeChecks());
    const key = JSON.stringify(s?.data || null);
    if (old && old.dataset.key75 === key && old.previousElementSibling === anchor) return;
    old?.remove();
    const host = document.createElement('section');
    host.className = 'panel pad chart75';
    host.dataset.key75 = key;
    host.setAttribute('aria-labelledby', 'chart75Title');
    const sum = s ? `${fmt(s.from)}〜${fmt(s.to)}に ${s.ok + s.ng}/${s.total} 件の判定を入れました（OK ${s.ok}件・NG ${s.ng}件）。` : '';
    host.innerHTML = `<h2 id="chart75Title">判定の進み具合</h2>
      <p class="chart75Note">日ごとに、判定を入れた確認の数をその日までの合計で描きます。破線は確認の総数です。</p>
      ${s ? `<p class="chart75Sum" role="status">${sum}</p><div class="chart75Plot" role="img" aria-label="判定の進み具合のグラフ。${sum}"></div>`
          : '<p class="chart75Empty">まだ判定が入っていません。試験実施の画面で OK・NG を入れると、ここに進み具合が出ます。</p>'}`;
    anchor.after(host);
    if (s) draw(host, s);
    watch?.disconnect();
    if (s && 'ResizeObserver' in window) {
      let w = host.clientWidth;
      watch = new ResizeObserver(() => { if (Math.abs(host.clientWidth - w) < 8 || !plot) return; w = host.clientWidth; plot.setSize({ width: Math.max(280, host.querySelector('.chart75Plot').clientWidth), height: 220 }); });
      watch.observe(host);
    }
  }

  const schedule = () => { if (!queued) { queued = true; requestAnimationFrame(mount); } };
  const base = render;
  // eslint-disable-next-line no-global-assign
  render = function (...a) { const v = base(...a); schedule(); return v; };
  schedule();
  window.chart75 = { series, mount, get plot() { return plot; } };
})();
