# 試験だけで使うライブラリの由来

このフォルダーのファイルは、`tests/` の試験が読み込むだけです。アプリ（`src/TestEvidenceStudio/ui/vendor`）には入れず、FlowTrace の配布物にも含みません。

## axe-core 4.14.1（v0.75 段階7）

- 用途: `tests/a11y75.py` で、主な画面のアクセシビリティを WCAG 2.2 AA までの規則で自動検査する。
- 取得元: npm の `axe-core@4.14.1`（`npm pack axe-core@4.14.1` で取得した tarball）。
  - 上流: https://github.com/dequelabs/axe-core/tree/v4.14.1
- tarball の確認: `npm view axe-core@4.14.1 dist` の値と一致することを確かめた。
  - shasum: `14d8a6f3f085afd126b8b5ca1e42e50e17fb1d99`
  - integrity: `sha512-FHfa+lmNjQZfJz1q8wKqIDwC6DExcHt/pkjNQb09a3NPjCKg2rhu5qb2S4r76ASyFNNtuFooJpZe37OgudVGtQ==`
- 同梱したファイル:
  - `axe-core-4.14.1.min.js`: tarball の `package/axe.min.js` を変更せずに複写した。SHA-256 `29348999450cdf2849a8e70b7912fc2da85a849da39c0d0d5394f51d4a9ed95c`
  - `LICENSE-axe-core.txt`: tarball の `package/LICENSE`（Mozilla Public License 2.0）
  - `LICENSE-axe-core-3RD-PARTY.txt`: tarball の `package/LICENSE-3RD-PARTY.txt`
- ライセンス: MPL-2.0。ファイルを変更していないため、ソースの公開の義務は、このファイルをそのまま同梱し、上流の場所を示すことで満たす。
- 実行時に外部へ通信しない（試験はファイルを `page.evaluate` で読み込む）。
