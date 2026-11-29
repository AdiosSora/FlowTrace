// FlowTrace v0.74 サンプルシステム「植物の観察記録」
//
// 画面遷移図 → 業務フロー → 試験シナリオ の順に、アプリ自身の仕組みでプロジェクトを組み立てる。
// 1. 画面・機能（ノード）と画面遷移（エッジ）を定義する
// 2. 記録から振り返りまでの業務フローを、遷移の定義をつないで作る
// 3. 業務フローを既存の import31 で試験シナリオに変換する
// 呼び出し：window.buildFlowTraceSample()（今のプロジェクトをサンプルで置き換えるため、確認してから呼ぶ）
(function () {
  'use strict';

  function build() {
    // 1. 画面・機能（ノード）
    const nodes = [
      ['q1', '庭の見取り図画面', '区画を指定', '記録する', '画面'],
      ['q2', '観察カード作成画面', '花を書きとめる', '記録する', '画面'],
      ['q3', '観察記録テーブル', '保存内容', '記録する', 'DB'],
      ['q4', '天気情報サービス', '空模様の受け取り', '記録する', '外部システム'],
      ['q5', '写真の整理バッチ', '撮影順の整理', '調べる', 'バッチ'],
      ['q6', '似た植物の候補画面', '候補の見くらべ', '調べる', '画面'],
      ['q7', '植物名の手がかりテーブル', '手がかりの控え', '調べる', 'DB'],
      ['q8', '開花日の並べ直しバッチ', '日付順の作り直し', '振り返る', 'バッチ'],
      ['q9', '季節の移り変わり画面', '年をまたぐ見返し', '振り返る', '画面'],
      ['q10', '観察しおり', '一枚にまとめる', '振り返る', '帳票'],
    ].map(([id, target, feature, group, type]) => ({ id, target, feature, group, type }));
    const node = id => nodes.find(n => n.id === id);
    const env = '結合試験環境（サンプル）';

    // 各ノードでの操作と確認（試験の元になる定義）
    const def = (id, actor, op, checks, kind = 'image') => {
      const d = transitionDef31(node(id), actor, env, op, checks[0], kind);
      d.checks = checks;
      d.steps = checks.map((check, k) => ({ ...d.steps[0], check, sameOperation24: k > 0 }));
      return d;
    };
    const defs = {
      plot: def('q1', '観察する人', '見取り図で花が咲いた区画を指定する', ['指定した区画の名前が見出しに出ている']),
      card: def('q2', '観察する人', '呼び名と花の色、気づいたことを書いて保存する', ['保存したカードを開き直しても同じ内容が読める', '花の色が選んだ色の名前で示される', '呼び名が仮のものだと分かる印が付く']),
      weather: def('q4', 'システム', '観察した日の空模様を受け取る', ['受け取った日付と空模様が記録の行に残る', '受け取れなかった日は、そのことが行から読める'], 'text'),
      tidy: def('q5', 'システム', '添えた写真を撮影した順に整理する', ['整理した枚数と対象のカード番号がログで分かる'], 'text'),
      compare: def('q6', '一緒に調べる人', '候補の写真を横に置いて、似ている点と違う点を書き足す', ['書き足した内容に書いた人の名前が付く']),
      clue: def('q7', '一緒に調べる人', '手がかりテーブルをカード番号で絞り込み、書き足した順に行を読んで書いた人を確かめる', ['書き足した手がかりが一件ずつ別の行にある', '元の呼び名の行は書き換わっていない'], 'table'),
      sort: def('q8', 'まとめる人', '一年分の開花日を並べ直す処理を動かす', ['同じ日の記録も抜けずに処理件数へ数えられている'], 'text'),
      years: def('q9', 'まとめる人', '同じ区画について、今年と前の年を切り替えて見る', ['切り替えた年の写真だけが並ぶ', '記録がない月は空欄のまま残る']),
      booklet: def('q9', 'まとめる人', '残したい記録を選んで観察しおりにする', ['選んだ記録の件数としおりに載った件数が同じ']),
      stored: def('q3', '観察する人', '観察記録テーブルで保存した行を探す', ['探した行にカード番号と観察日がある'], 'table'),
    };

    // 2. 画面遷移（エッジ）。def は遷移元の画面での操作
    const edges = [
      ['q1', 'q2', '画面遷移', defs.plot],
      ['q2', 'q4', '呼出', defs.card],
      ['q4', 'q3', 'DB確認', defs.weather],
      ['q2', 'q3', 'DB確認', defs.card],
      ['q2', 'q5', '呼出', defs.card],
      ['q5', 'q6', '業務引継ぎ', defs.tidy],
      ['q6', 'q7', 'DB確認', defs.compare],
      ['q3', 'q8', '呼出', defs.stored],
      ['q7', 'q8', '呼出', defs.clue],
      ['q8', 'q9', '業務引継ぎ', defs.sort],
      ['q9', 'q10', 'ファイル出力', defs.booklet],
      ['q8', 'q10', 'ファイル出力', defs.sort],
    ].map(([from, to, type, d], i) => ({ id: 'e' + (i + 1), from, to, type, def: clone(d) }));

    // 3. 業務フロー：書きとめる人から調べる人、まとめる人へ順に書き足していく
    const flowActions = [defs.plot, defs.card, defs.weather, defs.tidy, defs.compare, defs.clue, defs.sort, defs.years, defs.booklet];
    const model = {
      version: 1, nodes, edges,
      flows: [{ id: 'flowGarden', name: '庭の花を書きとめて年ごとに見返す', actions: flowActions }],
      changes: [{
        id: 'chgPalette', name: '花の色を色見本から選ぶ改修',
        description: '自由に書いていた花の色を、色見本から一つ選ぶ形へ改める。以前に書いた色の言葉をどう扱うかも合わせて調べる。',
        impacts: [
          { node: 'q2', kind: '直接影響', reason: '色を書く欄が色見本に置き換わる' },
          { node: 'q6', kind: '間接影響', reason: '候補を色で絞るときの当てはまり方' },
          { node: 'q9', kind: '間接影響', reason: '前の年の記録に残る色の言葉の表示' },
          { node: 'q3', kind: '回帰試験', reason: '色以外の列が今までどおり保存されるか' },
          { node: 'q10', kind: '未確認', reason: '白黒で印刷したときの色の伝わり方' },
        ],
      }],
    };

    D = blankProject();
    D.project = 'FlowTrace サンプル・植物の観察記録';
    sid = D.scenarios[0].id;
    ensureData();
    D.dismiss25 = true;
    S().name = '庭の花を書きとめて年ごとに見返す（サンプル）';
    S().pre = '見取り図に「ひだまりの庭（架空）」の区画がある';
    S().data = '東の花壇 ／ 仮の呼び名「青いベル」 ／ うす紫';
    validateAssets31(model);
    D.assets31 = model;
    import31([{ id: 'flowGarden', type: 'flow', defs: flowActions }], 'chgPalette');
    assetChange31 = 'chgPalette';
    selection = ordered()[0]?.c.id || null;
    save();
    return D;
  }

  window.buildFlowTraceSample = build;
})();
