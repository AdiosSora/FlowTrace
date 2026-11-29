# FlowTrace — 画面遷移から試験と証跡まで

FlowTrace（フロートレース）は、業務シナリオ型の結合試験を、設計・実施・証跡・判定・成果物の出力まで1つで行う Windows アプリです。画面遷移図と業務フローから試験を作り、試験対象の画面を撮影しながら判定します。今のバージョンは v0.77 です。

## はじめる

必要なものは、.NET 10 SDK と WebView2 Runtime です。初回のビルドは NuGet からの取得も行います。

1. `check_environment.cmd` で環境を確かめます。
2. `build.cmd` でビルドします。実行ファイルは `dist/win-x64/FlowTrace.exe` です。
3. `run.cmd` で起動します。

はじめて使うときは、ホームの「サンプルで試す」を押すと、サンプル「植物の観察記録」を開けます。保存データは `%LOCALAPPDATA%\KantanIntegration` にあります。

## できること

画面の上の工程は、ホーム、定義、設計、実施、確認、出力です。

- **定義**：画面遷移図と業務フローを作ります。
- **設計**：経路を選んで、試験シナリオにします。
- **実施**：画面を撮影して証跡にし、OK・NG・保留を付けます。
- **確認・出力**：品質確認と試験サマリーを見て、Excel に出力します。
- **複数のシステムとバージョン**：1つのプロジェクトに複数のシステムとバージョンを持てます。バージョンは確定と解除ができ、バージョンの違いを選んで試験を作れます。シナリオ・試験・証跡は全部のバージョンで共有します。定義画面ではシステムをプルダウンで切り替え、作成・比較・確定と解除・一覧と連携は「バージョン操作」メニューから開きます。この切り替えとメニューの変更は WebView2 実機では未確認です。

## 主な操作

撮影のキーは、Windows 全体で効きます。

| キー | 動き |
|---|---|
| F8 | 撮影する |
| Shift+F8 | 撮影して編集する |
| Ctrl+Shift+F8 | 遷移の撮影をする |
| Alt+Shift+F8 | 範囲を指定して撮影する |
| Ctrl+F8 / Alt+F8 | ミニコントローラーの「次へ」/「元に戻す」 |

F8 か Shift+F8 をほかのアプリが使っているときは、Ctrl+Alt+F8（撮影）と Ctrl+Alt+Shift+F8（撮影して編集）に切り替わります。このときは、ほかの撮影のキーは使えません。

画面の中では、Ctrl+K で横断検索、Ctrl+S で保存、F1 でショートカットの一覧を開けます。動きの量などは、上部の「共通設定」→「表示・操作を変更」で変えます。

## 開発する

- 作業の進め方：[CONTRIBUTING](CONTRIBUTING.md)
- 決まりと決めたこと：[開発の手引き](docs/開発の手引き.md)
- 実機で確かめる手順：[実機確認手順](docs/実機確認手順.md)
- 保存データ：[データ構造と仕組み](docs/データ構造と仕組み.md)
- 複数システムとバージョン：[前提](docs/複数システムとバージョンの前提.md)
- 同梱ライブラリ：[外部ライブラリ](docs/外部ライブラリ.md)
- 変更の記録：[CHANGELOG](CHANGELOG.md)

自動の試験は `python tests/run_win.py`（Windows の全回帰）です。Python、Playwright、Playwright の Chromium が必要です。

## 権利

Copyright (c) 2026 AdiosSora. All rights reserved.

このリポジトリの内容の著作権は、作者（GitHub: AdiosSora）にあります。複製・改変・再配布・利用は許諾していません。同梱している第三者の部品（`src/TestEvidenceStudio/ui/vendor`、`tests/vendor`、[外部ライブラリ](docs/外部ライブラリ.md) に挙げたもの）は、それぞれのライセンスに従います。この表記は第三者の部品には及びません。詳しくは [LICENSE](LICENSE) を見てください。

## License

The copyright in the contents of this repository belongs to the author (GitHub: AdiosSora). No permission is granted to copy, modify, redistribute or use them. Bundled third-party components (`src/TestEvidenceStudio/ui/vendor`, `tests/vendor` and those listed in [docs/外部ライブラリ.md](docs/外部ライブラリ.md)) remain under their own licenses, and this notice does not apply to them. See [LICENSE](LICENSE).
