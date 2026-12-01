# R28 公開接続設計

R27 で検証済みの Proposition 4.4 に基づく直和規則を shared_expansion_provider の末尾へ接続する。既存候補の順序は変更しない。出典台帳・DB・推論規則・信頼検証・Renderer は変更しない。

対象は $\pi_{15}^{8}=\mathbb Z\{\sigma_8\}\oplus\mathbb Z/8\{E\sigma'\}$。実際の公開探索から根と四つの直接前提を捕捉し、既存の信頼検証に加えて R27 の検証関数で再実行する。先行 DB は $(k,n)$ 順序で検証する。R27 のテストではテスト専用 context manager により公開接続を無効化し、旧状態を再現する。

既存ファイルの変更は shared_expansion_provider と R27 fixture case のみ。適用前の HEAD を厳格に固定し、DryRun と本実行の両方で変更後の関数全文をリポジトリ外に出力する。失敗時は変更前のバイト列へ戻す。全体 pytest は Phase 終了時まで実施しない。

R29 は表示監査、n=9 の証明接続は後続 R とする。
