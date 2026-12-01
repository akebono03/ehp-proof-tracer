# Phase 179 Closeout Final

## 範囲

保存済み Measurement R1 の PASS と9群の詳細を照合する。現行アクティブ `tests/` を Phase 末尾で一度だけ実行する。数学的な推論、GIVEN、公開探索、Renderer、DB は変更しない。旧 Phase 174 の履歴専用 Source Guard 4件は現行アクティブ範囲外の既知失敗として残す。

## 実行

既存の `phase179_closeout_measurement` は R1 配布版のまま保持する。未コミットでも、当該配布ファイルのみがコミットされていても可。ローカル `develop` と `origin/develop` は一致させる。終了測定の実測レポートは既定で `attempt_y9emjbxq/report.json`。別の保存場所の場合は `-MeasurementReport` を指定する。

```powershell
$script = '.\phase179_closeout_final\run.ps1'
powershell -NoProfile -ExecutionPolicy Bypass -File $script -DryRun
if ($LASTEXITCODE -ne 0) { throw 'Closeout Final DryRun failed' }
powershell -NoProfile -ExecutionPolicy Bypass -File $script
if ($LASTEXITCODE -ne 0) { throw 'Closeout Final failed' }
git diff --check
git status -sb
```

DryRun は全体 pytest も文書変更も行わない。本実行は実測結果に紐づく一回の試行だけを許可する。全体テスト失敗・中断時は試行記録を保全し、原因を確認するまで再実行しない。

5文書は GitHub 照合済みの blob SHA とローカルの全文を検査し、テストが成功した場合だけ生成する。README・design・roadmap は最新節を先頭に追加し、旧 Phase 178 の見出しを履歴化する。development_log・proof_records は既存本文の末尾に追記する。過去の本文は保持する。文書は README が英語、残り4文書が日本語、数式は Markdown の TeX 形式。`sections/` は追加節の全文であり、`full_documents/` が実行後の文書全文である。

生成先・証拠は `%LOCALAPPDATA%\EHPProofTracerAudit\phase179_closeout_final\measurement_<SHA先頭20桁>\`。`full_documents/`、`Phase179_full_documents.zip`、`original_documents/`、`pytest_stdout.txt`、`pytest_stderr.txt`、`pytest_junit.xml`、`pytest_result.json`、`report.json` を保存する。文書適用中に検査が失敗した場合は書き換えた文書を元に戻す。PASS 後の Git commit/push は手動で行う。

## 完了条件

- 保存済み9群の測定と詳細の照合、5文書の基準 blob 検査が PASS。
- `python -B -m pytest -q --tb=short --disable-warnings -p no:cacheprovider --junitxml=<保存先のXMLファイル> tests` が終了コード0。
- 5文書の全文 ZIP を生成し、作業ツリーに適用。新規差分の空白検査 PASS。
- `PHASE179_FINAL_GATE=PASS_PHASE179_CLOSEOUT_FINAL`。

新しいスクリプトの純粋契約テストは `tests/test_finalize.py` に収録（配布前に4件 PASS）。本実行で別の限定 pytest は繰り返さない。
