# Third-party provenance
Cytoscape.js 3.33.1 (MIT): https://github.com/cytoscape/cytoscape.js/tree/v3.33.1
License: https://raw.githubusercontent.com/cytoscape/cytoscape.js/v3.33.1/LICENSE
Actual source: local Gradio frontend asset `cytoscape.esm-5J0xJHOV.js`, 441644 bytes; original SHA256 `38944c926eef34939819338782c1f5a9000e0f4c92208d73d6eb1c5b57cb2695`.
Transformation: wrap in an IIFE, replace the final `export{ea as c};` with `window.Cytoscape38=ea;`, add a notice. Local asset SHA256 `865abc7a8d4ffef71ece2c089dfcf65cd8386dbb60839dd97a3badadbbe159b6`.
Browser test verifies version and actual graph layout, predecessor/successor calls. This is a locally available rebundled copy, not verified byte-for-byte against the official npm package. Its runtime does not fetch external resources. Upstream MIT license included. Full transitive license/provenance audit is still required before production redistribution; replace with a verified official distribution in a network-enabled approved environment. ELK, Tabulator, Anime.js etc. were not fetched; no fake vendor placeholders are bundled.


## ELK.js 0.9.3
- Upstream source: https://github.com/kieler/elkjs/tree/0.9.3 (release source also available through https://www.npmjs.com/package/elkjs/v/0.9.3). EPL-2.0, included LICENSE-elkjs.txt. Embedded Apache-2.0 notices preserved in the bundle.
- Local source: Notebook static source map `4915.40cb2376bca5e510bec1.js.map`, sourcesContent[1] (`../node_modules/elkjs/lib/elk.bundled.js`). Notebook third-party-licenses.json reports 0.9.3/EPL-2.0; license text extracted from that manifest. No modification to extracted bundle. SHA256 b0745abd7f23cd91690a1587e377edbe19fd7233c783300290936720546216d4.
- Official npm tarball could not be fetched due to DNS restriction. Not verified against upstream tarball; complete source/third-party compliance and security review required before production distribution.
- Browser tests execute the local ELK implementation (not a mock); no CDN dependency.

## v0.58
既存バンドルを変更せず継続使用。Anime.js npm取得を試したがEAI_AGAIN（DNS）、公式CDN配布物も取得不可。SortableJSも公式CDN配布物にアクセスできず、新規ライブラリは追加していない。代替実装はWeb Animations API、CSS、SVG、requestAnimationFrameおよび既存DOMイベント。参照した公式情報: https://animejs.com/documentation/getting-started/installation/ 、https://github.com/sortablejs/Sortable 。これらのライブラリを同梱・実導入したとの記載はしない。


## v0.59
既存実バンドルの変更なし。npmの名前解決制約を再確認し、新規外部パッケージの取得・導入は0件。配線補間はSVG/rAF、一覧演出は既存WAAPI、影響確認は既存データとDOM/CSSで実装。ライセンス・公式配布物照合の既存留保を継続する。

## v0.60: ユーザー提供のオフライン npm インストール済み資材
`TestEvidenceLibraries.zip` から必要なファイルだけ抽出。`received-manifest-v0.60.json` に入力ZIP SHA-256、各パッケージの名前・版・ライセンス宣言・lockfileの取得元およびSRI記録、使用ファイルのハッシュを記録。`received-package-lock.json` は受領した原本。抽出スクリプト `tools/import-received-vendor.py` を同梱。
- Anime.js 4.5.0 MIT: `motion58.pulse` の実アニメーション。その他は既存WAAPI/SVGを維持。
- SortableJS 1.15.7 MIT: シナリオ順のドラッグ。業務データの保存・ID検証は既存処理。
- Floating UI DOM/core 1.8.0 MIT: 右クリックの画面内配置。既存位置計算をフォールバックとして保持。
- Fuse.js 7.5.0 Apache-2.0: 横断検索のあいまい一致。受領したCJSを小さなIIFEでブラウザ用に包む。
- Lucide Static 1.81.0 ISC: 実SVGの32種の図形部分を抽出し既存の意味キーに接続。全アイコンの完全置換ではない。
- Driver.js 1.14.0 MIT: 操作ガイドから起動する画面ツアー。初期表示を妨げない。
上記のライセンスファイルは受領資材から同梱。Cytoscape/ELKは以前の来歴上の留保を維持する。
受領ZIPのCRC、lockfileと実package.jsonの19パッケージの版一致、採用ファイルのSHA-256を確認。公式tarballそのものは未受領であり、lockfileに記載されたSHA-512の原本との照合、脆弱性データベース照会、配布法務の最終審査は未実施。ネットワークを無効化したChromiumで実機能を確認した。
Dockview、Konva、Tom Select、Tabulator、Motionは受領済み・本体未導入。不要な全node_modulesの複製は本体ZIPに含めない。Tom Selectの推移依存 @orchidjs/sifter の独立ライセンスファイルが受領ZIPに見当たらないため、配布前のライセンス確認を追加すること。

## v0.61 additional integration
See received-manifest-v0.61.json for exact extracted file hashes. Tabulator 6.7.1, Tom Select 2.7.0 (complete bundle), Konva 10.11.0, Dockview Core 8.10.0, Motion 14.14.0 from user-provided installed snapshot. Konva bytes are embedded in the engineDocument to satisfy offline iframe CSP; raw source kept for provenance. Dockview Core README identifies it as internal; use is limited to an experimental workbench. Sifter README contains the Apache-2.0 grant/copyright; preserve it and full Apache 2.0 text (Tom Select/unicode-variants license). Independent Sifter LICENSE unavailable. Original tarball SRI and security/legal reviews not performed.

## v0.63
Lucide geometry expanded to 85 semantic keys (80 distinct received SVGs), using the same received archive; normalize inter-tag whitespace. The current derived asset supersedes the v0.60 geometry output. Exact source and output hashes: `lucide-manifest-v0.63.json`. Reproduce/verify with `tools/import-lucide63.py`. The v0.60 receipt manifest remains historical provenance. No new libraries or versions.

## v0.75: AutoAnimate 0.11.0（段階3）
- 取得元：npm の `@formkit/auto-animate` 0.11.0（`npm pack @formkit/auto-animate@0.11.0`）。MIT、Copyright 2022 FormKit Inc.。ライセンス文はパッケージの `LICENSE` を `LICENSE-auto-animate.txt` として同梱。
- tarball の shasum `823e0fccf40ddbe39692a6d3085e670ec7b19a8e` と integrity `sha512-UgxBCHi9eh+PvDbuh+E8tLuqIjhewypZ6ueDFSu8cf3BjdGmTUcrt0AGQzKzoZ/TADlX0vS1xQftZpKx084Wpw==` が、npm レジストリの記録と一致することを確かめた。
- 変換：パッケージの `index.min.js`（ES モジュール、import なし）の末尾の `export{G as autoAnimate,…}` を `window.autoAnimate=G;` に置き換え、即時関数で包んで `auto-animate-0.11.0.local.js` とした。ほかは書き換えていない。
- SHA-256：元の `index.min.js` `ea59d856a637d1ac13c88752007f81eb5c690f8e57ede4baaf01abd4a4d8506e`、同梱の `auto-animate-0.11.0.local.js` `36c8e107331ad380a04e1b87e3d305e41b01b77a5a6ad52e436152e3c3dcfb1d`。
- 使い方：`scripts/motion75.js` が、一覧の親要素に `autoAnimate()` を付ける。動きの長さは「表示・操作設定」の動きの量に合わせ、無効のときと OS の「動きを減らす」のときは止める。

## v0.75: Preact 10.29.8・htm 3.1.1・signals（段階4）
- 取得元：npm の次の4つのパッケージ（`npm pack <名前>@<版>`）。tarball の shasum と integrity が、npm レジストリの記録と一致することを確かめた。

  | パッケージ | ライセンス | shasum | integrity |
  |---|---|---|---|
  | `preact` 10.29.8 | MIT | `fc85b82dc2474e245b1430b51781d417361f5fc3` | `sha512-ej2aVZ+vZ8WO7tvlQWRM9N63A0KzF9q4mWJfDUHgYaIofWY9hu74QdnQrjoPMmZi2/nZ5gN0bJCQF49xQqx09Q==` |
  | `htm` 3.1.1 | Apache-2.0 | `49266582be0dc66ed2235d5ea892307cc0c24b78` | `sha512-983Vyg8NwUE7JkZ6NmOqpCZ+sh1bKv2iYTlUkzlWmA5JD2acKoxd4KVxbMmxX/85mtfdnDmTFoNKcg5DGAvxNQ==` |
  | `@preact/signals` 2.11.4 | MIT | `8f8b7f125bfb15b3b6e491428fe4b205375799ba` | `sha512-Rb+5RPo9gWSaHtzJeauhHxiC8KP/IF2DEPkHPEOGOnuy2wnJzRqyeLRankUCYd6ADqtxS6GnWGv6Ie343d8aYw==` |
  | `@preact/signals-core` 1.14.5 | MIT | `2bde5271088aac1c0d580770da1333502b70be9e` | `sha512-vcRv7Ityz5JVmeiVqIluLFzT/PDS/AlhHUpw3/aUWqcVUs6bDGIPXE/6RSC4evBNWYvnniozg5Syfj33al3gkg==` |

- ライセンス文：各パッケージの `LICENSE`（htm は `LICENSE` の Apache-2.0 全文）を、`LICENSE-preact.txt`・`LICENSE-htm.txt`・`LICENSE-preact-signals.txt`・`LICENSE-preact-signals-core.txt` として同梱した。
- 版の選び方：Preact 11 は ES モジュールだけの配布で、ビルドの手順なしに `<script>` で読めないため、UMD 版のある 10 系の最新を使う。
- 変換：次の5つの UMD 版を、この順に書き換えずに並べ、`define`・`module`・`exports` を `undefined` にする関数で包んで `preact-10.29.8-signals-htm.local.js` とした（AMD・CommonJS として読まれず、`window.preact`・`preactHooks`・`preactSignalsCore`・`preactSignals`・`htm` に入るようにするため）。各ファイルの前に、元のファイル名を書いた注記を入れている。

  | 元のファイル | SHA-256 |
  |---|---|
  | `preact/dist/preact.min.umd.js` | `aa558e32247d4ccea18c5addbb0311bc1771bf39734185be01dc0c3c4cf3fd6d` |
  | `preact/hooks/dist/hooks.umd.js` | `5c29238e5dc99df306d7f7fff038591a397cfcfabb59f81fbdef43d670aa0566` |
  | `@preact/signals-core/dist/signals-core.min.js` | `5a52c54174e2c53df319d397237216c77eba7eee86793945a514530037fabf50` |
  | `@preact/signals/dist/signals.min.js` | `bbed51d9447c1a9be6eef3767b81f716ed163e6d37a66ee1dd5730ff90e99d6a` |
  | `htm/dist/htm.umd.js` | `7a31776e04bd4afde0d4308177d26f377716fcf7e4bd70be590746d6aa594f08` |

- 同梱の `preact-10.29.8-signals-htm.local.js` の SHA-256：`56779eb349347121c7b79e95163ca2bfcc35f63b034dd203f58ab87bdbca438f`
- 使い方：試験実施の画面（`scripts/run73.js`）と業務フローのビルダー（`scripts/ux71_nextgen.js`）を、Preact の部品として描く。

## v0.75: uPlot 1.6.32（段階5）
- 取得元：npm の `uplot` 1.6.32（`npm pack uplot@1.6.32`）。MIT、Copyright (c) 2022 Leon Sorokin。ライセンス文はパッケージの `LICENSE` を `LICENSE-uplot.txt` として同梱。
- tarball の shasum `c800a63b432bad692d6d746f44f0882aa73a49ae` と integrity `sha512-KIMVnG68zvu5XXUbC4LQEPnhwOxBuLyW1AHtpm6IKTXImkbLgkMy+jabjLgSLMasNuGGzQm/ep3tOkyTxpiQIw==` が、npm レジストリの記録と一致することを確かめた。
- 変換なし：パッケージの `dist/uPlot.iife.min.js`（`window.uPlot` に入る即時関数の版）を `uplot-1.6.32.local.js` として、`dist/uPlot.min.css` を `uplot-1.6.32.local.css` として、書き換えずに同梱した。
- SHA-256：`uplot-1.6.32.local.js` `19c8d4c6ad88929a79f4ae49d6f7161566dfd0ba3d15cc495e974f787eb78f1f`（元の `uPlot.iife.min.js` と同じ）、`uplot-1.6.32.local.css` `df630c6a8d6f8eeaff264b50f73ce5b114f646ffd9a0bb74f049b0a00135fa04`（元の `uPlot.min.css` と同じ）。
- 使い方：`scripts/chart75.js` が、試験サマリーに「判定の進み具合」のグラフを描く。外部への通信はしない。

## v0.75 段階6
画面（vendor）に足したライブラリはない。アプリ本体（C#）に NuGet パッケージの Serilog 4.4.0（Apache-2.0）、Serilog.Sinks.File 7.0.0（Apache-2.0）、Velopack 1.2.161（MIT）と、開発用の道具 vpk 1.2.161（MIT）を足した。NuGet パッケージはリポジトリに同梱せず、ビルドのときに nuget.org から取得する。由来とライセンスは `docs/外部ライブラリ.md` に書いた。
