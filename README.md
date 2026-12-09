# YouTubeコメント取得ツール

YouTube Data API v3を利用して、指定したYouTube動画の情報、コメントスレッド、および返信コメントを取得し、JSON形式で保存するGUIアプリケーションです。

TkinterによるGUIを備え、動画URLまたは動画IDを指定してコメントを取得できます。取得処理の進捗確認、取得データの保存、ログの確認などを行えます。

## リリース履歴とバージョン管理方針

本リポジトリでは、作業用ブランチで編集したコードを `main` へマージした時点を「リリース」とします。`main` へのマージが成立したすべての変更は、その時点でバージョン更新の判定対象になります。機能変更・不具合修正だけでなく、テスト、CI、設計資料、ドキュメント、リポジトリ管理などの変更も判定対象から除外しません。変更内容・規模・影響範囲・互換性を確認したうえで、バージョン番号を更新するか、更新する場合にどの番号とするかを判断します。判定対象になることは、毎回必ず番号を更新することを意味しません。

### バージョン番号の判断基準

バージョン番号は、既存の履歴を踏まえたうえで、変更の影響に応じて判断します。基本的な目安は以下のとおりです。

| 区分 | 判断の目安 |
|---|---|
| **major** | 既存利用者との互換性を壊す変更、従来の使い方やデータとの非互換を伴う変更 |
| **minor** | 既存の互換性を保ちながら、利用者向け機能を追加・拡張する変更 |
| **patch** | 既存機能の不具合修正、堅牢性・安全性の改善、互換性を保つ修正 |
| **番号更新なし** | マージ内容を評価した結果、利用者向け機能・互換性・品質上の変化がバージョン番号を進める規模に達しないと判断した場合。管理・文書・CI関連の変更も、評価したうえでこの判断になり得ます。 |

これは機械的な分類ではなく、変更全体の内容と影響範囲に基づく判断基準です。複数種類の変更を含む場合は、最も大きな影響を基準にします。各リポジトリのバージョン系列は独立して管理し、他リポジトリの番号をそのまま引き継ぎません。

### タグ付与と検証の扱い

- バージョン更新の要否と番号を判断した後、更新する場合は `main` にマージ済みの対象コミットへバージョンタグを付与します。タグは対象コミットを特定できる注釈付きタグとし、既存タグを移動・上書きしません。
- タグを作成した場合は、READMEのバージョン・変更履歴とタグの内容を一致させます。
- バージョン判断に必要な検証は、現時点で再現可能なテスト・確認結果を基準にします。実データを用いた検証は、実施可能性や費用対効果を踏まえて判断し、実データ検証が未実施であることだけを理由にリリースやバージョン判断を一律に保留しません。
- 未検証の環境・条件・範囲が残る場合は、その内容を明記し、必要に応じて後続の検証課題として管理します。

初期状態は、実稼働可能なアプリケーションを含む `ver_1.0` コミットを基準とします。これは新規開発途中の `0.x` から始まるプロジェクトとして扱うものではありません。初期コミット以降の番号は、実際の変更履歴と上記基準に照らして判断します。

以下は、実用アプリとしての初期状態から main に統合された主要な機能改善を振り返る参考履歴です。すべてのマージを個別のバージョン番号へ機械的に対応付ける一覧ではありません。

| 参考バージョン | 開発段階 | 主な内容 |
|---|---|---|
| **v1.0** | 初期実用版 | GUIから動画情報・コメント・返信を取得し、JSONへ保存する基本アプリ。基準コミット：[ver_1.0](https://github.com/RaigingHearts/youtube_scraper/commit/0862b044389011ea6f07023b3113964c5d26f4e7) |
| **v1.1.0** | 返信コメントの完全取得 | [PR #8](https://github.com/RaigingHearts/youtube_scraper/pull/8)：返信コメントのページング取得を整備 |
| **v1.2.0** | 取得状態・進捗の改善 | [PR #9](https://github.com/RaigingHearts/youtube_scraper/pull/9)、[#11](https://github.com/RaigingHearts/youtube_scraper/pull/11)、[#14](https://github.com/RaigingHearts/youtube_scraper/pull/14)：取得状態、累積進捗、コメント無効動画への対応 |
| **v1.3.0** | 取得品質・共通基盤・安全性 | [PR #16](https://github.com/RaigingHearts/youtube_scraper/pull/16)、[#17](https://github.com/RaigingHearts/youtube_scraper/pull/17)、[#18](https://github.com/RaigingHearts/youtube_scraper/pull/18)：logging統一、コメント重複への対策、ログへの認証情報露出防止 |
| **v1.4.0** | 入力検証 | [PR #19](https://github.com/RaigingHearts/youtube_scraper/pull/19)：YouTube URL形式の対応拡張と動画ID検証 |
| **v1.5.0** | GUI処理基盤の改善 | [PR #27](https://github.com/RaigingHearts/youtube_scraper/pull/27)：TkinterのGUI操作をメインスレッドへ集約し、ワーカー・通知・終了処理を整理 |
| **v1.6.0** | テスト整備 | [PR #28](https://github.com/RaigingHearts/youtube_scraper/pull/28)：ユニットテスト・Tkイベントループ統合テストの整備と検証記録 |
| **v1.7.0** | 取得中断・例外時の安定化 | [PR #31](https://github.com/RaigingHearts/youtube_scraper/pull/31)、[#32](https://github.com/RaigingHearts/youtube_scraper/pull/32)：クォータ超過時の中断と部分データ保持、例外時のGUI状態復旧 |

この表の番号は開発経緯を読みやすくするための**遡及的な参考表記**であり、GitHub Releasesや正式なバージョンタグとして公開したものではありません。初期実用版 `v1.0` は、実稼働可能なアプリケーションを含む `ver_1.0` コミット（`0862b044389011ea6f07023b3113964c5d26f4e7`）を基準点としています。GitHub上の別コミット「Initial commit」はLICENSEのみを追加したもので、実用アプリの開始点とは区別します。`ver_1.0` コミットに正式なGitタグが付いていたことを意味するものではありません。

PR #21〜#26のリポジトリ整理・設計資料・テスト配置整備、PR #36のCI整備を含め、mainへマージされた変更はすべてリリースであり、バージョン更新の判定対象です。管理・品質基盤の変更であることを理由に判定対象から除外するものではありません。内容と影響範囲を確認した結果、アプリケーションのバージョン番号を更新しない判断になる場合はあります。OpenのPR #30は未マージのため、リリース履歴には含めていません。

### mainマージごとの遡及的なバージョン判定一覧

以下は、初期実用版 `ver_1.0` の基準コミット以降に `main` へ取り込まれた変更について、今回の合意済み基準でマージ単位に遡及評価した一覧です。**各行がリリースであり、各行がバージョン更新の判定対象**です。「更新なし」は判定を省略した意味ではなく、変更内容を評価したうえで番号を進めないとした結果です。

表中の番号は、今回の遡及評価による候補です。現時点で正式なGitタグやGitHub Releaseが作成済みという意味ではありません。番号は、初期基準 `1.0` からマージ順に積み上げています。

| mainへのマージ | 主な変更内容 | 判定 | 遡及バージョン候補 |
|---|---|---|---|
| 初期実用版 `ver_1.0`（[`0862b04`](https://github.com/RaigingHearts/youtube_scraper/commit/0862b044389011ea6f07023b3113964c5d26f4e7)） | 実稼働可能なアプリケーションを含む初期基準 | 初期基準 | **1.0** |
| 初期同期マージ（[`29194b7`](https://github.com/RaigingHearts/youtube_scraper/commit/29194b791eef13fe86057d49b8fd1b81cd168779)） | LICENSEのみの初期同期。アプリケーション機能への変更なし | 更新なし：リポジトリ初期同期として評価 | **1.0 維持** |
| [PR #8](https://github.com/RaigingHearts/youtube_scraper/pull/8)（[`4617e3d`](https://github.com/RaigingHearts/youtube_scraper/commit/4617e3d5530e48a3d9da48d2254c347a2f1ebcb4)） | 返信コメントのページング取得を実装し、返信を完全取得 | MINOR：利用者向け機能拡張 | **1.1.0** |
| [PR #9](https://github.com/RaigingHearts/youtube_scraper/pull/9)（[`89985fe`](https://github.com/RaigingHearts/youtube_scraper/commit/89985fe00b824da2325e1937440b301ce54f92fe)） | `fetch_status` / `errors` を追加し、完了・部分取得・失敗・キャンセルを区別 | MINOR：利用者向け取得状態機能の追加 | **1.2.0** |
| [PR #11](https://github.com/RaigingHearts/youtube_scraper/pull/11)（[`84250b1`](https://github.com/RaigingHearts/youtube_scraper/commit/84250b1416cc3654e8a14ab2d9b934e48955d247)） | 累積進捗の見積もりを修正 | PATCH：既存機能の改善 | **1.2.1** |
| [PR #14](https://github.com/RaigingHearts/youtube_scraper/pull/14)（[`45d4f01`](https://github.com/RaigingHearts/youtube_scraper/commit/45d4f01)） | コメント無効動画の専用状態、GUI通知、取得済みメタデータ保持 | PATCH：既存処理の堅牢性改善 | **1.2.2** |
| [PR #16](https://github.com/RaigingHearts/youtube_scraper/pull/16)（[`f83fd01`](https://github.com/RaigingHearts/youtube_scraper/commit/f83fd01)） | loggingの標準化、初期化時の副作用を除去 | PATCH：保守性・安定性改善 | **1.2.3** |
| [PR #18](https://github.com/RaigingHearts/youtube_scraper/pull/18)（[`29a6b67`](https://github.com/RaigingHearts/youtube_scraper/commit/29a6b67)） | DEBUGログへのAPIキー・ページトークン露出を防止し、API例外情報を安全化 | PATCH：セキュリティ改善 | **1.2.4** |
| [PR #19](https://github.com/RaigingHearts/youtube_scraper/pull/19)（[`99526e9`](https://github.com/RaigingHearts/youtube_scraper/commit/99526e95ebcf41d3bc48776973504d458a7776b4)） | Shorts、Live、モバイル、YouTube Music等のURL形式に対応 | MINOR：後方互換性を保つ入力形式の拡張 | **1.3.0** |
| [PR #17](https://github.com/RaigingHearts/youtube_scraper/pull/17)（[`d203a8f`](https://github.com/RaigingHearts/youtube_scraper/commit/d203a8f)） | 親コメント・返信取得の重複排除、ユニーク件数と診断ログを整備 | PATCH：取得品質・堅牢性改善 | **1.3.1** |
| [PR #21](https://github.com/RaigingHearts/youtube_scraper/pull/21) | リポジトリ整理、README整備 | 更新なし：管理・文書変更として評価 | **1.3.1 維持** |
| [PR #22](https://github.com/RaigingHearts/youtube_scraper/pull/22) | GUIメインスレッド設計資料を追加 | 更新なし：設計資料として評価 | **1.3.1 維持** |
| [PR #23](https://github.com/RaigingHearts/youtube_scraper/pull/23) | テスト環境に関する観測事項を設計資料へ追加 | 更新なし：検証記録として評価 | **1.3.1 維持** |
| [PR #24](https://github.com/RaigingHearts/youtube_scraper/pull/24) | 不要になったloggerテストのプレースホルダーを削除 | 更新なし：テスト整理として評価 | **1.3.1 維持** |
| [PR #25](https://github.com/RaigingHearts/youtube_scraper/pull/25) | ステージ横断の並行処理設計資料を追加 | 更新なし：設計資料として評価 | **1.3.1 維持** |
| [PR #26](https://github.com/RaigingHearts/youtube_scraper/pull/26) | テスト探索のための `__init__.py` を追加 | 更新なし：テスト配置・収集基盤の整備として評価 | **1.3.1 維持** |
| [PR #27](https://github.com/RaigingHearts/youtube_scraper/pull/27)（[`3fc13a6`](https://github.com/RaigingHearts/youtube_scraper/commit/3fc13a6a40ac69dfd4cae7eb3c53a10ad509165b)） | GUIメインスレッド構成、WorkerHandle、キャンセル、終了処理、部分保存の堅牢性を改善 | PATCH：互換性を維持した内部処理の信頼性改善 | **1.3.2** |
| [PR #28](https://github.com/RaigingHearts/youtube_scraper/pull/28)（[`f411f0d`](https://github.com/RaigingHearts/youtube_scraper/commit/f411f0dd6fcdb8b1e3f812f6de452551dccda776)） | テスト基盤とStage 1〜4のテストを拡充 | 更新なし：テスト整備として評価 | **1.3.2 維持** |
| [PR #31](https://github.com/RaigingHearts/youtube_scraper/pull/31)（[`e09a187`](https://github.com/RaigingHearts/youtube_scraper/commit/e09a1872b62a873bfbc4ad5d4683dccb67c6a126)） | クォータ超過への対応と部分取得結果の保持 | PATCH：既存取得処理の堅牢性改善 | **1.3.3** |
| [PR #32](https://github.com/RaigingHearts/youtube_scraper/pull/32)（[`f490aee`](https://github.com/RaigingHearts/youtube_scraper/commit/f490aeec42f55bd790027cec9f9d3404bd46d0a8)） | 例外時のGUI状態復旧と部分取得結果の保持 | PATCH：既存処理の信頼性改善 | **1.3.4** |
| [PR #36](https://github.com/RaigingHearts/youtube_scraper/pull/36)（[`cbef7c6`](https://github.com/RaigingHearts/youtube_scraper/commit/cbef7c6a9ee0086c014125021b35f1f47eb9a771)） | Windows / Python 3.8.10向けGitHub Actions CIを整備 | 更新なし：CI基盤として評価 | **1.3.4 維持** |
| [PR #34](https://github.com/RaigingHearts/youtube_scraper/pull/34)（[`93909a3`](https://github.com/RaigingHearts/youtube_scraper/commit/93909a366f1cab0b49413df97c7310665cf86f1d)） | 埋め込み返信を利用して不要な返信API再取得を省略 | PATCH：互換性を維持した取得効率改善 | **1.3.5** |
| [PR #38](https://github.com/RaigingHearts/youtube_scraper/pull/38)（[`2044441`](https://github.com/RaigingHearts/youtube_scraper/commit/2044441893a128ac5fbf9c1f32ef2111291278ae)） | 親コメントIDと不正なスレッド構造の検証を強化 | PATCH：入力検証・堅牢性改善 | **1.3.6** |

上記は、初期基準以降の**21件のPRマージ**をすべて個別に評価したものです。これとは別に、GitHubリポジトリ作成時のLICENSEのみの初期コミットを取り込んだ同期マージ（[`29194b7`](https://github.com/RaigingHearts/youtube_scraper/commit/29194b7)）も、マージとして評価対象に含めますが、アプリケーションのバージョン番号は更新しない判断です。したがって、今回の対象はPRマージ21件と初期同期マージ1件の計22マージです。

遡及判定の集計は、**MINOR 3件、PATCH 10件、番号更新なし 9件**です。初期基準 `1.0` からの最終候補は **`1.3.6`** となります。以前の暫定集計 `1.1.6` はPR #8・#9・#11の取り込み漏れがあったため訂正し、本一覧の `1.3.6` を優先します。

従来の「参考バージョン」表（v1.1.0〜v1.7.0）は、複数のPRをまとめた開発経緯の見出しとして残しています。今回の表は各mainマージを一件ずつ判定した遡及一覧であり、両者は目的が異なります。旧参考表の番号を、今回の候補番号や正式タグと読み替えないでください。

なお、GitHubのLICENSEのみの「Initial commit」は、実用アプリを含む初期基準 `ver_1.0` とは別のコミットです。また、ここに示す遡及候補はタグ作成済みの事実を示すものではありません。正式タグの作成は、一覧と対象コミットを確認した後に別途行います。

## 開発方針・開発環境

本プロジェクトは、旧世代の開発環境を現在も意識的に活用しながら開発・保守を継続しています。

最新の開発環境への移行を前提とせず、既存環境での開発・動作確認を基本とし、必要な機能改善や保守を段階的に進めています。

主な開発環境は以下のとおりです。

| 項目 | 環境 |
|---|---|
| OS | Windows 7 |
| Python | 3.8.10 |
| エディタ | Visual Studio Code 1.70.2 |
| GUI | Tkinter |

上記は本プロジェクトで使用している開発環境を示すものであり、他のOS・Pythonバージョンでの動作を保証するものではありません。

## 主な機能

- **動画URL解析**：YouTube動画URLから動画IDを抽出します。
- **動画ID入力**：動画IDを直接入力して取得対象を指定できます。
- **動画情報取得**：動画の基本情報を取得します。
- **チャンネル情報取得**：動画に紐付くチャンネル情報を取得します。
- **コメント取得**：コメントスレッドと返信コメントを取得します。
- **重複排除**：コメントIDを用いて重複を判定し、ユニークコメント数を集計します。
- **Rawデータ保存**：APIレスポンスをJSON形式で保存します。
- **進捗表示**：コメント取得の進行状況と取得件数をGUIに表示します。
- **継続確認**：取得件数などが設定された条件に達した場合、ユーザーへ継続を確認します。
- **APIキー管理**：APIキーを暗号化してローカルに保存します。
- **ログ記録・表示**：アプリケーションの動作状況やエラーをログファイルに記録し、GUIから確認できます。
- **取得ファイルを開く**：取得完了後、保存されたJSONファイルをOSの既定アプリケーションで開けます。

## プロジェクト構成

アプリケーションは、機能ごとに分割したモジュールと、アプリケーション全体を統括する `main.py` で構成されています。

| ディレクトリ | 主な役割 |
|---|---|
| `module/manager/secure_settings/` | APIキーなどの設定情報の保存・読み込み・暗号化 |
| `module/manager/tk_app_settings/` | Tkinterアプリケーションの設定管理 |
| `module/single/file_operations/` | ファイル操作 |
| `module/single/json_data_handler/` | JSONデータの保存・処理 |
| `module/single/youtube_utils/` | YouTube動画IDの検証・URL解析 |
| `module/utility/logger_config/` | ログ設定・ログ表示 |
| `module/utility/tk_async_tasks/` | バックグラウンド処理・GUI進捗更新 |
| `module/utility/tk_notifications/` | メッセージボックス・確認ダイアログ |
| `module/utility/youtube_api_client/` | YouTube Data APIとの通信・データ取得 |

`main.py` がアプリケーションの起動、GUI構築、および各モジュールの連携を担当します。

## 必要なライブラリ

外部ライブラリとして、以下を使用します。

- `google-api-python-client`
- `cryptography`

TkinterはPython標準ライブラリです。

プロジェクトのルートディレクトリで、以下を実行してください。

```bash
python -m pip install google-api-python-client cryptography
```

### 旧環境でのライブラリ導入について

Windows 7・Python 3.8.10などの旧環境では、ライブラリのバージョンによってインストールや動作に制約が生じる場合があります。

特に `cryptography` は、利用するバージョンによって対応するPython・OS・ビルド環境が異なります。

インストールに問題が発生した場合は、使用環境に対応したライブラリのバージョンを確認してください。過去の環境向けのバージョン固定を行う場合も、互換性とセキュリティ上の影響を確認したうえで判断してください。

## APIキーの準備

本アプリケーションを利用するには、Google Cloud ConsoleでYouTube Data API v3のAPIキーを取得する必要があります。

1. [Google Cloud Console](https://console.cloud.google.com/)にアクセスします。
2. Googleアカウントでログインし、プロジェクトを作成または選択します。
3. APIライブラリから「YouTube Data API v3」を有効にします。
4. 「APIとサービス」から認証情報を開き、APIキーを作成します。
5. 必要に応じてAPIキーに利用制限を設定します。

APIキーは第三者に知られないよう管理してください。利用するAPIをYouTube Data API v3に限定するなど、適切な制限を設定することを推奨します。

## セットアップと起動

1. リポジトリをローカル環境へ取得します。
2. プロジェクトのルートディレクトリを開きます。
3. 必要なライブラリをインストールします。
4. プロジェクトのルートディレクトリを作業ディレクトリとして、以下を実行します。

```bash
python main.py
```

初回起動時、APIキーが登録されていない場合は入力ダイアログが表示されます。

APIキーを入力すると、暗号化された設定情報がローカルに保存されます。

## 基本的な使い方

### 1. 動画の指定

GUIの「YouTube URL」欄に対象動画のURLを入力します。

「URLから動画IDを解析」ボタンを押すと、対応するURLから動画IDを抽出し、「動画ID」欄に設定します。

動画IDを直接入力することもできます。

対応する主なURL形式は以下のとおりです。

- `https://www.youtube.com/watch?v=動画ID`
- `https://youtu.be/動画ID`
- `https://www.youtube.com/embed/動画ID`
- `https://www.youtube.com/shorts/動画ID`
- `https://www.youtube.com/live/動画ID`
- `https://m.youtube.com/watch?v=動画ID`
- `https://music.youtube.com/watch?v=動画ID`

動画IDを直接入力する場合は、11文字の英数字・ハイフン・アンダースコアで構成された形式である必要があります。

### 2. コメント取得

「コメント取得開始」ボタンを押すと、取得処理が開始されます。

取得処理はバックグラウンドで実行され、GUIには進捗状況と取得件数が表示されます。

APIのクォータ制限や取得件数に関する確認が表示された場合は、ダイアログの案内に従って操作してください。

### 3. 取得結果の確認

取得処理が終了すると、取得データがJSONファイルとして保存されます。

GUIの「取得完了JSONファイルを開く」ボタンから、保存されたファイルを選択して開くことができます。

## 保存されるデータ

取得データは、`main.py` または実行ファイルのあるディレクトリを基準に、動画IDと取得日時を含む専用フォルダへ保存されます。

フォルダ名の形式：

```text
youtube_data_{動画ID}_{取得日時}
```

保存される主なデータファイルは以下のとおりです。

| ファイル名 | 内容 |
|---|---|
| `video_info_raw_{動画ID}.json` | 動画情報のRaw APIレスポンス |
| `channel_info_raw_{チャンネルID}.json` | チャンネル情報のRaw APIレスポンス |
| `comments_raw_{動画ID}.json` | コメントスレッドのRaw APIレスポンス |
| `comment_replies_raw_{動画ID}.json` | 返信コメントのRaw APIレスポンス |

返信コメントのデータは、親コメントIDと取得したRawレスポンスページを関連付けて保存します。

### 重複レコードについて

コメント取得処理では、コメントIDを用いて重複を判定し、取得件数はユニークコメント数として集計します。

一方、保存するRaw APIレスポンスは取得時の内容を保持するため、重複レコードが含まれる場合があります。

そのため、GUIに表示される取得件数と、Raw JSON内のレコード数は一致しないことがあります。

## 設定ファイルとログ

### APIキー・暗号化キー

以下のファイルが使用されます。

| ファイル名 | 内容 |
|---|---|
| `youtube_scraper-settings.json` | 暗号化されたAPIキーを含む設定情報 |
| `youtube_scraper-encryption_key.key` | APIキーの暗号化・復号に使用する鍵 |

これらのファイルは、起動時の作業ディレクトリを基準に作成されます。

暗号化キーと設定ファイルの両方が第三者に渡ると、APIキーを保護できなくなる可能性があります。両ファイルは適切に管理し、Gitリポジトリへ登録しないでください。

### ログファイル

アプリケーションのログは `trace.log` に記録されます。

GUIの「ログを表示」ボタンから内容を確認できます。

ログファイルも起動時の作業ディレクトリを基準に作成されます。

## テスト

プロジェクトのルートディレクトリから、テスト一式を実行できます。テストランナーはpytestを標準とし、pytest形式のテストに加えて既存のunittest形式のテストも実行します。

初回はテスト用依存関係をインストールします。

```bash
python -m pip install -r requirements-test.txt
```

テスト一式の実行コマンド：

```bash
python -m pytest -v -rs
```

テストはルート直下の test_*.py と、各モジュール内の test_*.py に配置されています。pytestの標準探索規則で一括収集されます。既存のunittest形式のテストコードは、移行せずそのままpytestから実行できます。

特定のモジュールだけを実行する場合は、例えば以下を使用できます。

```bash
python -m pytest module/single/youtube_utils/test_youtube_utils.py -v
python -m pytest module/utility/youtube_api_client/test_youtube_api_client.py -v
python -m pytest module/utility/logger_config/test_logger_config.py -v
python -m pytest module/utility/logger_config/test_log_viewer.py -v
```

一部のテストは実Tkイベントループを使用します。Tk GUI環境を利用できない場合、該当する統合テストはスキップされます。

テストの成功は、実際のYouTube Data APIを利用した取得確認や、実機GUIの手動受入試験を実施したことを意味しません。実API・実機GUIの確認は、必要性と費用対効果を踏まえて別途判断します。

## 注意事項

- YouTube Data APIにはクォータ制限があります。大量のコメントを取得すると、割り当てられたクォータを消費する場合があります。
- 動画側でコメントが無効化されている場合、コメントを取得できません。
- APIエラーや通信エラーなどにより、取得結果が部分的になる場合があります。
- Raw JSONには動画・チャンネル・コメントに関する情報が含まれます。公開・共有する際は内容を確認してください。
- APIキーおよび暗号化キーを含むローカル設定ファイルは、公開リポジトリへ登録しないでください。
- 旧世代のOS・Python環境では、外部ライブラリやGoogle側サービスの仕様変更により、将来的に利用できなくなる可能性があります。

## ライセンス

本プロジェクトはMIT Licenseの下で公開されています。詳細はリポジトリ内の `LICENSE` ファイルを参照してください。

主な外部ライブラリ：

- `google-api-python-client`：Apache License 2.0
- `cryptography`：Apache License 2.0 または BSD 3-Clause License

TkinterはPython標準ライブラリの一部です。
