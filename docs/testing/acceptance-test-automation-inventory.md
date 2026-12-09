# 受け入れテスト自動化の棚卸し

更新日：2026-12-09

## 1. 目的と判断基準

既存の受け入れ条件・テスト仕様・実装済みテストを照合し、GitHub Actionsで継続的に判定できる範囲と、実環境でのみ確認できる範囲を区別する。

本書はIssue #3／#20のテスト仕様を再定義するものではなく、既存の仕様・テスト資産をCI運用へ対応付ける棚卸しである。仕様書に記載された未実施項目を、テスト件数や別のテスト成功によって合格扱いしない。

## 2. 結論

- 現行の自動テスト一式はGitHub Actionsへ委譲できる。PR #36のWindows Server 2022／Python 3.8.10実行では、249 testsが成功し、skipは0件だった。
- Stage 1～4の状態遷移・競合・例外・保存制御、既存機能の回帰、実Tkイベントループを使う統合シナリオは、既存unittestに含まれている。これらをActionsで毎回実行する。
- 実画面の見た目・操作感、Windows 7固有の動作、実YouTubeサービスとの実通信は、現在のCIだけでは保証できない。
- 実機GUIの自動化・OCRは、Issue #20の最終判断により現時点で必須要件ではない。必要な場合の手動確認に限定する。
- テストランナーはpytestに統一し、既存のunittest形式のテストコードは書き換えずにpytestから実行する。pytestのバージョンはPython 3.8.10との互換性と再現性のためrequirements-test.txtで固定する。実API接続テストは追加しない。

## 3. 自動化区分

| 対象 | 判定 | 根拠・運用 |
|---|---|---|
| 動画ID・YouTube URLの検証 | Actionsで自動 | test_youtube_utils.py。対応URL形式、境界値、不正値を実行 |
| APIクライアントの取得制御 | Actionsで自動 | test_youtube_api_client.py。ページング、返信取得、重複ID、部分結果、コメント無効、クォータ、API例外、キャンセルをモックで検証 |
| Raw JSON保存・ファイル操作 | Actionsで自動 | JSON形式、UTF-8、保存先作成、書込失敗、OS別ファイルオープン処理をテスト |
| APIキー・設定・ログ | Actionsで自動 | 暗号化／復号、初期化、副作用抑制、設定読み書き、ログ出力・再設定・秘匿情報の扱いをテスト |
| WorkerHandle・Queue・Thread | Actionsで自動 | 独立Event、進捗集約、ワーカー例外、Thread.start失敗、キュー処理上限、後続処理継続をテスト |
| GUI要求のメインスレッド処理 | Actionsで自動 | Tk操作の呼び出しスレッド、ポーリング、通知振り分け、要求処理例外からの回復をテスト |
| Stage 2の進捗・通知・保存結果 | Actionsで自動 | 最新進捗、通知重複防止、FIFO、保存結果・部分結果のGUIへの受け渡しをテスト |
| Stage 3の確認Event・モーダル制御 | Actionsで自動 | True／False、表示例外、応答一度限り、FIFO、終了との競合、Event解除をテスト |
| Stage 4の終了・保存判断 | Actionsで自動 | Yes／No／Cancel、保存開始との競合、自然終了、APIキャンセル境界、部分保存、通知集約、Worker終了・root破棄順序をテスト |
| Stage横断の実Tkイベントループ | Actionsで自動（runner依存） | test_main.py／test_integration.pyの実Tkイベントループシナリオを実行。Tkが利用できずskipされた場合は合格扱いにしない |
| 実際の画面レイアウト・文字の視認性・操作感 | 手動（必要時） | 画面描画の見た目・利用者体験は現行unittestでは判定しない。OCR／ピクセル比較はIssue #20で費用対効果なしと判断済み |
| Windows 7 SP1固有の互換性 | Windows 7ローカルで確認 | Windows Server 2022 runnerの成功をWindows 7互換性の証明にしない |
| 実YouTube APIへの接続・実動画での取得 | 手動／任意の個別確認 | 自動テストはAPIをモック化し、実APIキー・ネットワーク・クォータを使用しない。実施する場合は対象動画・APIクォータ・認証情報を管理して個別に行う |
| 長時間の実通信・API execute停止時の挙動 | 未保証・必要時に別途判断 | 現行設計では実API executeの強制終了・タイムアウトを行わない既知制約がある。モックテストで実サービスの停止挙動を保証しない |

## 4.1 runner・Pythonバージョンの選定根拠

- **Python 3.8.10**：READMEに記載された既存の開発環境（Windows 7／Python 3.8.10）との互換性を優先し、CIでも同じPythonバージョンを使用する。CIでの成功はPython 3.8.10上の回帰確認であり、Windows 7固有の互換性を保証するものではない。
- **Windows Server 2022（GitHub-hosted runner）**：GitHub Actionsで継続利用できるWindows runnerを初期基準環境として採用した。既存のTkイベントループ統合テストをGUI関連テストのskipなしで実行できることを、PR #36の実行で確認した。Windows Server 2022とWindows 7はOSが異なるため、Windows 7固有の動作確認は引き続きローカル環境の担当とする。
- **単一のWindows環境から開始**：まず既存の開発PythonバージョンとWindows上のテストを安定して自動実行することを優先し、Linuxや複数Pythonバージョンのマトリクスは、対応範囲と保守コストを確認してから別途判断する。

## 4. テスト資産とCI基準

mainのテストファイルを確認した時点の構成は次のとおり。

- ルート直下：test_main.py 39件、test_stage2.py 21件、test_stage3.py 24件、test_stage4.py 41件、test_integration.py 15件（計140件）。
- モジュール内：11ファイル、計109件。
- 合計：249件。

PR #36のActions実行（Windows Server 2022／Python 3.8.10）では、python -m unittest discover -v が249 tests、全件成功、skip 0件で完了した。これはPR #36の該当HEADに対するCI結果であり、mainへマージ済みという意味ではない。

CIの標準コマンドはREADMEに記載された次のコマンドとする。

```bash
python -m pytest -v -rs
```

pytestは既存のunittest形式のテストケースも収集・実行する。テストコードの形式を一括でpytest形式へ書き換えることは今回の標準化の対象外とし、unittestとpytestの実行件数を合算しない。

Issue #37の作業ブランチでは、pytest標準化後のGitHub Actions Run #27・#28（Windows Server 2022／Python 3.8.10）で260件すべてが成功した。PR #38イベントのRun #29もジョブ自体は成功したが、260件中259件成功・1件skipとなった。skip対象は `test_integration.py::TkStageIntegrationTests::test_confirmed_shutdown_answers_pending_confirmation_and_summarizes_notice` で、`setUp()` 内の `tk.Tk()` 初期化時に `tk.TclError` が発生すると `SkipTest` に変換されるテストである。Run #29の当時の出力ではskip理由の詳細が表示されていないため、具体的なTclError内容は未確認。CIでは `-rs` を付けて以後のskip理由を出力し、GUI統合テストのskipを成功扱いしない。利用者提供のWindows 7／Python 3.8.10ローカル実行では260件すべて成功した。

## 5. CIの合否ルール

1. pytestの失敗が1件でもあればCI失敗とする。
2. skipが発生した場合、ジョブ自体が成功表示でも、そのskip対象を実行済み・合格済みとは扱わない。CIでは `python -m pytest -v -rs` を使用してskip理由を出力し、skip理由と対象テストを確認する。GUI統合テストがskipされた実行はGUI統合確認の合格証拠にしない。
3. CI結果にはOS、runner、Python、実行コマンド、検出・成功・失敗・skip件数、対象コミットを紐付ける。
4. 実API通信をCIへ導入しない。APIモックのテストを継続的な回帰検証の基準とする。
5. Windows Server 2022／Python 3.8.10での成功は、その組合せにおける自動テスト結果であり、Windows 7での動作保証へ読み替えない。

## 6. 手動確認チェックリスト（必要な変更時のみ）

実機GUI受け入れ確認は必須ゲートではない。GUI・OS依存部分を変更した場合など、必要性があると判断したときに次を確認する。

- [ ] Windows 7 SP1／Python 3.8.10でアプリケーションが起動し、APIキー設定画面または既存設定の読み込みが正常に行われる。
- [ ] メイン画面の主要項目が表示され、入力・ボタン操作が可能である。
- [ ] 取得中にウィンドウが応答し、進捗表示・通知・継続確認が操作できる。
- [ ] 必要に応じて、実APIを使わない安全なテスト条件または利用者が選定した実動画で取得操作を確認する。
- [ ] 完了・部分取得・中断後のJSON保存結果と、JSONを開く操作を確認する。
- [ ] 取得中の終了確認で、保存する／追加保存せず終了／終了を取り消す各操作が期待どおりである。
- [ ] 終了後にワーカー待機やダイアログが残らず、アプリケーションを再起動できる。

実APIを使う確認は任意とし、APIキーをログ・テスト成果物・公開コメントへ出さない。実動画での取得はAPIクォータを消費する可能性があるため、実施前に利用者が判断する。

## 7. 仕様文書間の扱い

- docs/design/issue-3/10-test-policy.md、11-common-test-spec.md、12-integration-test-spec.md、Stage別テスト仕様を、機能・状態遷移・自動テストの期待動作の根拠とする。
- docs/issue-20-final-progress-2026-11-24.mdは、実機GUI受け入れテストおよびOCR自動判定を現時点の必須要件から除外した最終判断を記録している。
- 統合テスト仕様§8に残る「実デスクトップ環境で受け入れ確認」という記述は、Issue #20の後発の最終判断と整合しない。運用上はIssue #20の最終判断を優先し、実機GUI確認は必要時の任意確認とする。仕様書本文の改訂が必要な場合は、別途文書整合性の変更として扱う。
- Windows 7で記録された Tcl_AsyncDelete: async handler deleted by the wrong thread は未解決事項であり、本CIの成功によって解消したものとは扱わない。

## 8. 今回の棚卸しの結論

現時点でActionsへ移すべき主要な自動テストは、unittest形式を中心に実装されている。pytestを標準ランナーとして採用し、既存テストをそのまま一括実行する。PR #36時点のunittest 249件のCI実績に加え、Issue #37の作業ブランチではpytestで260件が収集・成功し、pytest標準化後のGitHub Actions Run #27でも260件すべての成功を確認した。pytestを標準ランナーとして通常運用へ反映できる状態である。

したがって、次の優先事項はテスト件数を目的なく増やすことではなく、pytestを標準ランナーとして継続運用し、Issue #37の実装をPRレビュー・統合すること、そして以後の機能変更で受け入れ条件に対応する自動テストを必ず更新することである。手動確認は、Windows 7固有動作・実画面・実サービス接続など自動化で代替できない範囲に絞る。
