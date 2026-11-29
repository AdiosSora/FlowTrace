// FlowTrace v0.74 ミニコントローラーへ送る「現在の試験」の情報を補う
//
// 従来の送信内容（type:'context'）はそのままにして、ミニコントローラーの簡易表示に使う項目だけを足す。
// 足す項目：試験番号（S1-02）・操作内容・確認の位置（1/2）・その確認の証跡数と不足・全体の判定済み件数・試験の状態。
(function () {
  'use strict';
  const webview = window.chrome?.webview;
  if (!webview?.postMessage) return;
  const original = webview.postMessage.bind(webview);

  function extra() {
    const rows = ordered();
    const done = rows.filter(q => ['OK', 'NG', '保留'].includes(state(q.c))).length;
    const c = page === 'run' ? currentCase() : null;
    if (!c) return { no: '', action: '', checkNo: 0, checkCount: 0, evidence: 0, evidenceOk: true, done, total: rows.length, status: '' };
    const f = c.focus || 0;
    const detail = c.expected[f] ? proofDetail293(c, f) : null;
    return {
      no: typeof window.testNo73 === 'function' ? window.testNo73(c) : '',
      action: c.action || c.name || '',
      checkNo: c.expected.length ? f + 1 : 0,
      checkCount: c.expected.length,
      evidence: detail ? detail.linked.length : 0,
      evidenceOk: detail ? !!detail.good : true,
      done,
      total: rows.length,
      status: state(c),
    };
  }

  webview.postMessage = function (message) {
    if (message && message.type === 'context') {
      try { message = Object.assign({}, message, extra()); } catch (err) { console.warn('mini74', err); }
    }
    return original(message);
  };
})();
