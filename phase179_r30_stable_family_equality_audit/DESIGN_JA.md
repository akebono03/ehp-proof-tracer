# Phase 179 R30 — σ-family 等式監査

## 目的

R29 完了後の HEAD `04c6d3136ac5686e5c5af76a9826e14f56d09299` を固定する。7-stem の最後の未完成群 $\pi_{16}^9=\mathbb Z/16\{\sigma_9\}$ について、既存の数学的規則と出典から等式をどこまで再現できるかを測定する。

R28 で完成した $\pi_{15}^8=\mathbb Z\{\sigma_8\}\oplus\mathbb Z/8\{E\sigma'\}$ を対照群とする。5 ProofStep・4 出典・信頼検証済みを確認する。

## 調査対象

- `phase169_r10d2_general_family_definition/family_citation.py`：出典付き定義、具体化、連続する生成元の像。
- `phase177_r5_general_suspension_equality_isolated/rule.py` と R6 public provider：GeneratorImage から懸垂等式への変換。
- `relation_rules.py`：等式の対称律・整数倍による保存・推移律。
- `phase174_r3_r5_finite_cyclic_extension/rule.py`：指数2の巡回群拡大。
- `phase179_r12_lemma514_source_isolated/source.py`：既存の Lemma 5.14 の型付き等式。
- `phase169_r10eq_r1_universal_stable_definition/definition.py`：安定範囲に限った別規則との差異。

採用 TeX の σ-family 定義は Lemma 5.14 の後の $\sigma_n:=E^{n-8}\sigma_8$（$n\geq8$）。既存の位置検証では定義の位置は 10450、Lemma 5.14 は 10400。原版照合を新たに行ったものではない。

## 測定方法

実際の Web 探索から得た screened bridge と provider を使用する。旧監査補助関数の測定対象 whitelist だけを一時的に変更する。探索・台帳・DB・信頼検証を差し替えない。対象群自身の DB 採用と GIVEN を拒否する。先行 DB の $\pi_{14}^7=\mathbb Z/8\{\sigma'\}$ は既存の採用条件で再検証する。

各段階の公開候補、実際の探索での訪問・採用、同一規則・同一順序の前提による候補再実行、および独立した既存規則による再実行を区別する。

1. 定義の具体化（8,9）。
2. GeneratorImage の導出。
3. $E\sigma_8=\sigma_9$ とその逆向き。
4. $2\sigma_9=2E\sigma_8$（整数倍の保存）。
5. $2\sigma_9=E^2\sigma'$（既存 Lemma 5.14 と推移律）。
6. 実際の探索で採用済みの指数2条件、先行 DB、上記等式から巡回群構造を再実行。
7. 既存の公開候補が巡回群構造を群等式へ変換できるかを測定する。

各再実行は実際の ProofStep を保持する。既存の型付き推論を再実行していない新たな GIVEN は作成しない。数学的前提を欠いた段階は未再現として記録する。再実行済みの証明木については、出典付き葉・先行 DB と全推論の一致を再検査する。これを公開証明の認証・完成とは扱わない。

## 完了条件

- n=8 の公開完成証明を維持する。
- n=9 の公開未完成状態と対象群自己参照の不在を確認する。
- 各段階の候補と再実行成否を JSON に保存する。
- 最初の不足接続を `FIRST_MISSING_PUBLIC_CONNECTION` として報告する。
- 限定 pytest がすべて成功し、追跡済みファイルに変更がない。

監査 PASS は測定の成功を意味する。等式の再現が未成功であっても、その理由を記録できれば監査として正常な結果である。`DOUBLE_EQUALITY_REPLAY_VERIFIED`、`CYCLIC_REPLAY_VERIFIED`、`ROOT_REPLAY_VERIFIED` は実測値であり、真とは事前に決めない。

## 境界

新規数学規則・GIVEN・公開 Provider・Renderer 変更なし。R31 で必要な最小限の探索接続を選択し、R32 で公開完成を検証する。全体 pytest は Phase の終了時だけ実施する。
