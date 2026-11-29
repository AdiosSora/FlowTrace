// v0.75 D-10・D-12・F-5: 案内と通知を1か所ずつに分ける。
// - モードの案内（「〜をクリックしてください」など）は、資産画面の上の帯（#assetNotice312）だけに出す。右下の通知には出さない。
// - 結果やエラーは右下の通知だけに出す。帯には残さない（別のタブへ移っても古い文が残らない）。
// - 帯は図に重ねて出し、図の位置をずらさない。
// - 帯の案内は、保存したとき・ダイアログを開いたとき・Esc・取消・画面やタブの切り替えで消す。
(() => {
  const HINT = /クリック|選択して|選んで|ドラッグ/;
  const ERROR = /失敗|エラー|できません|不正/;
  const band = () => document.getElementById('assetNotice312');
  const isHint = text => HINT.test(text) && !ERROR.test(text);

  function clearHint() {
    const n = band();
    if (!n || !n.dataset.hint75) return;
    n.hidden = true;
    n.textContent = '';
    delete n.dataset.hint75;
  }

  // 帯を図の上端に重ねる。図がないタブでは本文の上端に重ねる
  function place(n) {
    const host = n.parentElement;
    if (!host) return;
    host.classList.add('noticeHost75');
    const diagram = host.querySelector('.diagram31');
    const top = diagram ? diagram.getBoundingClientRect().top - host.getBoundingClientRect().top + 8 : 0;
    n.style.top = Math.max(0, Math.round(top)) + 'px';
  }

  function showHint(n, text) {
    n.hidden = false;
    n.textContent = text;
    n.dataset.hint75 = '1';
    place(n);
  }

  // inner には ux71 の右下の通知も含まれる。案内のときは inner を呼ばないので、右下には出ない
  const inner = notify;
  notify = function (t) {
    const text = String(t ?? '');
    const n = band();
    if (page === 'assets' && n && !dlg.open && isHint(text)) {
      showHint(n, text);
      return;
    }
    if (!n) return inner(t);
    // 内側の処理は資産画面の文を帯に入れるため、呼んだあとで帯を元の状態（案内か非表示）に戻す
    const kept = n.dataset.hint75 ? n.textContent : null;
    const result = inner(t);
    if (n.isConnected && kept !== null) showHint(n, kept);
    else if (n.isConnected) { n.hidden = true; n.textContent = ''; }
    return result;
  };

  const innerSave = save;
  save = function (...args) {
    clearHint();
    return innerSave.apply(this, args);
  };

  const innerSetPage = setPage;
  setPage = function (...args) {
    clearHint();
    return innerSetPage.apply(this, args);
  };

  document.addEventListener('keydown', e => { if (e.key === 'Escape') clearHint(); }, true);
  document.addEventListener('click', e => {
    const b = e.target.closest?.('button');
    if (!b) return;
    const label = b.textContent.trim();
    if (/取消|キャンセル/.test(label) || b.closest('.assetTabs31')) clearHint();
  }, true);
  new MutationObserver(() => { if (dlg.open) clearHint(); }).observe(dlg, { attributes: true, attributeFilter: ['open'] });

  window.notice75 = { clearHint, isHint };
})();
