<!-- PHASE179_FINAL_CLOSEOUT_20261201 -->

## Phase 179 の現行設計と終了監査の境界（2026-12-01）

自由部分と2-primary（2一次成分）に限定し、非安定7-stem の登録7群と6・7-stem の安定基点2群の公開証明を完成させた。全9群で `generic-complete-proof`、型付き登録結果との一致、Trust Boundary（信頼性検証）通過、未解決 Goal 0、目標群の直接 GIVEN 0 を確認した。根祖先102段階（INFERENCE 64、GIVEN 38）、モデル出典延べ38件である。

### 推論・出典・公開探索の境界

Source-first（出典優先）、First Successful Proof Search（最初の成功で終了）、唯一性検査なしを維持する。先行 DB の群構造は採用順序の条件を満たした場合にのみ前提とし、目標群を直接 GIVEN にしない。

- 安定6-stem 基点は Proposition 4.4 直前の Hopf 分解と EHP 完全性を利用する懸垂同型・生成元輸送によって接続する。
- 7-stem の有限巡回拡大には Lemma 5.14 の型付き二倍関係と、実際に証明された部分群の位数、単射性、商群の位数を使用する。既知の群構造の登録だけでは完成証明としない。
- n=8 の自由巡回群と有限巡回群の直和は Proposition 4.4 と証明済みの型付き前提から決定する。n=9 では Toda (4.8)、Lemma 5.14、σ-family definition（σ系列の定義）を区別する。
- R31 の公開接続 `expand_public_multiple_equality()` は、同じ非零整数係数の型付き `Multiple` 等式から、その係数を掛ける前の等式を後向き探索の十分条件として提示する。既存の equality preserved under multiple（整数倍による等式の保存）を使用し、整数倍の消去・相殺を推論しない。型不一致、係数不一致、未対応の関係は拒否する。新規数学規則や GIVEN はこの接続で追加していない。
- R30 の部分証明監査は R32 で Historical Guard（履歴的検査）に対応させ、R31 の接続を限定的に無効化して当時の不足を再現する。現在の完成証明の監査とは分離する。

### 共通 Renderer

Verified Proof Tree（検証済み証明木）→ `ProofNarrativeModel` → 共通 Renderer（表示器）→ Web の単一経路を維持する。R33 の `project_multiple_suspension_chain()` は、実際の根祖先、型付き等式、出典対応、再生可能な前提、独占的な中間ステップ、隣接表示を照合した場合にのみ等式を集約する。例えば、

$$2\sigma_9=2E\sigma_8=E^2\sigma'.$$

根祖先に属する等式・引用は保持し、部分証明・検証不能な場合に新しい結論を表示しない。`project_verified_cyclic_extension_reason()` は指数2の巡回拡大の重複説明を省き、群の位数と生成元の結論を残す。本変更は表示限定であり、内部の数学規則・出典数・ProofStep・探索結果を変更しない。

### 終了の認定範囲

7-stem の登録30座標のうち、非安定7件と安定基点 n=9 の8件を個別測定した。高次安定登録22件は今回個別測定していない。別枠で6-stem 安定基点 n=8 を測定した。Phase 178 で測定済みの非安定21件は履歴的な測定実績として区別し、今回の9件に加算して再測定済みとは記載しない。

最終アクティブ `tests/` 全体 pytest は Phase 末尾に1回実行し、**@PYTEST_SUMMARY@**（終了コード0）。HEAD `@HEAD@`。測定 report SHA-256 `@MEASUREMENT_SHA@`、stdout SHA-256 `@STDOUT_SHA@`、stderr SHA-256 `@STDERR_SHA@`、JUnit XML SHA-256 `@JUNIT_SHA@`。旧 Phase 174 の履歴専用 Source Guard 4件は現行アクティブ範囲外の既知失敗として維持し、PASS・解決済みとはしない。

以下の Phase 178 以前の節は当時の設計・監査記録であり、安定基点の現在の状態は本節を優先する。
