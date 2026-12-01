# Phase 179 R27R1 独立実装

## 数学的契約
Proposition 4.4 の正の恒等生成元の場合を扱う。
$H(\alpha)=\iota_{2n-1}$、$\pi_{2n-2}^{n-1}=\mathbb Z/m\{\beta\}$、$\pi_{2n-1}^{2n-1}=\mathbb Z\{\iota_{2n-1}\}$ のとき、同命題の同型 $(b,c)\mapsto Eb+\alpha\circ c$ により $\pi_{2n-1}^{n}=\mathbb Z\{\alpha\}\oplus\mathbb Z/m\{E\beta\}$ を得る。恒等写像との合成と懸垂による生成元の移送を同型の適用に含める。

## 制限と検証
- 直和の順序は自由、有限。負符号・他の直和型は今回対象外。
- 証明目標の型から候補を構成し、二つの先行 DB を厳密に再照合する。目標 DB 自身は採用しない。
- Proposition 4.4 と Hopf 等式は実際の screened bridge の唯一の出典を要求する。既存の Lemma 5.4 抽出の再現も認める。新規 GIVEN は追加しない。
- n=4,8 の実際の公開探索文脈を捕捉して独立適用。公開 Provider を変更しない。
- R28 で公開接続と trust gate、R29 で Renderer を扱う。n=9 には変更しない。
- ローカル統合実行は未確認。限定 pytest の成功をもって R27 の判定を行う。

## R27R1 修正
R26 の未完成判定と整合させ、n=8 の公開探索状態は `partial` または `search_failed` のみ許容する。Web の未完成キー、信頼検証未完了、結論なしを併せて要求する。n=4 は完成・信頼検証・未解決 Goal なし・結論一致を要求する。直和規則と全負例テストは変更しない。
