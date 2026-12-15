# EHP Proof Tracer — 証明記録



この文書は、代表的な数学的証明および証明基盤の記録索引である。



詳細な過去記録は内容を削除せず `docs/proof_records/` 以下へ保存する。



現在の設計は `docs/design.md`、開発履歴は `docs/development_log.md`、今後の計画は `docs/roadmap.md` を参照する。



---



# 数学的証明記録



## 初期記録 / Toda 式 (5.8)



`docs/proof_records/early_records_and_toda_5_8.md`



## Toda Lemma 5.7 から Lemma 5.10



`docs/proof_records/toda_5_7_to_5_10.md`



## Toda Proposition 5.11 から Lemma 5.16



`docs/proof_records/toda_5_11_to_5_16.md`



## 安定 stem \(G_0\) から \(G_7\)



`docs/proof_records/stable_stems_g0_g7.md`



---



# 証明基盤の記録



## Phase 79–89



`docs/proof_records/proof_infrastructure_079_089.md`



証明 Repository、repository 支援推論、自動規則選択、有界 producer 探索、診断、depth パラメータ化、有限 retry、具体的定理 instance filtering の記録。



## Phase 90–101



Toda 群問い合わせ、群正規化、EHP / 証明 provenance、表示 / レポート、標準運用 repository、CLI、生成元探索の記録。



## Phase 102



`docs/proof_records/production_proof_scope_exploration_102.md`



代表結果:



$$

\nu' \in \{\eta_3,2\iota_4,\eta_4\}_1,

\qquad

H(\nu')=\eta_5.

$$



## Phase 103



`docs/proof_records/applicable_theorem_relevance_103.md`



```text

適用候補 != 証明成功

関連度カテゴリ != 定理事実

表示順 != 定理順位付け

```



## Phase 104–108 qualified execution provenance



Phase 104–108 は applicability candidate から安全な qualified execution と user-facing execute workflow までを構築した。



Phase 108 final:



```text

8850 passed in 380.25s

```



## Phase 109–113



known-group identity、indexed \(\sigma_n\)、proof replay、operation query、CLI audit、symbolic specialization reuse を整備。



```text

Phase 109: 8998 passed in 493.70s

Phase 110: 9055 passed in 455.09s

Phase 113: 9081 passed in 434.58s

```



## Phase 114 `E(nu_5)` handoff provenance



$$

E(\nu_5)=\nu_6.

$$



```text

concrete specialization

!= new theorem root

!= general E evaluator

```



## Phase 115 `E(sigma_11)` handoff provenance



$$

E(\sigma_{11})=\sigma_{12}.

$$



```text

concrete definitional specialization

!= new theorem root

!= general E evaluator

```



## Phase 116–125 Web provenance boundary



```text

Web UI != proof truth

Web proof replay != new proof search

Web execution adapter != execution semantics

candidate selection form != theorem ranking

```



## Phase 126 executable relevance provenance boundary



```text

proof-scope relevance

!= applicability relevance

!= executable relevance

```



## Phase 127 capability pressure provenance audit



operation-query 残件を監査。



## Phase 128 `E(nu_5 o eta_8)=0` handoff provenance



$$

E(\nu_5\eta_8)=0.

$$



直接 premise:



$$

\pi_{10}^6=0.

$$



```text

theorem-specific specialized query fact

!= repository mutation

!= new independent theorem root

```



## Phase 129 `E(nu_prime)` membership handoff provenance



source fact:



$$

\pi_7^4=

\mathbb Z\{\nu_4\}

\oplus

\mathbb Z/4\{E\nu'\}.

$$



採用:



$$

E\nu' \in \pi_7^4.

$$



```text

membership specialized step

→ existing pi_7^4 decomposition

→ existing Proposition 5.6 ancestry

```



final:



```text

9268 passed in 569.71s (0:09:29)

```



Phase 129 完了。



---



# Phase 130 standard-query provenance



Phase 130 は新しい数学定理を増やすのではなく、既存証明を standard query から正しく利用できるようにする provenance orchestration を整備した。



## low-dimensional recovery



既存 proof ancestry から concrete group result を回収。



代表:



$$

\pi_3^2,\quad

\pi_4^3,\quad

\pi_4^2,\quad

\pi_5^3.

$$



```text

existing ProofStep reuse

!= new theorem fact

```



## stable family specialization



$$

\pi_{n+1}^n=\mathbb Z/2\{\eta_n\},

$$



$$

\pi_{n+2}^n=\mathbb Z/2\{\eta_n\eta_{n+1}\},

$$



$$

\pi_{n+3}^n=\mathbb Z/8\{\nu_n\},

$$



$$

\pi_{n+4}^n=0,

$$



$$

\pi_{n+5}^n=0,

$$



$$

\pi_{n+6}^n=\mathbb Z/2\{\nu_n^2\}.

$$



generic specialization は theorem の range guard を維持し、低次元 concrete branch を上書きしない。



## foundational query results



### diagonal



$$

\pi_n^n\cong\mathbb Z\{\iota_n\}.

$$



### circle



既存 Phase 56 symbolic result を再利用:



$$

\pi_{i-1}^1=0.

$$



### connectivity



$$

1\le n+k<n

\Rightarrow

\pi_{n+k}^n=0.

$$



この connectivity zero は repository-backed `TodaGroupResult` として `ProofStep` を保持する。



### \(\pi_0\) boundary



$$

n+k=0

$$



は ordinary `TodaGroupResult` とせず、path component information として分離。



### negative dimension



$$

n+k<0

$$



は classical unstable domain 外として分離。



```text

negative stem accepted

!= negative homotopy group normalized to zero

```



## \(\pi_{16}^9\) concrete sigma provenance



Toda Proposition 5.15 ancestry には既に



$$

\pi_{16}^{9}

=

\mathbb Z/16\{\sigma_9\}

$$



の concrete `ProofStep` が存在する。



Phase 130-11 はこの node を standard query に接続した。



```text

n=9,k=7

→ standard.toda.prop515 proof scope

→ exact pi16_9 concrete node

→ normalized group result

```



generic indexed sigma specialization の境界は \(n\ge10\) のまま。



```text

pi16_9 concrete recovery

!= generic sigma specialization

!= new theorem root

```



## repository boundary



Phase 130 の specialization / concrete recovery は standard repository root を変更しない。



```text

standard.toda.prop56

standard.toda.prop58

standard.toda.prop511

standard.toda.prop515

```



を維持。



## regression boundary



```text

python -m pytest tests -q

9308 passed in 577.02s (0:09:37)

```



Phase 130 完了。



---



# Phase 131 group-result proof replay provenance



Phase 131 は新しい数学的証明を追加せず、既存の group result が保持している `ProofStep` を user-facing replay に接続した。



## identity boundary



`TodaGroupResult` は



```text

source_entry

proof_step

```



を保持する。



不変条件:



```text

group_result.proof_step is group_result.source_entry.step

```



Phase 131 replay はこの identity を維持する。



```text

group-result replay

!= proof reconstruction

!= theorem lookup by generator

!= new theorem root

```



## recursive provenance reuse



既存:



```text

extract_toda_recursive_proof_provenance(group_result)

```



を再利用。



保持情報:



```text

root ProofStep

shortest depth

role

proof edges

ProofStep identity

```



Phase 131 core API はこの provenance を depth で切り出すだけであり、新しい graph traversal semantics を導入しない。



## representative result



$$

\pi_{16}^{9}

=

\mathbb Z/16\{\sigma_9\}.

$$



root provenance:



```text

Theorem: Toda Proposition 5.15

Phase: 75

Repository key: standard.toda.prop515::pi16_9

```



depth 1 では既存 premise として Toda (4.8)、Lemma 5.14、\(\sigma\)-family definition、\(\pi_{12}^{5}\) 群結果などを辿る。



depth 2 ではさらに \(\sigma''\)-bridge、\(\sigma'\) branch、\(\pi_{14}^{7}\)、Lemma 5.13 など既存 premise ancestry を辿る。



```text

displayed ancestry

!= new proof synthesis

```



## zero-group replay



$$

\pi_9^2=0

$$



は generator を持たないが、`TodaGroupResult.proof_step` を直接 root にするため replay 可能。



```text

zero group

!= no proof

```



## connectivity-zero replay



Phase 130 foundational result:



$$

\pi_{10}^{11}=0

$$



は



```text

Theorem: Sphere connectivity

Phase: 130

```



を持つ repository-backed group result なので replay 可能。



premise を持たないため、現状では depth 0 のみとなる。



## domain-only boundary



$$

\pi_0(S^n)

$$



の path-component information と、負次元 out-of-domain information は ordinary `TodaGroupResult` ではない。



したがって:



```text

domain-only information

!= group-result proof replay target

```



## CLI / Web presentation boundary



CLI:



```powershell

python main.py group-proof 9 7

python main.py group-proof 9 7 --depth 2

```



Web:



```text

Group query

→ Result

→ Proof depth 0 / 1 / 2

→ Show proof

```



CLI / Web は同じ group-result proof replay core を利用する。



```text

CLI renderer != proof truth

Web renderer != proof truth

```



## regression boundary



focused:



```text

Phase 131-3: 8 passed in 2.73s

Phase 131-4: 14 passed in 7.61s

Phase 131-5: 39 passed in 17.21s

```



repository-wide final:



```text

python -m pytest tests -q

9333 passed in 583.64s (0:09:43)

```



Phase 131 完了。



---



# Phase 132 deterministic proof presentation provenance



Phase 132 は既存 proof trace を Trace / Outline / Narrative へ表示する presentation layer を実装した。



数学的 ground truth は引き続き `ProofStep` と実際の premise ancestry である。



## common presentation core



追加:



```text

TodaGroupProofPresentation

```



source:



```text

TodaGroupResultProofReplayResult

```



nodes:



```text

replay.steps

```



edges:



```text

existing recursive provenance edges

→ replay で選択済み node のみに filter

```



重要:



```text

presentation edge

!= flat depth から推測した edge

```



`ProofStep.premises` 由来の実 edge を使用する。



## Trace provenance boundary



Trace は Phase 131 replay の監査表示であり、Phase 132 でも ground truth presentation として維持する。



```text

Trace

→ Depth / Role / Rule / statement

```



Phase 132 は Trace semantics を変更しない。



## Outline provenance boundary



Outline は presentation edge を hierarchy として表示する。



同じ parent の premise は `premise_index` 順。



```text

Outline hierarchy

→ actual premise edge



Outline hierarchy

!= shortest_depth の差分から推測

```



shared dependency は graph 上複数 parent から参照されるため、Outline に複数位置で現れても graph の重複ではない。



## Narrative provenance boundary



Narrative は固定テンプレートで presentation graph を文章化する。



```text

〜を用いる。

これらから、〜を得る。

したがって、〜を得る。

```



unsupported statement は安全な existing renderer / rule name / type name fallback を使う。



```text

Narrative

!= new proof fact

!= theorem inference

!= guessed mathematical paraphrase

!= free-form LLM proof

```



## sibling order / causal order boundary



\(\pi_{16}^{9}\) の DAG では direct premise が別 premise の ancestry にも使われる。



したがって:



```text

root premise_index order

!= Narrative global first-occurrence order

```



Narrative は dependency-first でよい。



## shared dependency dedup provenance boundary



Phase 132-8 では `ProofStep` identity で Narrative subtree の再展開を抑制。



```text

first occurrence

→ expand subtree



later occurrence

→ 既出の...を用いる。

```



ただし:



```text

Narrative dedup

!= ProofStep deletion

!= proof edge deletion

!= repository mutation

```



Trace / Outline は変更しない。



## CLI presentation boundary



```powershell

python main.py group-proof 9 7 --mode trace

python main.py group-proof 9 7 --mode outline

python main.py group-proof 9 7 --mode narrative

```



default:



```text

trace

```



Phase 131 compatibility を維持。



## Web presentation boundary



Web group proof:



```text

Proof depth: 0 / 1 / 2

Proof view: Trace / Outline / Narrative

```



Outline / Narrative は同じ renderer を再利用。



Web adapter は mathematical fragment を `data-latex` へ分離するだけで、proof semantics を再実装しない。



```text

Web adapter

!= second proof graph

!= second narrative engine

```



## regression boundary



focused / related:



```text

Phase 132-4: 10 passed / related 35 passed

Phase 132-5: 8 passed / related 43 passed

Phase 132-6: 9 passed / related 52 passed

Phase 132-7: 9 passed / related 61 passed

Phase 132-8: 8 passed / related 69 passed

Phase 132-9: 15 passed / related 84 passed

```



repository-wide final:



```text

python -m pytest tests -q

9392 passed in 587.98s (0:09:47)

```



Phase 132 完了。



---



# Phase 133 Narrative presentation provenance



Phase 133 は Phase 132 の proof graph / replay を変更せず、既存 statement を人間向けに表示する Narrative presentation のみを改善した。



数学的 ground truth は引き続き



```text

ProofStep

ProofStep.premises

ProofStep.inference_rule

existing recursive provenance

```



である。



## presentation-only boundary



Phase 133 で追加した human-readable label は、statement type の**表示名**である。



```text

human-readable Narrative label

!= theorem fact

!= new inference rule

!= statement semantic rewrite

!= new proof edge

!= new theorem root

```



表示優先順:



```text

existing LaTeX renderer

→ explicit Narrative label

→ inference rule name

→ statement type name

```



明示的 label がない statement では safe fallback を維持する。



## shared dependency wording boundary



Phase 132 の shared-dependency dedup 自体は維持。



Phase 133 では表示文面のみ変更。



```text

first occurrence

→ subtree を通常展開



nested immediate reuse

→ 重複展開しない



必要な再参照

→ すでに得た ... を用いる。

```



接続語:



```text

premise 1件

→ このことから



premise 2件以上

→ これらから

```



```text

wording change

!= proof graph change

!= provenance deletion

```



## representative human-readable labels



代表的に以下を明示表示した。



```text

Toda (5.2) の η₂ 合成同型

ν′ に対する Lemma 5.2 の Toda bracket 特殊化

Toda (5.5) の ν-family 有限次元結果

Toda (5.6) の ν₄ 分解

Toda (5.6) の ν₄ 分解同型

Δ 写像が零写像であること

Hopf 写像の単射性

E²: π₆³ → π₈⁵ の単射性

π₈⁵ / E²π₆³ が位数 2 であること

Toda Proposition 5.1 の有限次元結果

Toda Proposition 5.6 の有限次元結果

Toda Proposition 5.11 の有限次元結果

π₁₂⁵ の位数 2 の Hopf 像への同型

Toda Lemma 5.13 の σ‴ に関する結果

Theorem 3.6 と Lemma 5.14 を結ぶ σ″ の関係

Toda Lemma 5.14 の σ′ に関する結果

Toda Lemma 5.14 の σ₈ に関する結果

π₁₆⁹ の位数 16 と E⁴ の単射性

σ-family の定義

```



これらは既存 proof statement の表示のみを改善する。



## representative audit boundary



最終監査対象:



$$

\pi_6^3,\quad

\pi_8^5,\quad

\pi_{10}^4,\quad

\pi_{12}^5,\quad

\pi_{16}^9

$$



depth 1 / 2 の10ケースを確認。



結果:



```text

Internal wording audit

→ 0件



Old / awkward Narrative wording

→ 0件

```



\(\pi_{16}^{9}\) depth 2 の代表表示:



```text

Theorem 3.6 と Lemma 5.14 を結ぶ σ″ の関係

Toda Lemma 5.14 の σ′ に関する結果

Toda Lemma 5.14 の σ₈ に関する結果

σ-family の定義

```



## regression boundary



focused:



```text

43 passed in 14.16s

```



repository-wide final:



```text

python -m pytest tests -q

9403 passed in 605.52s (0:10:05)

```



Phase 133 完了。



---



# Phase 134–136 Narrative proof presentation record



Phase 134–136 では proof graph / theorem fact を変更せず、代表証明を人間が読める数学的 Narrative として表示する経路を改善した。



## \(\pi_6^3\) final Narrative structure



対象:



$$

\pi_6^3=\mathbb Z/4\{\nu'\}.

$$



### Toda bracket の定義順序



Toda Lemma 5.2 の適用では



$$

2\alpha=0

$$



が



$$

\{\eta_3,2\iota_4,E\alpha\}_1

$$



を定義するための条件になる。



\(\alpha=\eta_3\) として、まず



$$

2\eta_3=0

$$



を確認する。



その後



$$

\{\eta_3,2\iota_4,\eta_4\}_1

$$



が定義でき、この bracket のある元を \(\nu'\) と定める。



$$

\nu'\in\{\eta_3,2\iota_4,\eta_4\}_1.

$$



Lemma 5.2 より



$$

\nu'\in\pi_6^3,

\qquad

H(\nu')=\eta_5,

\qquad

2\nu'=\eta_3^3.

$$



### Toda Proposition 2.2



右合成公式



$$

H(\alpha\circ E\beta)

=

H(\alpha)\circ E\beta

$$



を \(\alpha=\nu'\)、\(\beta=\eta_5\) に適用する。



$$

\eta_6=E\eta_5

$$



なので



$$

H(\nu'\eta_6)

=

H(\nu'\circ E\eta_5)

=

H(\nu')\circ E\eta_5

=

\eta_5\eta_6

=

\eta_5^2.

$$



### EHP exact sequence



位数決定では



$$

\pi_7^3

\xrightarrow{H}

\pi_7^5

\xrightarrow{\Delta}

\pi_5^2

\xrightarrow{E}

\pi_6^3

\xrightarrow{H}

\pi_6^5

$$



を用いる。



$$

\pi_7^5=\mathbb Z/2\{\eta_5^2\}

$$



かつ \(H(\nu'\eta_6)=\eta_5^2\) なので



$$

H:\pi_7^3\to\pi_7^5

$$



は全射。



完全性から



$$

\operatorname{Im}H

=

\ker\Delta

=

\pi_7^5

$$



となり、



$$

\Delta:\pi_7^5\to\pi_5^2

$$



は零写像。



さらに



$$

\operatorname{Im}\Delta

=

\ker E

=

0

$$



なので



$$

E:\pi_5^2\to\pi_6^3

$$



は単射。



### final short exact sequence



$$

H(\nu')=\eta_5,

\qquad

\pi_6^5=\mathbb Z/2\{\eta_5\}

$$



より



$$

H:\pi_6^3\to\pi_6^5

$$



は全射。



したがって



$$

0

\longrightarrow

\pi_5^2

\xrightarrow{E}

\pi_6^3

\xrightarrow{H}

\pi_6^5

\longrightarrow

0.

$$



$$

\pi_5^2=\mathbb Z/2\{\eta_2^3\},

\qquad

\pi_6^5=\mathbb Z/2\{\eta_5\}

$$



なので \(\pi_6^3\) の位数は 4。



一方、



$$

2\nu'=\eta_3^3

$$



かつ \(\eta_3^3\) の位数が 2 なので \(\nu'\) の位数は 4。



よって



$$

\pi_6^3=\mathbb Z/4\{\nu'\}.

$$



## presentation / provenance boundary



```text

Narrative ordering

!= theorem fact change



explicit Toda Proposition 2.2 formula

!= new operation evaluator



connected EHP sequence display

!= new EHP semantics



short exact sequence display

!= new group engine



Web KaTeX adapter

!= proof truth

```



focused regression:



```text

65 passed in 15.85s

```



repository-wide final:



```text

9517 passed in 575.31s (0:09:35)

```



Phase 136-2 完了。



# Phase 137 Web presentation / provenance record



Phase 137 は proof fact、proof graph、theorem root、operation semantics を 変更せず、Web と文書の presentation のみを整理した。



## static Group query math



Web の Group query 説明にある project quantity



$$

\pi_{n+k}^{n}

$$



を既存 `data-latex` / KaTeX 経路へ接続した。



```text

static Web math rendering

!= new group fact

!= group-query normalization

!= proof step

```



## provenance separator cleanup



template に残っていた mojibake `窶・` は provenance data 自体ではなく、表示 separator の encoding 崩れだった。



Phase 137 では過去の正常表示と同じ em dash `—` へ戻した。



```text

separator repair

!= provenance metadata change

!= theorem / phase value change

!= repository key change

```



実画面では Generator execution の



```text

Toda Proposition 5.8 — Phase 68

```



などを確認した。



## input syntax boundary



```text

H(nu_prime)

E(nu_5)

sigma_11

```



は parser / generator input の例であり、数学表示用 TeX ではない。



したがって Phase 137 でも plain text を維持した。



## documentation display-math boundary



主要文書の display math delimiter は GitHub Markdown で確実に表示されるよう `$$ ... $$` へ統一した。



```text

documentation delimiter normalization

!= proof normalization

!= theorem statement rewrite

!= mathematical semantics change

```



focused / related regression:



```text

Phase 137-2: 3 passed in 6.96s

Phase 137-3: 56 passed in 20.23s

```



repository-wide final regression は Phase 137 final でのみ実行する。



---

# 記録原則



数学的な根拠は `ProofStep` と、その実際の premise ancestry である。



```text

証明記録 != 証明事実

表示 != proof truth

production repository の組み立て != 定理事実

探索結果 != 新しい定理事実

proof-scope 走査 != 定理探索

適用候補 != 成功した証明

候補番号 != theorem priority

known-group 証明再生 != theorem application execution

show-proof != execute

operation-query 検索 != evaluator

operation-query 結果 != 新しい独立 theorem root

query-proof replay != enclosing theorem replay

LOOKUP_MISS != evaluator required

limited operation handoff != general query inference

theorem-specific concrete specialization != general evaluator

target-zero theorem-specific specialization != general target-zero evaluator

theorem-specific membership handoff != general membership evaluator

GROUP_MEMBERSHIP != recursive containment semantics

stable group specialization != unrestricted AST substitution

concrete proof recovery != new theorem root

negative stem acceptance != negative homotopy-group theorem

pi_0 boundary information != ordinary group result

Web execution adapter != execution semantics

proof-scope relevance != executable relevance

applicability relevance != executable relevance

aggregate statement の同居 != executable source relevance

executable relevance filtering != theorem ranking

group-result replay != generator-first lookup

group-result replay != new proof search

proof narrative != new proof

Outline hierarchy != inferred hierarchy

Narrative deduplication != proof graph mutation

Narrative label != theorem fact

human-readable label != semantic rewrite

Web proof presentation != proof truth

```



既存記録は原則として削除せず、確定した意味論訂正がある場合のみ訂正する。



# Phase 143 semantic Narrative provenance record



Phase 143 は新しい数学的証明を追加した Phase ではない。



目的は、既存 `ProofStep` が保持する statement の semantic structure を Narrative で可視化し、内部 rule name を数学的説明の代用として表示する箇所を解消することだった。



## provenance boundary



数学的 ground truth は引き続き



```text

ProofStep.conclusion

ProofStep.premises

ProofStep.inference_rule

existing proof ancestry

```



である。



Phase 143 の renderer は `ProofStep.conclusion` の型と保存済み fields を読む。



```text

stored semantic field

→ rendering source



renderer-generated inference

→ 禁止

```



したがって、保存されていない零端点、同型、単射性、位数、完全性などを renderer が推測して追加してはならない。



## representative semantic records



Toda Lemma 5.10 の bracket modulo statement:



$$

\Delta(\iota_{13})

\in

\{\nu_6,\eta_9,2\iota_{10}\}

\pmod{2\pi_{11}^{6}}.

$$



Toda Proposition 5.9 の kernel statement:



$$

\ker\left(

\Delta:\pi_8^5\to\pi_6^2

\right)

=

\mathbb Z/2\{4\nu_5\}.

$$



Toda Lemma 5.14 / Proposition 5.15 周辺では、保存された semantic relation、membership、Hopf relation、group decomposition を個別に表示する。



## transported decomposition provenance



$\pi_{15}^{8}$ の証明では transported decomposition



$$

\pi_{15}^{8}

\cong

\mathbb Z/8\{E\sigma'\}

\oplus

\mathbb Z\{\sigma_8\}

$$



と final standard-order conclusion



$$

\pi_{15}^{8}

=

\mathbb Z\{\sigma_8\}

\oplus

\mathbb Z/8\{E\sigma'\}

$$



は同じ文字列の重複ではない。



前者は導出途中の semantic decomposition、後者は最終的な標準順序の群表示である。



したがって:



```text

transported decomposition

→ preserve as derivation evidence



final group statement

→ preserve as conclusion

```



とする。



## direct-premise relocation provenance



$\pi_8^5$ の



$$

2\nu_5=E^2\nu'

$$



は依存関係に従って結論側へ relocation される direct premise である。



Phase 143 終盤の修正では、この premise を元位置にも復活させて二重表示することを避けた。



```text

relocated premise

→ one semantic occurrence in Narrative



Narrative relocation

!= ProofStep relocation

!= proof edge mutation

```



## completion audit



現行の実利用入口:



```text

_method_evidence_data(n, k)

→ presentation / blocks / sidecar / arguments

→ render_toda_group_proof_narrative_multi_argument_markdown()

```



を使用した completion audit:



```text

scanned groups: 128

scanned presentation nodes: 1663

rule-name fallback occurrences: 0

distinct fallback rule names: 0

render errors: 0

```



focused regression:



```text

33 passed in 20.96s

```



repository-wide final regression:



```text

9980 passed in 807.31s (0:13:27)

```



この結果を Phase 143 の provenance / presentation 完了境界とする。



```text

semantic Narrative

!= new proof



rule-name fallback 0

!= theorem completeness



render error 0

!= all mathematical statements proved



Narrative preservation / suppression / relocation

!= proof graph mutation

```



---



# Phase 144 generic Narrative / ownership provenance record



Phase 144 は新しい Toda の数学的証明を追加した Phase ではない。



目的は、Phase 143 までに semantic rendering 可能になった既存 `ProofStep` provenance を、

専用 renderer に依存せず証明全体の Narrative として組み立てる際の ownership、

argument boundary、contribution ordering を監査することだった。



## provenance source



数学的 ground truth は引き続き



```text

ProofStep.conclusion

ProofStep.premises

ProofStep.inference_rule

existing recursive provenance

```



である。



Phase 144 の generic Narrative はこれらを



```text

presentation

semantic sidecar

Narrative blocks

Narrative arguments

proof chains

ordered contributions

```



へ写して表示する。



```text

Narrative ownership

!= theorem ownership



contribution placement

!= proof edge creation



semantic closure

!= new proof inference

```



## complete replay provenance boundary



explicit positive depth の Narrative で semantic dependency closure を得るため complete replay

API を利用できる。



ただし complete replay は既存 proof ancestry をより完全に収集するだけで、新しい theorem

fact を生成しない。



depth 0 は明示的 bounded replay として維持する。



```text

depth 0

→ root boundary



complete replay

→ existing ancestry only

```



## R25-30-R3 boundary record



6代表群:



$$

\pi_6^3,\quad

\pi_8^5,\quad

\pi_{10}^4,\quad

\pi_{12}^5,\quad

\pi_{15}^8,\quad

\pi_{16}^9.

$$



current boundary inventory:



```text

pi_6^3:  selected=6 participating=6/6 detached=0/0 transport=1 missing=0

pi_8^5:  selected=10 participating=7/7 detached=3/3 transport=1 missing=0

pi_10^4: selected=22 participating=0/0 detached=22/0 transport=2 missing=0

pi_12^5: selected=46 participating=2/2 detached=44/0 transport=4 missing=0

pi_15^8: selected=54 participating=10/10 detached=44/0 transport=4 missing=0

pi_16^9: selected=54 participating=10/10 detached=44/0 transport=4 missing=0

```



aggregate:



```text

selected=192

participating=35

detached=157

detached_insertable=3

missing=0

```



R25-30-R3 では boundary classification と existing child Argument pair が対象ケースで一致した。



したがって:



```text

detached_insertable=3

!= proof provenance leak

!= ownership-boundary failure

```



と記録する。



## result-reuse provenance boundary



$\pi_{15}^8$ / $\pi_{16}^9$ の group-structure / definition entry では、owned entry 自身の

proof subtree が大きく再展開される場合がある。



これは provenance が誤って別 argument へ漏れたことを意味しない。



```text

large recursive expansion

→ result-reuse / already-established-result reuse pressure



large recursive expansion

!= argument-boundary leak

```



この問題は Phase 144 では proof graph を変更せず、将来 concrete blocker になった時点で

最小一般規則として扱う。



## final verification record



canonical repository-wide:



```text

10298 collected

10273 passed

25 failed

2321.20s (0:38:41)

```



25 failures は historical R5-39〜R5-43 completion / fixed-count snapshots に限定された。



maintenance policy:



```text

production renderer を旧 snapshot に戻さない

190 を 192 へ単純置換して新 snapshot にしない

33 を 35 へ単純置換して新 snapshot にしない

structural invariant を current test boundary とする

```



focused maintenance:



```text

66 passed in 1308.82s (0:21:48)

```



この後 repository-wide suite は再実行していない。



したがって Phase 144 の provenance record は、



```text

canonical whole-suite evidence

+

historical-snapshot focused maintenance evidence

```



の組として保持する。



## next-phase provenance boundary



Phase 145 は default display を Narrative + depth 2 に変更するだけであり、proof provenance

そのものを変更しない。



Phase 146 以降は concrete proof pressure を1件ずつ扱い、その不足だけを general rule

として実装する。



---



# Phase 145 default presentation / regression provenance record



Phase 145 は数学的 proof provenance を変更した Phase ではない。



目的は、Phase 144 までに構築した group-result Narrative を通常利用時の default

presentation とすることだった。



## default presentation boundary



default:



```text

mode = Narrative

depth = 2

```



explicit selection:



```text

Trace / Outline / Narrative

depth 0 / 1 / 2

```



は維持する。



```text

default mode change

!= ProofStep change



default depth change

!= proof ancestry change



Narrative default

!= Narrative theorem inference

```



Phase 145 の default depth 2 は user-facing initial selection であり、

既存 complete replay / bounded replay semantics を別物へ変更するものではない。



## repository cleanup provenance boundary



historical Phase artifact は `archive/phases/` 以下へ整理した。



canonical tests が必要とする test helper / audit helper は archive-only artifact と

同一視せず、canonical dependency として利用可能な状態を維持する。



cleanup 後の import regression は数学的 provenance の failure ではなく test collection

infrastructure の compatibility problem だった。



確認した mixed import inventory:



```text

tests.test_* package imports: 43

bare test_* imports: 547

unique bare test_* modules: 184

bare modules without canonical target: 0

```



最終 test-only compatibility:



```text

tests/__init__.py

tests/conftest.py

```



production proof repository、`ProofStep`、Narrative renderer の数学的 semantics は変更していない。



## final verification record



focused:



```text

46 passed in 15.62s

```



canonical collection:



```text

10303 tests collected

```



repository-wide final:



```text

10303 passed in 2375.31s (0:39:35)

```



したがって Phase 145 の provenance boundary は:



```text

Narrative + depth 2 default

+

repository/test infrastructure closure

```



であり、



```text

new theorem fact

new proof edge

new proof search

new Narrative generalization rule

result-reuse framework

```



は含まない。



Phase 146 以降は concrete proof pressure を1件ずつ選び、その不足に必要な最小一般規則だけを

追加する。



---



# Phase 146 historical Narrative comparison / provenance record



Phase 146 は $\pi_6^3$ の数学的 theorem fact を変更する Phase ではない。



比較対象:



$$

\pi_6^3=\mathbb Z/4\{\nu'\}.

$$



historical baseline:



```text

Phase 136-2

commit 908e24db89669750949fa9ad149f5e306ac05546

```



## preserved mathematical core



historical/current 比較では、少なくとも次の数学的 core が current proof provenance に

保持されていることを確認した。



$$

2\eta_3=0,

$$



$$

\nu'\in\{\eta_3,2\iota_4,\eta_4\}_1,

$$



$$

\nu'\in\pi_6^3,

\qquad

H(\nu')=\eta_5,

$$



$$

2\nu'=\eta_3^3,

$$



および EHP exactness と final group relation。



したがって Phase 146 の問題は theorem fact の消失そのものではなく、stored proof facts を

Narrative として選択・所有・配置・説明する presentation structure の差である。



## historical/current structural pressure



Phase 146-8 raw inventory:



```text

historical units: 17

current units: 82

ADDED: 47

DUPLICATED: 35



sequence-related:

historical 4

current 44



[R#]:

historical 8

current 1

```



raw matcher の `PRESERVED=0 / LOST=17` は unit 粒度差の影響を受けるため、数学的 fact loss

の件数として使用しない。



## current argument provenance diagnostics



Phase 146-9 R3:



```text

establish_group_structure:

method_evidence=3

components=1

primary=True

primary_windows=3

contributions=2



establish_order:

method_evidence=2

components=1

primary=True

primary_windows=2

contributions=2



establish_definition:

method_evidence=0

components=0

primary=False

primary_windows=0

contributions=0

```



この記録から、



```text

order argument has no primary exactness component

```



という説明は採用しない。



問題は historical proof-purpose と current method ownership / explanatory placement の差である。



## renderer-layer provenance boundary



Phase 146-9 では



```text

base multi-argument chars: 1377

contribution-connected chars: 1579

contribution renderer changes output: True

argument builder uses direct dependency indices: True

contribution renderer performs post-render insertion: True

```



を確認した。



したがって proof fact が graph 上に存在することと、その fact が historical と同じ説明位置に

現れることを同一視しない。



```text

proof provenance presence

!= Narrative explanatory placement



argument dependency

!= post-render contribution placement

```



## root-cause provenance classification



12 visible difference families を次へ集約した。



```text

RC1 Argument-method ownership

RC2 Recursive exactness evidence exposure

RC3 Contribution ownership / insertion ordering

RC4 Generic provenance / reason prose

RC5 EHP semantic naming

RC6 Final equation numbering / prose formatting

```



修正依存順:



```text

RC1 → RC2 → RC3 → RC4 → RC5 → RC6

```



RC6 は selection / ordering の下流であるため、historical tag を target-specific に

先に再現しない。



## Phase 146-7 production provenance



Phase 146-7 の generic prose fusion は presentation-only rule である。



```text

argument purpose

+

primary exactness transition

→ fused purpose/method sentence

```



これは



```text

new theorem fact

new proof edge

new exactness fact

new EHP evaluator

```



ではない。



## closure boundary



Phase 146 完了時点で次を維持する。



```text

existing ProofStep provenance

existing theorem facts

existing proof graph

existing proof search

pi_6^3 public route gate

```



Phase 147 以降で root cause を修正する場合も、stored provenance から一般的に導ける

presentation rule だけを追加し、historical $\pi_6^3$ の文字列を直接 special case として

埋め込まない。



## final verification record



Test Performance Repair 1〜9 後の repository-wide final:



```text

10306 passed in 1304.31s (0:21:44)

```



この結果を Phase 146 の final regression boundary とする。



---



# Phase 147 Argument-method ownership provenance record



Phase 147 は新しい Toda の数学的 theorem fact を追加した Phase ではない。



対象は Phase 146 で RC1 と分類した Narrative presentation 上の

`Argument-method ownership` である。



## ownership provenance boundary



数学的 ground truth は引き続き



```text

ProofStep.conclusion

ProofStep.premises

ProofStep.inference_rule

existing recursive provenance

```



である。



Phase 147 で追加した ownership API は、既存 proof provenance から取得できる



```text

argument relevant groups

method evidence

exactness method components

```



を組み合わせ、



```text

Narrative Argument

→ primary exactness method component | None

```



という presentation 上の関係を導出する。



したがって:



```text

Argument-method ownership

!= theorem ownership



primary exactness ownership

!= new exactness fact



ownership selection

!= new proof search



ownership selection

!= proof edge creation



ownership API

!= EHP evaluator

```



## supporting blocks と method ownership の分離



Phase 147 の audit では、



```text

Argument.supporting_blocks

```



と



```text

Argument method ownership

```



を同一視しないことを確認した。



`supporting_blocks` に exactness block が直接含まれなくても、既存 recursive provenance から

method evidence が得られる場合がある。



したがって ownership は `NarrativeArgument` の stored field として追加せず、

既存 semantic structure から導出する API とした。



## pi_6^3 ownership record



対象:



$$

\pi_6^3=\mathbb Z/4\{\nu'\}.

$$



Phase 147 RC1-4 では `establish_order` と `establish_group_structure` が、それぞれ異なる

primary exactness method を所有することを確認した。



```text

establish_order

→ $\nu'$ の位数決定の primary exactness method



establish_group_structure

→ $\pi_6^3$ の群構造決定の primary exactness method

```



これにより generic Narrative は proof purpose と method introduction を



```text

$\nu'$ の位数を決定するために、次の完全列を考える.

```



のように結び付けられる。



これは historical $\pi_6^3$ 専用文字列を埋め込んだものではない。



## RC1 / RC2 boundary



multi-argument renderer では primary-method selection を ownership API へ移した。



一方、body / evidence handling に必要な



```text

extract_toda_group_proof_narrative_argument_method_evidence()

```



は維持した。



したがって Phase 147 は、



```text

どの argument がどの primary method を所有するか

```



を扱うが、



```text

recursive exactness evidence を本文にどこまで表示するか

```



は変更しない。



後者は Phase 148 / RC2 の責務である。



同様に、



```text

short exact sequence

→ final group conclusion

```



などの contribution placement / ordering は Phase 149 / RC3 の責務として残す。



## final verification record



focused:



```text

RC1 ownership:

54 passed in 17.54s



Generic Narrative:

24 passed in 6.66s



Web group-proof Narrative:

20 passed in 10.72s

```



repository-wide final:



```text

10314 passed in 2942.66s (0:49:02)

```



この結果を Phase 147 / RC1 の final regression boundary とする。



```text

RC1 complete

!= historical pi_6^3 Narrative fully restored



RC1 complete

!= auxiliary exactness exposure solved



RC1 complete

!= contribution ordering solved

```



次の provenance / presentation pressure は Phase 148 / RC2

`Recursive exactness evidence exposure` とする。



---



# Phase 148 recursive exactness exposure / provenance record



Phase 148 は新しい Toda の数学的 theorem fact を追加した Phase ではない。



対象は Phase 146 で RC2 と分類した



```text

Recursive exactness evidence exposure

```



である。



## provenance boundary



数学的 ground truth は引き続き



```text

ProofStep.conclusion

ProofStep.premises

ProofStep.inference_rule

existing recursive provenance

```



である。



Phase 148 の exposure classification は、既存 provenance を Narrative 本文へ表示するかを

決める presentation rule である。



```text

OWNED_PRIMARY

UNOWNED_RECURSIVE

AMBIGUOUS_RELEVANT

```



したがって:



```text

Narrative suppression

!= ProofStep deletion



body contribution suppression

!= provenance deletion



exactness exposure class

!= theorem classification



semantic closure

!= new theorem inference

```



## OWNED_PRIMARY provenance



Argument が primary method として所有する exactness component では、

raw exactness window の反復表示を抑制しつつ、所有された method の説明に必要な

higher-level contribution を利用できる。



```text

raw window suppression

!= exactness fact deletion

```



## UNOWNED_RECURSIVE provenance



recursive dependency として存在するだけの exactness evidence は、

Narrative body へ自動展開しない。



この規則は raw exactness window だけでなく、その component から生成される

derived short exact sequence contribution にも適用する。



```text

UNOWNED_RECURSIVE

→ body contributions = ()



provenance

→ preserved

```



## Web bounded replay provenance



Phase 148 の監査で、Web Narrative が selected depth より complete replay を利用し、

深い recursive exactness evidence を本文へ持ち込んでいたことを確認した。



修正後:



```text

selected bounded replay

→ semantic closure

→ Narrative

```



とする。



semantic closure は既存 proof ancestry から表示に必要な dependency を補うだけである。



depth 0:



```text

closure = identity

```



positive depth の order calculation:



```text

ORDER relation

→ direct EQUALITY premise

→ direct EQUALITY premises of that equality

```



既存 registered definition closure は維持する。



## six-group audit record



対象:



$$

\pi_6^3,\quad

\pi_8^5,\quad

\pi_{10}^4,\quad

\pi_{12}^5,\quad

\pi_{15}^8,\quad

\pi_{16}^9.

$$



最終 RC2-4 audit:



```text

all bounded below complete = True

all closure-added exactness = 0

all visible raw exactness = 0

all ambiguous exposure = 0

```



これは raw exactness が proof graph から消えたことを意味しない。

Narrative body への exposure が抑制されたことを意味する。



## final regression record



focused:



```text

92 passed in 36.15s

```



canonical repository regression:



```text

pytest -q tests



10398 passed

3 failed

1316.54s (0:21:56)

```



3 failures は Phase 148 repair 中に誤変更された

`tests/test_phase144_6_pi6_generic_production_route.py`

の historical generic-route contract に限定された。



GitHub `develop` の現行 contract へ復元後:



```text

4 passed in 1.71s

```



repository-wide suite は再実行していない。



したがって final provenance record は、



```text

whole-suite measured evidence

+

focused stale-contract restoration evidence

```



として保持する。



## next-phase boundary



Phase 149 / RC3 は Narrative ordering を扱う。



```text

RC2:

what exactness evidence is exposed



RC3:

where exposed contributions are placed

```



Phase 148 では ordering rule を先取りしない。



---



<!-- PHASE149_RC3_CLOSURE -->

# Phase 149 RC3 Narrative ordering / provenance record



Phase 149 は新しい Toda theorem fact を追加していない。



対象は Phase 146 の RC3:



```text

Contribution ownership / insertion ordering

```



である。



## provenance boundary



数学的 ground truth は引き続き



```text

ProofStep.conclusion

ProofStep.premises

ProofStep.inference_rule

existing recursive provenance

```



である。



Phase 149 の placement rule は RC2 で表示可能と判定された existing contribution の Narrative 上の位置だけを変更する。



```text

Narrative placement

!= ProofStep placement



Narrative placement

!= proof edge creation



Narrative placement

!= theorem inference



Narrative placement

!= exactness exposure classification

```



## pi_6^3 record



対象:



$$

\pi_6^3=\mathbb{Z}/4\{\nu'\}.

$$



Phase 149 RC3-1 では final group conclusion より後に derived short exact sequence が表示されていた。



RC3-3 Repair R1 後は、



$$

0

\longrightarrow

\pi_5^2

\xrightarrow{E}

\pi_6^3

\xrightarrow{H}

\pi_6^5

\longrightarrow

0

$$



が owner `establish_group_structure` Argument の final conclusion より前に表示される。



この配置は $\pi_6^3$ 専用条件ではなく `OWNED_PRIMARY` exposure と owner conclusion の関係から決まる。



## six-group ordering record



対象:



$$

\pi_6^3,\quad

\pi_8^5,\quad

\pi_{10}^4,\quad

\pi_{12}^5,\quad

\pi_{15}^8,\quad

\pi_{16}^9.

$$



RC3-4:



```text

pi_6^3: owned_primary_visible=1, ordering_ok=True

pi_8^5: owned_primary_visible=1, ordering_ok=True

pi_10^4: owned_primary_visible=0, ordering_ok=True

pi_12^5: owned_primary_visible=0, ordering_ok=True

pi_15^8: owned_primary_visible=0, ordering_ok=True

pi_16^9: owned_primary_visible=0, ordering_ok=True



failures=[]

AUDIT_RESULT=PASS

```



focused regression:



```text

57 passed in 10.85s

```



## remaining boundary



$\pi_6^3$ の order Argument では、式 (1), (2) から得る



$$

2\nu'=\eta_3^3

$$



をさらに早い位置へ置く方が文章上自然である可能性がある。



ただしこれは exactness contribution placement ではなく calculation / derivation internal ordering である。



したがって:



```text

observed prose-order improvement

!= RC3 failure

```



として Phase 149 では production change を追加しない。



## final verification record



repository-wide final regression:



```text

﻿10416 passed in 1315.93s (0:21:55)

```



Phase 149 / RC3 完了。



次の provenance pressure は Phase 150 / RC4 `Generic provenance / reason prose` とする。

---



<!-- PHASE150_CLOSURE -->

# Phase 150 RC4 Generic provenance / reason prose provenance record



Phase 150 は新しい Toda theorem fact を追加していない。



対象は Phase 146 の RC4:



```text

Generic provenance / reason prose

```



である。



## provenance boundary



数学的 ground truth は引き続き



```text

ProofStep.conclusion

ProofStep.premises

ProofStep.inference_rule

existing recursive provenance

```



である。



Phase 150 の typed reason は、既存 proof provenance と semantic sidecar から導出される

Narrative presentation 上の理由情報である。



```text

typed reason

!= theorem fact



reason sentence

!= proof edge



reason sidecar

!= proof search



visible reason

!= provenance mutation

```



## visible reason multiplicity



6代表群:



$$

\pi_6^3,\quad

\pi_8^5,\quad

\pi_{10}^4,\quad

\pi_{12}^5,\quad

\pi_{15}^8,\quad

\pi_{16}^9

$$



について typed reason と rendered sentence の多重度を監査した。



共通 generic reason sentence について:



```text

pi_6^3:  typed=3, rendered=3

pi_8^5:  typed=3, rendered=3

pi_10^4: typed=2, rendered=2

pi_12^5: typed=2, rendered=2

pi_15^8: typed=1, rendered=1

pi_16^9: typed=3, rendered=3

```



したがって、複数回出現した共通 sentence は単一 reason の renderer duplication ではない。

異なる typed reason instance が同一 generic prose へ写された結果である。



final contract:



$$

\#\{\text{typed reasons rendering to }s\}

=

\#\{\text{rendered occurrences of }s\}.

$$



Repair R2 は production renderer を変更せず、この instance-level contract を test した。



focused:



```text

RC4-5:

9 passed in 5.65s



nine-failure repair set:

17 passed in 9.03s

```



## Phase 148 exactness compatibility



Phase 150 final regression で検出された Phase 148 関連 historical failures は、

semantic exactness evidence の消失ではなかった。



proof provenance 上の typed exactness statement は維持されている一方、現行 generic Narrative は

旧 literal exactness phrase を必須としない。



したがって historical display expectation を現行 presentation contract に合わせた。

production proof provenance は変更していない。



## renderer-route provenance boundary



Phase 150 では一部代表群の generic route 移行が進んだが、全群が同一 route になったわけではない。



この coexistence 自体が群間の Narrative 差を作るため、以後は group-by-group migration を

継続しない。



Phase 151 では public route を変更せず、対象 population 全体を同一 generic route へ通して

baseline を取得する。



```text

forced generic audit

!= public route change



generic comparison

!= proof provenance change



route unification planning

!= dedicated renderer deletion

```



## final verification record



Phase 150 final full regression:



```text

Python 3.10.3

pytest 9.1.1

branch: develop



10478 passed in 2505.44s (0:41:45)

pytest exit code: 0

wall-clock elapsed: 00:41:56.919

```



したがって Phase 150 closure 時点で canonical repository test population は全PASSである。



## next-phase provenance boundary



Phase 151 は `All-Group Generic Baseline`。



新しい theorem fact、proof edge、proof search、public route switch を追加せず、同一 generic

presentation route による whole-population observation を行う。



Phase 152 でその結果を defect category に分類し、Phase 153 以降で1カテゴリずつ最小一般規則を

実装する。



---



<!-- PHASE153_CLOSURE -->

# Phase 153 Reference selection / granularity provenance record



Phase 153 は数学的 theorem fact を追加した Phase ではない。



対象は既存 `ProofStep` provenance から Narrative に提示する external Reference の選択、

粒度、再利用、表示境界である。



## provenance ground truth



引き続き ground truth は



```text

ProofStep.conclusion

ProofStep.premises

ProofStep.inference_rule

existing recursive provenance

LiteratureReference

```



である。



Phase 153 の Reference layer は、これらから表示に必要な外部結果を選ぶ presentation rule である。



```text

Reference selection

!= theorem selection



Reference granularity

!= theorem decomposition



Reference reuse

!= premise deletion



Reference filtering

!= provenance deletion

```



## root Reference boundary



current `presentation.root_step` の literature citation は、その証明自身の provenance であり、

external supporting Reference ではない。



したがって:



```text

root LiteratureReference

→ provenance として保持

→ external Reference section から除外

```



この boundary は legacy / generic / specialized route に共通である。



## locator identity



同じ文献箇所が label 違いで保持される場合の identity は次とする。



```text

both references have locator

→ compare locator



otherwise

→ compare full LiteratureReference

```



この rule により `(5.2)` など同じ locator の root citation が label 差によって

external Reference に漏れることを防ぐ。



## used Reference provenance



marker-bearing route:



```text

rendered body [Rk]

→ used Reference set

→ filter

→ contiguous renumbering

```



generic no-marker route:



```text

displayed argument/local-body/contribution steps

→ used step ids

→ structural Reference attribution

```



したがって explicit marker の有無は provenance の有無を意味しない。



## Reference reuse provenance



Reference statement として exact step が表示済みなら、その step の既存 premises を本文で

再展開しなくても、`[Rk]` 利用として proof boundary を示せる。



```text

Reference boundary reuse

→ display compression



existing ProofStep ancestry

→ preserved

```



## aggregate granularity record



aggregate statement に複数の group relation / generator component が含まれる場合、

consumer と構造的に対応する一意 component を Reference statement として選択できる。



これは aggregate theorem の数学的意味を変更するものではない。



```text

aggregate theorem provenance

→ preserved



Narrative Reference statement

→ consumer-relevant component

```



## n=2 six-group ancestry record



監査対象:



$$

\pi_4^2,\quad

\pi_5^2,\quad

\pi_6^2,\quad

\pi_7^2,\quad

\pi_8^2,\quad

\pi_9^2.

$$



root 自身ではなく、実際に利用する premise / ancestry から external Reference を選ぶ

一般 rule を確認した。



## final 112-group provenance audit



対象:



$$

n=2,\ldots,15,

\qquad

k=0,\ldots,7.

$$



結果:



```text

scanned groups: 112

render errors: 0

groups with Reference section: 93

marker-bearing groups: 90

generic/reference-only groups: 3

Reference headers: 147

body Reference markers: 146

maximum References in one group: 6

groups at maximum: pi_6^3

violations: 0

```



Reference invariant:



```text

Reference numbers contiguous

root citation not external

body marker points to an existing Reference

marker-bearing body has no unused displayed Reference

```



すべて PASS。



## regression evidence boundary



Phase 153 closure verification:



```text

30 passed in 7.97s

```



full canonical historical suite は 10,554 tests を収集したが、古い presentation expectation が

複数残っていることを確認し、今回は全完走を completion evidence にしなかった。



確認済みの stale Phase 132 Narrative expectation については test-only repair を行い、



```text

22 passed in 6.28s

```



を確認した。



repository-wide all-pass は観測していないため記録しない。



## next provenance boundary



Phase 154 は Reference selection ではなく proof-prose generation を扱う。



```text

stored proof provenance

→ unchanged



Reference selection / granularity

→ Phase 153 で確定



prose realization / connection

→ Phase 154

```



Test Suite Consolidation は別 maintenance backlog とする。



<!-- PHASE154_DOCUMENTATION_CLOSURE -->

# Phase 154 Proof prose generation provenance record



Phase 154 は新しい Toda theorem fact や proof edge を追加する Phase ではない。



対象は stored proof provenance から public Narrative prose を生成する presentation layer である。



## provenance ground truth



引き続き ground truth は:



```text

ProofStep.conclusion

ProofStep.premises

ProofStep.inference_rule

existing recursive provenance

LiteratureReference

```



である。



Phase 154 で変更したのは、



```text

semantic prose realization

transition composition

reason sentence visibility

Reference-to-consumer connection

punctuation

```



であり、



```text

proof graph

theorem facts

proof-search semantics

Reference selection provenance

```



は保持した。



## internal-fallback provenance boundary



semantic fact が proof graph 上に存在していても、public prose が inference-rule name や

statement type-name を露出する必要はない。



```text

stored ProofStep

→ semantic renderer

→ human-readable public fact

```



内部 fallback の非表示は provenance deletion ではない。



## final-reason deduplication provenance



複数の typed reason instance が同一 `FINAL_RESULT_DERIVATION` sentence を生成する場合:



```text

typed reason instances

→ preserved



public duplicate final sentence

→ one visible occurrence

```



したがって Phase 150 時点の



```text

typed reason multiplicity

= visible sentence multiplicity

```



は Phase 154-R4 で public presentation contract として更新された。



## Reference linkage provenance



Reference-to-body linkage は Reference source step と consumer step の既存 Proof graph relation を

利用する。



```text

Reference source

→ existing graph ancestry

→ unique visible non-root consumer

→ [Rk]より, consumer fact.

```



一意 consumer が安全に決められない場合:



```text

[Rk]を用いる.

```



を維持する。



これは Phase 153 の Reference selection / granularity を変更しない。



## punctuation provenance boundary



Narrative prose punctuation:



```text

comma  = ", "

period = "."

```



数学的 TeX、literature title、group-expression 内部 punctuation は対象外である。



5代表群修正後、112-group depth-2 public Narrative closure audit で:



```text

japanese comma violations: 0

japanese period violations: 0

groups with ascii comma prose: 112

groups with ascii period prose: 112

```



を確認した。



## closure audit record



Phase 154 focused regression:



```text

44 passed

```



ordering / reason boundary:



```text

57 passed

```



112-group final closure:



```text

scanned groups: 112

rendered groups: 112

exceptions: 0

violations: 0



transition_repetition: 0

semantic_duplication: 0

internal_fallback_leakage: 0

english_prose: 0

reference_linkage: 0

ordering: 0

punctuation: 0

```



Reference coverage:



```text

groups with Reference section: 93

groups with body Reference markers: 89

```



## dedicated renderer audit provenance



$\pi_8^5$ と $\pi_{15}^8$ の ordering violation は production fact ではなく audit false positive

だった。



substring:



```text

## 証明

```



が



```text

## 証明対象

```



へ一致したことが原因である。



exact heading-line audit により:



```text

## 証明対象

<

## 使用する結果

<

## 証明

```



を両群で確認した。



production renderer は変更していない。



## regression evidence boundary



documentation closure 時点では repository-wide full regression を実行していない。



したがって completion evidence は:



```text

Phase 154 focused regression PASS

Phase 149 / 150 boundary regression PASS

112-group closure invariant PASS

punctuation closure invariant PASS

```



であり、



```text

repository-wide all-pass

```



はまだ claim しない。



Phase 154 final full regression を次の Phase-final step とする。



<!-- PHASE155_TEST_PROVENANCE_START -->

# Phase 155 test-suite provenance record



Phase155 は数学的 proof provenance を変更していない。



最終 collection:



```text

10384 total

10382 routine

2 audit-only

```



completion evidence:



```text

routine sharded regression PASS

+

explicit closure audit 2/2 PASS

```



Phase144 completion/source-shape audit は historical implementation shape を current failure と誤認するため closure boundary から削除した。



Phase153 exact selected-statement/body duplicate audit は 117件を観測した。



```text

117 observations

→ Phase156 audit input

!= Phase155 production defect

```



Phase97 closure audit は `goal_source` を常に要求しない。



```text

direct result

→ goal_source=None を許容



aggregate result

→ goal_source identity / repository metadata を保持

```



次の provenance boundary:



```text

Phase153: Reference selection / granularity

Phase154: proof prose generation

Phase155: test verification boundary

Phase156: Reference statement necessity / minimal display

```

<!-- PHASE155_TEST_PROVENANCE_END -->



<!-- PHASE158_DOCUMENTATION_CLOSURE -->

# Phase 158 public Narrative contract provenance record



Phase 158 は新しい Toda theorem fact を追加することを主目的とした Phase ではない。



対象は existing proof provenance を public Narrative として表示する際の route、shell、equation linkage、derivation ordering の統一である。



## provenance ground truth



Phase 158 後も数学的 ground truth は引き続き:



```text

ProofStep.conclusion

ProofStep.premises

ProofStep.inference_rule

existing recursive provenance

LiteratureReference

```



である。



Phase 158 の public contract はこれらを表示する presentation policy であり、



```text

public route unification

!= theorem unification



shell normalization

!= proof rewrite



equation numbering

!= mathematical inference



Narrative ordering

!= premise-edge mutation

```



である。



## public shell provenance boundary



depth 2 以上では route に依存せず:



```text

# Group proof narrative

## 証明対象

## 使用する結果

---

## 証明

□

```



を public shell とする。



`## 使用する結果` の導入文を削除しても `LiteratureReference`、Reference entry、statement、番号、consumer relation は保持される。



## single generic route provenance



`max_depth >= 2` の public Narrative は generic multi-argument / contribution route を利用する。



```text

presentation

→ semantic closure

→ semantic sidecar

→ blocks

→ arguments

→ contributions

→ public Narrative

```



これは existing proof graph を別の graph に置換するものではない。



旧 dedicated helper がコード上に残っていても、full public depth-2 route の数学的根拠は同じ stored provenance から取得する。



## equation linkage provenance



equation number は visible proof fact の identity ではなく、現在の Narrative 内で後続 derivation が参照するための local display label である。



したがって:



```text

visible source + later reference

→ \tag{N}



transition target であるだけ

→ tag 不要



terminal conclusion

→ later reference がなければ tag 不要

```



proof-item numbering は別 presentation structure であり、equation tag identity と混同しない。



## ordering provenance



$\pi_7^4$ と $\pi_{15}^8$ の診断では、



```text

proof graph ordering

semantic block ordering

Narrative Argument ordering

```



は成立していた。



public output だけが root conclusion を早く表示する route を通っていたため、structured root Argument の存在を generic ordering route の条件とした。



したがって ordering repair は、



```text

existing dependency order

→ public output へ忠実に反映

```



したもので、新しい dependency を追加していない。



## R5-6 closure record



initial focused closure:



```text

34 passed

11 failed

```



failure classification:



```text

stale Phase 157 QED expectation

production equation-numbering defect

stale Phase 150 prose / dedicated-route expectations

```



production repair は equation-numbering function のみに限定した。



terminal / unreferenced transition target を numbering set へ追加しないことで、



```text

generated equation tags

=

equations actually referenced later

```



という current contract を回復した。



最終 verification:



```text

direct repaired-contract:

32 passed in 16.16s



R5 focused closure:

45 passed in 20.24s



git diff --check:

PASS

```



repository-wide pytest は実行していないため、Phase 158 について repository-wide all-pass は provenance record として claim しない。



## next provenance pressure



Phase 159 は presentation route ではなく mathematical proof coverage を扱う。



開始点:



$$

\pi_3^2

$$



すなわち



$$

k=1,\quad n=2.

$$



以後 $n$ を増やしながら existing proof provenance の不足を調べる。



不足する規則が見つかった場合のみ、群固有の special case ではなく、既存文献事実と proof structure に基づく再利用可能な一般規則を追加する。



stable range では Freudenthal suspension theorem による同型移送を利用できる境界を必要に応じて導入する。





<!-- PHASE159_DOCUMENTATION_CLOSURE -->

# Phase 159 stem-1 proof record



Phase 159 の数学的 proof coverage は $k=1$ から開始した。



## $\pi_3^2$



対象は



$$

\pi_3^2=\mathbb Z\{\eta_2\}.

$$



public proof の監査では、既存 proof provenance に従った依存順序、definition premise の配置、map-property の提示、Reference の一般形、式番号と proof-item 番号の区別を確認した。



Reference の literature statement は general form のまま保持し、$\pi_3^2$ 固有の代入・特殊化は proof body に置く。



## $\pi_4^3$



対象は



$$

\pi_4^3=\mathbb Z/2\{\eta_3\}.

$$



この群は $k=1$ に対して stable range の入口



$$

n=k+2=3

$$



に位置する。Phase 159 では $k=1$ の stable suspension proof を監査し、Toda (4.5) の一般形を Reference として用い、proof body で target へ特殊化する境界を確認した。



## generic stable transport への記録



一般の target



$$

\pi_{n+k}^{n}

$$



について stable range を



$$

n\ge k+2

$$



とする。canonical stable base は



$$

\pi_{2k+2}^{k+2}

$$



であり、stable target への群構造の移送は



$$

E^{n-k-2}:

\pi_{2k+2}^{k+2}

\overset{\cong}{\longrightarrow}

\pi_{n+k}^{n}

$$



で表す。



この記録は次 Phase の設計入力であり、Phase 159 において全 stem の transport proof が production 実装済みであることを意味しない。



## provenance boundary



```text

general literature Reference

!= target-specific specialization



semantic identity

!= rendered prose equality



generic group transport

!= family-specific generator normalization



Phase 159 design closure

!= all-stem stable implementation

```



Phase 159 documentation closure では repository-wide full pytest を実行していないため、新しい全体回帰 PASS は記録しない。





<!-- PHASE160_DOCUMENTATION_CLOSURE -->

# Phase 160 generic stable transport proof record



Phase 160 は stable target の theorem provenance を新しい独立 root へ置換した Phase ではない。



既存の canonical-base proof と Toda (4.5) の isomorphism provenance を、共通 transport layer で接続した。



## stable target identity



対象:



$$

\pi_{n+k}^{n}.

$$



stable condition:



$$

n\ge k+2.

$$



canonical base:



$$

\pi_{2k+2}^{k+2}.

$$



transport:



$$

E^{n-k-2}:

\pi_{2k+2}^{k+2}

\overset{\cong}{\longrightarrow}

\pi_{n+k}^{n}.

$$



この3要素は rendered prose から推測せず、structural target / scalar expression / `ProofStep` から扱う。



## finite-cyclic transport provenance



canonical-base relation



$$

\pi_{2k+2}^{k+2}

=

\mathbb Z/r\{x\}

$$



と Toda (4.5) isomorphism から、generic transport は



$$

\pi_{n+k}^{n}

=

\mathbb Z/r\{E^{n-k-2}x\}

$$



を構成する。



ここで order $r$ は保持する。



```text

generic transport

!= generator-family identity

```



したがって $E^r x=\eta_n,\nu_n,\sigma_n$ などの family identity は別 provenance step とする。



## zero-group transport provenance



canonical base が



$$

\pi_{2k+2}^{k+2}=0

$$



なら、Toda (4.5) isomorphism を介して target zero を導出する。



```text

TodaPrimaryGroupZeroStatement

→ generic zero transport

→ TodaPrimaryGroupZeroStatement

```



zero を `FiniteCyclicGroup(order=1)` へ読み替えない。



## stem 1 provenance



canonical base:



$$

\pi_4^3=\mathbb Z/2\{\eta_3\}.

$$



stable result:



$$

\pi_{n+1}^{n}

=

\mathbb Z/2\{\eta_n\}.

$$



group transport と eta-family generator identity は分離する。



## stem 2 provenance



canonical base:



$$

\pi_6^4

=

\mathbb Z/2\{\eta_4^2\}.

$$



stable result:



$$

\pi_{n+2}^{n}

=

\mathbb Z/2\{\eta_n^2\}.

$$



internal generator は consecutive eta composition として保持できる。



public notation:



$$

\eta_n\eta_{n+1}

\longmapsto

\eta_n^2.

$$



## stem 3 provenance



canonical base:



$$

\pi_8^5

=

\mathbb Z/8\{\nu_5\}.

$$



generic transport 後:



$$

\mathbb Z/8\{E^{n-5}\nu_5\}.

$$



existing nu-family bridge により:



$$

E^{n-5}\nu_5=\nu_n.

$$



したがって



$$

\pi_{n+3}^{n}

=

\mathbb Z/8\{\nu_n\}.

$$



## stem 4 provenance



canonical base:



$$

\pi_{10}^6=0.

$$



generic zero transport により



$$

\pi_{n+4}^{n}=0.

$$



## stem 5 provenance



canonical base:



$$

\pi_{12}^7=0.

$$



stem 4 と同じ generic zero transport により



$$

\pi_{n+5}^{n}=0.

$$



## stem 6 provenance



canonical base:



$$

\pi_{14}^8

=

\mathbb Z/2\{\nu_8^2\}.

$$



generic group transport:



$$

\pi_{n+6}^{n}

=

\mathbb Z/2

\{E^{n-8}\nu_8^2\}.

$$



generator normalization:



$$

E^{n-8}\nu_8^2

=

\nu_n^2.

$$



最終 result:



$$

\pi_{n+6}^{n}

=

\mathbb Z/2\{\nu_n^2\}.

$$



public group notation では



$$

\nu_n\nu_{n+3}

\longmapsto

\nu_n^2

$$



を用いるが、internal `Composition` は変更しない。



## stem 7 provenance



canonical base:



$$

\pi_{16}^9

=

\mathbb Z/16\{\sigma_9\}.

$$



generic transport:



$$

\mathbb Z/16

\{E^{n-9}\sigma_9\}.

$$



sigma-family normalization:



$$

E^{n-9}\sigma_9=\sigma_n.

$$



したがって



$$

\pi_{n+7}^{n}

=

\mathbb Z/16\{\sigma_n\}.

$$



## public Narrative provenance boundary



stable Narrative の visible Reference は、



```text

[R1] Toda (4.5) general form

[R2] canonical base literature result

```



を基本とする。



target-specific substitution は proof body に置く。



```text

general Reference

!= specialized proof line



canonical base theorem

!= newly invented stable theorem root

```



canonical base 自身では stable transport Narrative を起動しない。



## public canonicalization provenance boundary



Group query Result / Group proof Conclusion / Narrative の generator notation は整合させる。



ただし canonicalization は presentation layer だけに適用する。



```text

eta_n eta_(n+1) -> eta_n^2

nu_n nu_(n+3)   -> nu_n^2

```



これは



```text

Composition object rewrite

ProofStep rewrite

theorem fact rewrite

```



ではない。



## verification record



Phase 160 の代表 focused evidence:



```text

R7 repair:

18 passed



R8 repair2:

37 passed



R9:

19 passed



R10 repair1:

117 passed in 23.92s

```



R11 は利用者指定により pytest を実行していない。



Web manual verification:



$$

\pi_{15}^{13}

\cong

\mathbb Z/2\{\eta_{13}^{2}\},

$$



$$

\pi_{19}^{13}

\cong

\mathbb Z/2\{\nu_{13}^{2}\}.

$$



両例で Result / Conclusion / Narrative の canonical notation が一致した。



repository-wide full pytest は Phase 160 closure では実行していないため、repository-wide all-pass は claim しない。



## next proof boundary



stable range の common transport infrastructure は Phase 160 で確立した。



次 Phase は unstable range



$$

n<k+2

$$



へ戻り、existing proof provenance を低次から順に監査する。



```text

stable group

→ Phase 160 transport を再利用



unstable group

→ existing EHP / literature proof を詳細に監査

```



不足する theorem fact / proof step が実際に現れた場合のみ、最小の再利用可能規則を追加する。



## Phase 161 — $E:\pi_4^2\to\pi_5^3$ の Backward-Driven 証明記録



対象の同型目標：



$$

E:\pi_4^2\xrightarrow{\cong}\pi_5^3.

$$



R2–R3 で構築した逆向き目標構造は、以下の推論依存を保持する。



$$

E\text{ 同型}\Longleftarrow (E\text{ 単射},\ E\text{ 全射}),

$$

$$

E\text{ 単射}\Longleftarrow(\Delta_6=0,\ \text{EHP 完全性}),

$$

$$

\Delta_6=0\Longleftarrow(H_6\text{ 全射},\ \text{EHP 完全性}),

$$

$$

E\text{ 全射}\Longleftarrow(H_5=0,\ \text{EHP 完全性}),

$$

$$

H_5=0\Longleftarrow(\Delta_5\text{ 単射},\ \text{EHP 完全性}).

$$



ここで $H_6:\pi_6^3\to\pi_6^5$、$\Delta_5:\pi_5^5\to\pi_3^2$、$H_5:\pi_5^3\to\pi_5^5$、$\Delta_6:\pi_6^5\to\pi_4^2$ である。



末端の文献依存は $H(\nu')=\eta_5$ および Proposition 5.1 を介する群構造・$\Delta(\iota_5)=\pm2\eta_2$ の情報を含む。既存の `TodaProp51FiniteDimensionalStatement` と `Relation` を照合し、出典の異なる事実を文章上で混同しない。



R5 は Phase 59 の完成済み最終同型 step の流用ではなく、7つの既存規則を再適用して新しい推論付き step を構築する。R6 は祖先の未検証を制限として検出し、R7 は承認済み `GIVEN` を葉として推論祖先を検証する入口を追加した。`GIVEN` の承認は出典の数学的正しさの自動証明を意味しない。



証明表示の公開接続は未実施であり、上記は生成された目標・推論依存の記録であって、public Narrative の完成出力ではない。



局所検証記録：R2 3 PASS、R2–R3 7 PASS、R2–R4 11 PASS、R2–R5 17 PASS、R6 4 PASS、R7+R6 10 PASS。利用者の明示指示により Phase 161 で全体 pytest は実行しない。



<!-- PHASE162_CLOSURE_20261010 -->



## Phase 162 — $\pi_5^3$ 証明木の未解決境界（2026-10-10）



対象目標：



$$

\pi_5^3=\mathbb Z/2\{\eta_3^2\},\qquad E:\pi_4^2\xrightarrow{\cong}\pi_5^3.

$$



Phase 161 の7規則再構築は、独立に用意された文献由来・完全性由来の葉を要求する限定的な証明構築であり、任意の出典を独立発見するものではない。Phase 162 の `phase162_pi5_3_backward_selection.py` は具体的群構造目標への規則選択を実装するが、一般的な証明発見の完成を意味しない。



主要未解決事項：



- 既存の `ProofStep` ancestry 由来の枝と、新たに必要な部分目標から構築された枝とを区別して記録する。

- 固定された `(5.3)` を Reference として引用した後、そこへ至る Lemma 5.2 等の proof-internal steps を独立の本文根拠として無条件に追加しない。

- Toda 本文の命題掲載順、同一命題内の主張順、各主張が証明済みとなる時点を確認し、証明目標より後にしか得られない結果の参照と自己引用を防ぐ。

- fixed statement と proof-internal fact の分離、循環依存検出、外部葉の provenance は Renderer ではなく proof construction / premise selection に属する。



命題の実際の掲載位置はこの記録から推測しない。`TodaFixedStatementComponent.order` は表示・成分上の順番であり、利用可能な先行証拠であることの証明にはならない。



**記録の性格**：Phase 162 の未解決事項・Phase 163 への引き継ぎであり、上記目標の完全な一般自動証明を認定する記録ではない。2026-10-10 の文書更新で pytest は実行していない。過去の proof records は追記方針で保持した。



## 2026-10-13 — Phase 164 統一基盤監査記録（数学的認証の更新なし）



### 記録対象



この追記は数学的な新定理や新証明の証明済み登録ではなく、ProofStep 生成と共通 Renderer の接続状態を記録する。



- R8-R7: 監査対象の未移行直接生成呼び出し0件。`proof.py` の中核10箇所は依存関係上の内部生成・推論委譲として区別する。残存 `replace()` 65件は対象型に従って分類し、汎用 dataclass 分岐に ProofStep の専用 Factory を設けた。限定 pytest 77 PASS。

- R9-R2: $\pi_5^3$（depth 2）で、共通 Web Narrative の EHP 完全列は1本、重複する部分完全列0件、接続句重複なし。限定 pytest 17 PASS。表示正規化による証明木の変更なし。



### 数学的に継続確認する事項



$\pi_5^3$ の既存証明は $E:\pi_4^2\to\pi_5^3$ の同型を用いる。生成元輸送として $E(\eta_2^2)=\eta_3^2$ が適切に根拠づけられ文章化されているかは、後続 Phase で証明木・既存推論・原典に即して確認する。この Phase の文書更新だけで数学的に認証したとは扱わない。



既存の GIVEN / INFERENCE の文献上の利用資格、証明元、命題内主張順、後続命題の参照可否は以前の検証状態を維持する。display-only projection を新しい導出として使用しない。



**試験記録:** ユーザー指定により Phase 164 終了時の全体 pytest は実施しない。文書更新時にも pytest は実施しない。限定 PASS の実績と全体回帰保証を混同しない。

<!-- PHASE165_FINAL_CLOSURE_20261019 -->

## 2026-10-19 — Phase 165 終了時の証明基盤検証記録

**記録の種類：** 実装・テスト上の境界確認。新しい Toda の数学的命題に対する Proof（証明）登録ではない。

- 旧証明方式に依存するコードとテストをバックアップして整理した。過去のテストを退避した事実は、そのテスト対象の定理が再証明されたことを意味しない。
- Goal-only Backward Search では、目標・引用命題識別子・規則の構成が足りないと `GoalSearchIncompleteError` として停止する。この fail-closed 状態を数学的証明の成立と混同しない。
- `Proposition 5.1` の高次 $\eta$ 群構造に対する `range_text` の現行期待値は `n >= 3`。Reference フィルターは個別成分未特定の集約命題を無条件で採用しない。
- 全体テストの最終実績は **3525 PASS、FAIL 0、ERROR 0**（2026-10-19）。これは現行のテスト範囲の結果である。

**引継ぎ事項：** $\pi_3^2$、$\pi_4^3$、$\pi_5^3$ の証明を、統一命題台帳・共通規則・出典資格から独立に生成し、生成元輸送および Web Narrative まで確認する必要がある。今回の終了記録はそれらの数学的認証を付与しない。過去の証明記録は消去・上書きせず維持する。


<!-- PHASE166_HANDOFF_20261021 -->
## 2026-10-21 — Phase 166 証明対象・公開 Narrative 監査記録

**記録区分：** 証明インフラと表示の実測。新規数学的定理の Proof（証明）登録ではない。

### $\pi_4^3$

公開 Web では `generic-complete-proof` と表示され、次の EHP 完全列と第一同型定理による標準的な結論が提示された。

$$
\pi_5^5\xrightarrow{\Delta}\pi_3^2\xrightarrow{E}\pi_4^3\xrightarrow{H}\pi_4^5,
$$

$$
\pi_3^2=\mathbb Z\{\eta_2\},\quad
\Delta(\iota_5)=\pm2\eta_2,\quad
\pi_4^5=0,
$$

$$
\ker E=\mathbb Z\{2\eta_2\},\qquad
\pi_4^3\cong\pi_3^2/\ker E
=\mathbb Z/2\{\eta_3\}.
$$

数学的な主要導出の表示は確認できるが、内部規則名 `infinite cyclic quotient structure` の残存、$\eta_3=E\eta_2$ / $E(\eta_2)=\eta_3$ の重複、$\pi_3^2$ の引用帰属、$\pi_4^5=0$ の根拠説明の不足がある。`generic-complete-proof` を文章品質完成の保証とみなさない。

### $\pi_5^3$

R3-AU-12 の公開 Web view 監査で Goal $\pi_5^3=\mathbb Z/2\{\eta_3^2\}$ の LaTeX 表示は成功したが、`generic-partial-proof`、`partial_result=true`、導出済み ProofStep 0件だった。限定 pytest は3 PASS。**この時点で証明の完成を認定しない。**

### 留保

Phase 166 の全体 pytest は成功していない。適用用スクリプトの誤収集、バックアップの構文問題、Windows コマンド長上限、消失した旧テスト helper の参照が観測された。個別限定テストの PASS と全体保証を混同しない。Phase 167 の修正では原典・登録済み Reference と現行 ProofStep を照合し、実際の推論のない表示だけを証明済みとしない。

<!-- PHASE167_CLOSURE_20261022 -->
## 2026-10-22 — Phase 167 1-stem 証明生成・Reference 表示検証

**記録区分：** 既存文献と ProofStep に基づく証明生成・表示の検証であり、新しい数学的定理の発見を主張するものではない。

公開 1-stem について $n=2,\ldots,31$ の30群で完成証明が表示され、監査指摘0件だった。

$\pi_4^3$ の代表例では、Toda (5.1) を次の一般命題として Reference に掲載する。

$$
\pi_i^n=0\quad(i<n),\qquad \pi_n^n=\mathbb Z\{\iota_n\}\quad(n\ge1).
$$

証明本文では既存の特殊化 ProofStep の依存関係に従い、同じ `[R1]` から以下を得る。

$$
\pi_5^5=\mathbb Z\{\iota_5\},\qquad \pi_4^5=0.
$$

EHP 完全列（Proposition 4.2）は Reference に重複掲示せず、証明本文に1本表示する。Proposition 5.1 の $\Delta(\iota_5)=\pm2\eta_2$ と $\pi_3^2=\mathbb Z\{\eta_2\}$ を用い、核と全射性から $\pi_4^3=\mathbb Z/2\{\eta_3\}$ の表示を確認した。

$n\ge4$ の 1-stem は、Toda (4.5) による安定輸送と $\pi_4^3$ の群構造の利用を公開表示で確認した。すべての一般命題について数学的な正しさを個別に再証明したという意味ではない。

**回帰結果：** 2026-10-22、現行 `tests` の指定範囲に対する pytest は 3543 PASS、FAIL 0、ERROR 0。削除済み旧 helper に依存する旧テスト2ファイルは明示除外。Phase 168 では未完成の 2-stem（最初の対象 $\pi_5^3$）を扱い、この完了実績に混同しない。

<!-- PHASE168_FINAL_CLOSURE_20261025 -->

## 2026-10-25 — Phase 168 公開3群の証明・Reference 記録

**記録種別：** 採用済み ProofStep と固定文献の由来を持つ公開 Narrative の検証記録。数学の新定理の独立発見、任意の登録命題の完全形式認証、あるいは2-stem 全群の証明完成を主張しない。

### $\pi_3^2=\mathbb Z\{\eta_2\}$

- INFERENCE 13、GIVEN 5、計18 ProofStep。
- 使用した基本事実は Toda (5.1)、Proposition 4.2、suspension identity（懸垂の恒等式）、Proposition 5.1 の $H(\eta_2)=\iota_3$。
- EHP 完全性による $H$ の単射・全射を説明し、$H(\eta_2)=\iota_3$ と $\pi_3^3=\mathbb Z\{\iota_3\}$ から結論を得る。
- 本文・Reference・Citation は `phase168_r3_41p12_publication_boundary_audit/baselines/pi3_2.md` と全文一致。

### $\pi_4^3=\mathbb Z/2\{\eta_3\}$

- INFERENCE 19、GIVEN 6、計25 ProofStep。
- EHP 完全列：

$$
\pi_5^5\xrightarrow{\Delta}\pi_3^2\xrightarrow{E}\pi_4^3\xrightarrow{H}\pi_4^5.
$$

- Toda (5.1) の一般命題と Proposition 5.1 で登録済みの $\pi_3^2=\mathbb Z\{\eta_2\}$、$\Delta(\iota_5)=\pm 2\eta_2$、および $\pi_4^5=0$ を用いる。核の決定と $E$ の全射性から第一同型定理を適用する。
- 本文・Reference・Citation は `phase168_r3_41p12_publication_boundary_audit/baselines/pi4_3.md` と全文一致。

### $\pi_5^4=\mathbb Z/2\{\eta_4\}$

- INFERENCE 7、GIVEN 3、計10 ProofStep。
- Proposition 5.1 に登録された $\pi_4^3=\mathbb Z/2\{\eta_3\}$ の**群構造**を使用する。その完成証明を再帰的に再生しない。
- Toda (4.5) の $(n,m,k)=(3,4,1)$ の場合：

$$
E:\pi_4^3\xrightarrow{\cong}\pi_5^4.
$$

- Chapter V の $\eta$ 系列の定義により $E(\eta_3)=\eta_4$ を使用し、$\pi_5^4=\mathbb Z/2\{\eta_4\}$ を得る。
- 本文・Reference・Citation は `phase168_r3_41p12_publication_boundary_audit/baselines/pi5_4.md` と全文一致。

### 文献順・証明の信頼境界

3群で GIVEN は5 / 6 / 3件、合計14件。監査ではすべて先行掲載命題として判定された（`UNVERIFIABLE=0`、`NOT_PRIOR=0`）。固定基準の全文一致に加え、Reference の本文と Citation 番号も一致した。

R3-41P17 の Origin Observation は Factory 出力・採用ステップの記録だが、R3-41P18 は自己申告による偽造や探索間の混在等を実証した。そのため **Observation だけを Proof の認証として使用しない**。R3-41P19 の標準 Web 経路は完全証明の対象群と結論の整合性も点検する。なお文献固定命題そのものの真偽や任意の利用者定義規則を独立に数学的認証する仕組みではない。

最終実行報告：限定 pytest **86 PASS**、現行 `tests/` と Phase 168 関連回帰 **3546 PASS、0 FAIL、0 ERROR**。歴史的退避テストは含めない。未完成・未監査の2-stem 群にこの認定を拡張しない。

<!-- PHASE169_R10ET_DOCUMENT_CLOSEOUT_20261028 -->

## 2026-10-28 — Phase 169 R10ET 共通 Definition・Reference の証明監査記録

**記録区分：** 既存 Toda 命題・群構造 DB・型付き Proof Tree に対する本番探索と表示の回帰監査。新たな数学的定理の発見・原典命題の独立した形式証明・任意次元の完全自動証明を主張しない。

### Definition と独立した証明祖先

R5D の本番探索では、安定範囲の厳密な型付き `GeneratorImage`（生成元像）に該当する場合だけ、共通 Definition の正規 `INFERENCE` を優先する。これは対象の生成元像を与える既存の規則であり、前段の群構造や同型の根拠を省略できることを意味しない。DB prior（既出の群構造）と Toda `(4.5)`（安定懸垂同型）は、使用される場合にそれぞれ独立した引用付き `GIVEN` の根拠として必要である。旧個別 Definition が登録済みであることは、実際の完成証明がそれを引用したことを意味しない。

### $\pi_{10}^{8}$ の使用引用と未使用引用

R6B で確認した当初の証明木は `COMPLETE`、Trust PASS、共通 Definition に該当する生成元像4件をすべて正規 `INFERENCE` で実装（`ELIGIBLE=4`、`CANONICAL=4`、残存依存0）。ただし検索結果の9 `ProofStep` のうち、`sphere.csv` の `(n=7,k=2)` に由来する DB prior は結論の祖先ではなかったため、完成証明 Reference [R1] と本文への掲示は不適切だった。

R6C では Proof Tree 全9ステップを保持したまま、root から到達できる8ステップだけを完成証明の本文・Reference の対象にした。実際の結論を支持する引用は `sphere.csv` の `(n=4,k=2)` の DB prior と Toda `(4.5)` の2件であり、順に [R1]・[R2] として表示する。**表示対象を絞ったことは、証明の前提や推論を削除したことではない。** Partial（未完成）証明の観測経路は従来のまま保持する。

### 対象群と検証結果

R6 の必須16ケースは $\pi_{69}^{43}$、$\pi_{56}^{30}$、$\pi_{41}^{30}$、$\pi_{44}^{30}$、$\pi_{46}^{30}$、$\pi_{39}^{30}$、$\pi_{3}^{2}$、$\pi_{4}^{3}$、$\pi_{5}^{4}$、$\pi_{4}^{2}$、$\pi_{5}^{3}$、$\pi_{6}^{4}$、$\pi_{28}^{22}$、$\pi_{32}^{22}$、$\pi_{23}^{15}$、$\pi_{33}^{24}$。追加3ケースは $\pi_{10}^{8}$、$\pi_{22}^{13}$、$\pi_{24}^{15}$。R6D で19件すべて `CHECK=PASS`、Trust PASS、共通 Definition 適用可能な個別 Definition への残存依存0件と判定した。

R6D の実行結果は `R10ET_R6_REQUIRED_PASS=True`、`R10ET_R6_PROBES_PASS=True`、`R10ET_R6_AUDIT_ONLY_COMPLETE=PASS`、限定 pytest **24 PASS**、`R10ET_R6D_COMPLETE=PASS`。R6C の実装時には限定 pytest **43 PASS** と19件の追加監査 PASS を確認した。監査出力：`phase169_r10et_r6_residual_definition_dependency_audit/output/20261028_174644_215/audit.md`。Git index は変更されなかった。

**検証境界：** この有限集合の成功から全登録群・全 stem の完成証明や `HyoujiGen.csv` の全データの数学的正しさを演繹しない。新たな数学的命題は登録せず、Phase 169 全体の全体 pytest および正式終了認定は未実施とする。

<!-- PHASE169_FINAL_CLOSEOUT_20261028 -->

## 2026-10-28 — Phase 169 終了時の証明・引用整合性記録

Phase 169 の終了は、既存の文献根拠に基づく型付き Proof Tree、共通 Definition による生成元像の推論、安定輸送・直和群・複合生成元の表示、および Reference が実際に使用した祖先に限られることの検証結果である。新しい数学的定理の証明を追加した記録ではない。

R10ET R6D の必須16群と追加3群は **19/19 PASS**、Trust PASS、共通 Definition の適用可能範囲で旧個別 Definition への残存引用依存0件だった。$\pi_{10}^{8}$ は検索済み9 ProofStep を保持し、結論から到達可能な8ステップを完成証明に表示した。使用 Reference は `sphere.csv (n=4,k=2)` と Toda `(4.5)` であり、未使用の `sphere.csv (n=7,k=2)` を引用しない。部分証明表示は変更していない。

Phase 終了時の関連回帰 **67 PASS**、アクティブな `tests/` **3546 PASS**（いずれも終了コード0、FAIL 0、ERROR 0）、Git index 保全 PASS を記録した。既存の Phase 168 固定基準（$\pi_3^2$、$\pi_4^3$、$\pi_5^4$）と Trust Boundary を維持するテストを含む。ただし現行の全テストの成功が、登録されていない命題や未検証の全ホモトピー群の完成証明を意味するものではない。

**未認定領域：** 任意の $(n,k)$、すべての Toda 記述の数学的真理、任意の利用者定義推論、すべての DB 生成元関係。これらは必要な出典と型付き導出を次 Phase の監査で特定する。

<!-- PHASE170_FINAL_DOCUMENT_CLOSEOUT_20261029 -->

## 2026-10-29 — Phase 170：$n=2$ 登録済み33群の完成証明・出典記録

### 対象と検証方式

`data/sphere.csv` に登録された $n=2$、$1\le k\le33$ の33件（$\pi_{k+2}^{2}$）について、R3-R10R1 の独立 Worker を使い、型付き Backward Search と公開 Web の検証済み Narrative を毎件再生成した。**33/33 `COMPLETE_AND_WEB_VERIFIED`、`open_goals=0`、Web `generic-complete-proof`、`partial_result=False`、未完成0件**。過去の32件の監査結果を結合して得た数ではない。

### 代表的な新規完成対象：$\pi_{14}^{2}$

先行する登録済み群構造は次のとおり。

$$
\pi_{14}^{3}\cong
\mathbb Z/4\{\mu'\}
\oplus\mathbb Z/2\{\varepsilon_3\circ\nu_{11}\}
\oplus\mathbb Z/2\{\nu'\circ\varepsilon_6\}.
$$

目標の DB 表示は次のとおり。

$$
\pi_{14}^{2}\cong
\mathbb Z/4\{\eta_2\circ\mu'\}
\oplus\mathbb Z/2\{\eta_2\circ\nu'\circ\bar\nu_6\}
\oplus\mathbb Z/2\{\eta_2\circ\nu'\circ\varepsilon_6\}.
$$

Toda (5.2) の $\eta_2\circ-:\pi_{14}^{3}\xrightarrow{\cong}\pi_{14}^{2}$ は群の輸送を与えるが、それだけでは $\varepsilon_3\circ\nu_{11}$ と $\nu'\circ\bar\nu_6$ の表示の差を正当化できない。Toda (7.12) に記された

$$
\varepsilon_3\circ\nu_{11}=\nu'\circ\bar\nu_6
$$

を引用付きの型付き等式前提として別に採用し、先行群構造・Toda (5.2)・Toda (7.12) を用いる Proof Tree を完成した。R3-R9R2 では探索 `complete`、`open_goals=0`、`proven_steps=4`、Web 完成表示を確認し、元の限定テスト46件・追加12件が PASS した。

Toda (7.12) の根拠は `sources/toda/Toda_07_2.tex` の**採用済み転写**と `data/HyoujiGen.csv` の型付き生成元 ID との照合である。TeX 上の表記 `\ov{\nu}_6`、式番号の周辺構文、改行を一致させており、元の刊行版を独立に照合したとの主張はしない。与えられた命題の採録と、その命題から結論への型付き推論を区別する。

### 終了監査記録と認定範囲

33件 fresh audit：`%LOCALAPPDATA%/EHPProofTracerRecovery/phase170_r3_r10_n2_33_20261029_045006_272086/audit.json`。Phase 終了テスト：`%LOCALAPPDATA%/EHPProofTracerRecovery/phase170_r3_r11_active_closeout_20261029_051330_057437/closeout.json`。終了時の現行 `tests/` は **3546 PASS、0 FAIL、0 ERROR、34.94秒、終了コード0**、追跡済みファイル不変。退避済みの歴史的テストは含まない。

**検証境界：** 全33件の search/Web 完成表示とその根拠を確認した記録であり、任意のホモトピー群・全ての書誌原典・生成元名の暗黙の等式・任意の外部推論規則の正しさを包括的に認証するものではない。

## 2026-10-31 — Phase 171：$\pi_6^3=\mathbb Z/4\{\nu'\}$ の公開完成証明

### 対象・検証済み結果

登録済み目標 $\pi_6^3$ に対する Backward Search（逆向き証明探索）の実際の結果は `complete`、`open_goals=0`、Web 表示は `generic-complete-proof`、Reference は8件。結論は

$$
\pi_6^3=\mathbb Z/4\{\nu'\}.
$$

これは DB に書かれた結論を無条件の `GIVEN` としたものではなく、Proof Tree（証明木）に根拠を持つ。先行して証明・登録済みの群の結果は、その証明を毎回再実行せず、審査済みの既知結果として利用する。

### EHP による証明の要点

EHP 完全列から、$E:\pi_5^2\to\pi_6^3$ の単射性および $H:\pi_6^3\to\pi_6^5$ の全射性を導く。完全性を用いて

$$
0\longrightarrow\pi_5^2\xrightarrow{E}\pi_6^3\xrightarrow{H}\pi_6^5\longrightarrow0
$$

が短完全列となる。両端の既知の群構造がそれぞれ $\mathbb Z/2$ なので、$|\pi_6^3|=2\cdot2=4$ を得る。さらに出典付きの懸垂関係および二倍関係から

$$
2\nu'=E(\eta_2^3)\ne0
$$

を証明した。位数4の群において二倍が非零の $\nu'$ は位数4であり、群全体を生成する。これにより上の巡回群構造が従う。

### Proof Tree・引用・表示の関係

検証済みの最終根とその祖先に対応する引用だけを採用し、内部ルール名や未証明の推論を本文へ昇格させない。Reference には一般形、本文には引用に基づく具体化を表示する。R20R13 の表示整理では [R3] に基づく

$$
E(\eta_2)=\eta_3,\quad E(\eta_3^2)=\eta_4^2,\quad E(\eta_2^3)=\eta_3^3
$$

を1行へ統合した。これは既存の検証済み式を結合する表示処理に過ぎず、新たな等式を推論するものではない。Reference 8件、非零性、位数表示、完成結論を R20R12/R20R13 系監査で確認した。R20R13R4 はテスト専用の `list.count()` 判定誤りを修正した。

### 記録の限界と Closeout

Phase 171 Closeout R1 の限定回帰は 87 PASS・1 FAIL（Phase 169 R3Z の固定28ステップ期待）。R1R1 はテストを `proof.proven_steps` の保全・根・探索状態の検査へ変更して、追加安全テスト5 PASS、17ファイル限定 pytest 88 PASS を確認した。数学的な本体は未変更。現行アクティブ `tests/` の全体 pytest はこの R2 の時点では未実施であり、Phase 171 正式終了は最終 Gate の結果を待つ。

本記録は $\pi_6^3$ という個別の Goal と採録済み引用・Proof Tree の整合性に関するものであり、他の全ホモトピー群、任意の推論規則、Toda 原典刊行版の全記述を認証するものではない。$E(\eta_5)$、$H$ の説明の重複や `DB prior` の表示改善は、今後の候補として数学的証明の完成とは区別する。


<!-- PHASE171_FINAL_CLOSEOUT_20261031 -->

## 2026-10-31 — Phase 171 完成証明の正式終了記録

登録済み $\pi_6^3=\mathbb Z/4\{\nu'\}$ の根拠は、$E$ の単射性・$H$ の全射性による EHP 短完全列、$|\pi_6^3|=4$、$2\nu'=E(\eta_2^3)\ne0$、生成元 $\nu'$ の位数4である。公開 Backward Search は `complete`、`open_goals=0`、Web `generic-complete-proof`、Reference 8件を保持する。

R1R1 の限定回帰88 PASS と文書更新 R2R4 の限定回帰56 PASS の後、Phase 終了 Gate で現行アクティブ `tests/` の pytest **3,546 PASS（3546 passed in 125.50s (0:02:05)、終了コード0）** を確認した。証明木・引用採用規則・本番 Renderer に追加変更はなく、既存結果の利用に際して先行証明を再実行する要件も加えていない。前節の「全体 pytest 未実施」は R2 時点の履歴であり、本節が正式終了時点の記録となる。

証明完成の認定はこの目標群と既存 Trust Boundary に限定する。他の任意の群の証明や原著の全面的な正しさは主張しない。

<!-- PHASE172_FINAL_CLOSEOUT_20261031 -->

## 2026-10-31 — Phase 172 表示改善後の完成証明・保存記録

登録済み $\pi_6^3=\mathbb Z/4\{\nu'\}$ について、Phase 171 で確立した証明の数学的根拠を維持している。EHP の短完全列

$$
0\longrightarrow\pi_5^2\xrightarrow{E}\pi_6^3\xrightarrow{H}\pi_6^5\longrightarrow0
$$

と、両端の位数が2であることから $|\pi_6^3|=4$。さらに、単射性により $E(\eta_2^3)\ne0$、証明済みの $2\nu'=E(\eta_2^3)$ から $2\nu'\ne0$ となり、$\nu'$ の位数は4である。この数学的な Proof Tree は Phase 172 で変更していない。

表示整理では、型付きの $E(\eta_5)=\eta_6$ の重複二式を非表示化し、$H(\nu'\eta_6)=\eta_5^2$ の導出を既知の Proposition 2.2・(5.3)・Definition の引用を保って簡素化し、同じ Hopf 全射性の反復を抑制した。Reference 見出しの2件は `sphere.csv` に採録された先行群結果であり、内部 `ADOPTED_DATABASE_PRIOR` と `DB prior: sphere.csv` locator はそのまま維持する。参考の Proposition 番号を独立の出典証明として昇格させていない。

R6 終了監査は検証済み ProofStep **50件**、Reference **8件**、未解決 Goal **0件**、公開 Web `generic-complete-proof` を確認した。$\pi_3^2,\pi_4^3,\pi_5^3,\pi_6^4,\pi_6^3$ の Web 回帰はすべて PASS。限定 pytest 10セットが PASSし、Phase 末尾のアクティブ `tests/` 全体 pytest は `3546 passed in 107.52s (0:01:47)`、終了コード0である。終了証拠は `%LOCALAPPDATA%/EHPProofTracerRecovery/phase172_r6_20261031_144642_024616Z/closeout.json` と関連ログに保存した。Gate の実行 HEAD は `6ac7fd8a4ccdf628a0767a0d865dddcf88bbd92a`。

Phase 172 は**表示品質の改善の認定**であり、新しい数学的定理の証明、任意のホモトピー群の完成、出典データベース全体の検証を意味しない。過去の Phase 171 数学的証明の記録は履歴として維持する。

<!-- PHASE173_R15R17_CHECKPOINT_20261104 -->

## 2026-11-04 — Phase 173 R15R17：抽象群の検証済み結論と記名 Goal の区別

型付き Backward Search（逆向き探索）による命題 $\pi_{12}^{4}=\mathbb Z/2\{\varepsilon_4\}$ は未完成である。他方、出典付きの実際の検証済み ProofStep により抽象群構造

$$
\pi_{12}^{4}\cong\mathbb Z/2
$$

は証拠を持つ。これらを同一の完成証明と取り違えない。R15R17 の Narrative Model（文章モデル）は抽象群の ProofStep の祖先を一つの証明表示に含めるが、記名 Goal の `search_failed`、`conclusion=None`、`open_goals` を維持する。

$\pi_{13}^{4}$ でも検証済みの抽象群構造と記名生成元の未完成を区別する。$\pi_8^5$ は抽象群証明書を持たない未完成例、$\pi_8^4$ は完成例として表示状態が保持された。今回追加したのは表示統合・引用の一元化・型付き Goal の表示集約とテスト契約であり、独立の数学的推論や文献上の新しい定理ではない。

R3R5 の Flask HTTP 監査は 4ケースで各 Reference 1か所、追加 sidecar なし、抽象群証明書の有無と記名群の完成・未完成の区別を確認した（4 HTTP PASS）。原典の数学的真理の全面確認、ブラウザ上の数式描画の目視検査、Phase 173 の全体 pytest は含まない。全体テストと正式 Closeout は Phase 末尾に実施する。

<!-- PHASE173_FINAL_CLOSEOUT_20261105 -->

## 2026-11-05 — Phase 173 証明記録・未完成境界・終了 Gate

検証済み Proof Tree（証明木）から共通 Model・Narrative を生成する公開経路を監査した。$\pi_{12}^{4}$ は

$$
\pi_{12}^{4}\cong\mathbb Z/2
$$

という抽象群構造の検証済み ProofStep を持つが、$\varepsilon_4$ が生成元である記名表示は未証明である。型付き未解決 Goal は3件あり、表示上は同じ群構造の1行にまとめるだけで削除しない。$\pi_{13}^{4}$ でも

$$
\pi_{13}^{4}\cong(\mathbb Z/2)^3
$$

という抽象群の結論と、$\nu_4^3,\mu_4,\eta_4\varepsilon_5$ を用いる記名直和分解の完成証明は区別する（未解決 Goal 2件）。$\pi_8^5=\mathbb Z/8\{\nu_5\}$ は未完成で抽象群証明書もなく、$\pi_8^4$ は記名証明が完成している。これらの群について、Flask HTTP と公開文章の4ケースで状態・引用・未解決 Goal を確認した。DB の既知結果を未証明の前提から証明済みの結論に昇格させない。

R15R17 の一元化は数学的な新しい定理ではなく、既存の検証済み祖先・Reference を表示へ投影する処理である。旧 Reference 見出しを要求する Phase 167 の3ファイルのテスト修正後、限定 pytest 6 PASS。Phase 173 初回全体テストは5 FAIL・3541 PASS、訂正 R2 のアクティブ全体テストは **3546 PASS（80.58秒、終了コード0）**、Git HEAD `25b1ee1f7c848356604061991db06265cfccb296`、Source Guard PASS、Git index 保全 PASS。初回の機械生成失敗レポート原本4ファイルは確認できないため、保存状態は未検証と記録する。ブラウザ画素・MathJax 配置の検証も未確認である。

**Phase 173 正式終了の範囲：** これらの証明木・表示と活性テストの回帰に限る。記名生成元の未解決命題は解決しておらず、すべての $n,k$ や未採録の Toda 命題を一般に証明したとは主張しない。

<!-- PHASE174_R73_CLOSEOUT_PREPARATION_20261111 -->

## 2026-11-11 — Phase 174 R71〜R73：2つの完成証明と未完成境界（終了前の追記）

本節は検証済み Proof Tree（証明木）／出典付き一般規則に基づく公開証明の記録である。Phase 174 の最終全体 pytest と正式終了はまだ行っていない。Phase 173 における過去の未完成記録は当時の事実として保存する。

### $\pi_{11}^{6}=\mathbb Z\{\Delta(\iota_{13})\}$

使用した出典は Reference 7件。Toda (5.9) の一般的な零合成と懸垂の合成保存性、検証済み結合法則連鎖から、次を公開表示する。

$$
\pi_{10}^{5}=\mathbb Z/2\{\nu_5\eta_8^2\},\qquad
E(\nu_5\eta_8^2)=\nu_6\eta_9^2=0.
$$

したがって $E:\pi_{10}^{5}\to\pi_{11}^{6}$ は零写像、完全性より $H:\pi_{11}^{6}\to\pi_{11}^{11}$ は単射。さらに引用済みの生成元像から

$$
\ker(\Delta:\pi_{11}^{11}\to\pi_9^5)=\mathbb Z\{2\iota_{11}\},
\qquad H(\Delta(\iota_{13}))=\pm2\iota_{11}.
$$

これにより $\pi_{11}^{6}=\mathbb Z\{\Delta(\iota_{13})\}$ を得る。この一般推論による結論は `generic-complete-proof` である。

### $\pi_{12}^{7}=0$

Reference 3件。順序づけられた先行データベース結果 $\pi_{11}^{6}=\mathbb Z\{\Delta(\iota_{13})\}$ を利用する。ここで先行群を再証明しない。生成元から、$\Delta:\pi_{13}^{13}\to\pi_{11}^{6}$ は全射である。EHP 完全性より

$$
\operatorname{Im}\Delta=\ker E=\pi_{11}^{6},\qquad
\ker H=\operatorname{Im}E=0.
$$

よって $H:\pi_{12}^{7}\to\pi_{12}^{13}$ は単射。$\pi_{12}^{13}=0$ から $\pi_{12}^{7}=0$ を得る。これも `generic-complete-proof` である。$E=0$ と $H$ の単射性の文章は、4前提の既存零群一般規則に基づく説明であって、新規の独立 ProofStep ではない。

### 回帰監査と認定範囲

R70R1 は限定 pytest 59 PASS と両群の Web 表示を確認。R71 は完成8群の限定 pytest 81 PASS（Reference 件数：8、4、4、4、4、7、7、3）。R72 は限定 pytest 38 PASS と先行監査記録の照合、および $\pi_{12}^{4}$、$\pi_{35}^{4}$ の記名生成元 Goal が `SEARCH_FAILED` のまま公開されることを確認した。R71・R72 で新規 GIVEN、数学推論規則、本番コード変更はいずれも0件。

これらは特定の検証済み証明木と公開経路の監査であり、文献の全命題、すべてのホモトピー群、あるいはすべての証明文章の数学的意味を独立に検証したことを意味しない。全体 pytest の結果は次の正式 Closeout Gate に記録する。

<!-- PHASE174_FINAL_CLOSEOUT_20261111 -->

## 2026-11-11 — Phase 174 正式終了時の証明・回帰記録

R74 の Phase 末尾アクティブ `tests/` 全体 pytest は **3546 PASS**（`3546 passed in 40.86s`）。監査対象 HEAD は `38788cec179c16fba7bba606ed35aa1e890ee79f`、保存 stdout SHA-256 は `6681f47c76e282204ea4a590349a74041f568d1cce46ece9f5260619ec3aa5f8`。R71 の Reference 件数と 8群完成証明、R72 の未完成2群（`SEARCH_FAILED`）を終了条件の根拠として引き継ぎ、R74 の1回の全体テストを通過した。

### 一般規則による完成証明（出典7件）

$$
\pi_{10}^{5}=\mathbb Z/2\{\nu_5\eta_8^2\},\qquad
E(\nu_5\eta_8^2)=\nu_6\eta_9^2=0.
$$

したがって EHP 完全性より $H:\pi_{11}^{6}\to\pi_{11}^{11}$ は単射。さらに検証済みの出典付き一般推論により、

$$
\ker(\Delta:\pi_{11}^{11}\to\pi_9^5)=\mathbb Z\{2\iota_{11}\},\qquad
H(\Delta(\iota_{13}))=\pm 2\iota_{11}.
$$

ゆえに $\pi_{11}^{6}=\mathbb Z\{\Delta(\iota_{13})\}$。公開結果は `generic-complete-proof` である。

### 先行群の再証明を伴わない零群の完成（出典3件）

先行データベース結果 $\pi_{11}^{6}=\mathbb Z\{\Delta(\iota_{13})\}$ を採用し、$\Delta:\pi_{13}^{13}\to\pi_{11}^{6}$ は全射。EHP 完全性より

$$
\operatorname{Im}\Delta=\ker E=\pi_{11}^{6},\qquad
\ker H=\operatorname{Im}E=0.
$$

$H:\pi_{12}^{7}\to\pi_{12}^{13}$ は単射で、$\pi_{12}^{13}=0$ なので $\pi_{12}^{7}=0$ が従う。公開結果は `generic-complete-proof`。表示中の $E=0$、$H$ 単射の説明は既存の一般零群規則から導かれる Narrative であり、新規独立 ProofStep の追加ではない。

**認定範囲の制限：** 文献一般命題の全数学的証明や未完成群の生成元の決定、証明文章のすべての独立確認を完了したとは扱わない。R73 の終了前記録と旧 Phase 173 の未完成例は履歴として保持し、R74 によって後から時点を改変しない。

<!-- PHASE175_R4R14R12_DOCS_20261119 -->

## 2026-11-19 — Phase 175 k=4 の完成証明と出典の監査

登録6群のうち Phase 175 開始時点の未完成3群 `(n,k)=(3,4),(5,4),(6,4)` は、R4R14R11 実探索時点ですべて `complete`、Open Goal 0 件。旧3群の完成と合わせ、登録された k=4 の6群は完成状態と確認した。各群の具体的証明木について、全件が独立に文献全命題の真偽を証明したという認定ではない。

### $\pi_{10}^{6}=0$（R4R14R10 監査）

出典4件：Proposition 4.2 (4.4)、Toda (5.1)、Proposition 5.8、Toda (5.9)。

$$
\pi_{10}^{11}=0,\qquad E:\pi_9^5\longrightarrow\pi_{10}^{6}\text{ は全射}.
$$

$$
\pi_9^5=\mathbb Z/2\{\nu_5\eta_8\},\qquad
E(\nu_5\eta_8)=\nu_6\eta_9=0.
$$

生成元が零に写るので $\operatorname{im}E=0$。一方 E は全射なので $\pi_{10}^{6}=0$。この一般零像推論は文献由来 `GIVEN` と別途証明した `INFERENCE` を両方必要とする。R41 の DB 専用の ProofStep 検証を緩和しない。

実測 R4R14R10：`search_status=complete`、`open_goals=0`、Verified Proof Tree 14ステップ、4件の出典 locator、新規 GIVEN 0、限定 pytest `23 passed`。R4R14R11 でも `(6,4)` は `complete`／Open Goal 0 件を維持。

**検証境界：** 旧 Source Guard 4件の歴史的固定条件は未解決。Phase 175 の全体 pytest と最終 Gate は未実施であり、正式終了はまだ主張しない。

<!-- PHASE175_R4R14R14_FINAL_CLOSEOUT_20261119 -->

## 2026-11-19 — Phase 175 正式終了（現行アクティブテスト範囲）

k=4 の登録6群（n=2〜7）は R4R14R14 終了監査で全群 `complete`、Open Goals 0。$\pi_{10}^{6}=0$ は文献由来の先行有限巡回群と生成元零像を結合した14段階の証明木で、Proposition 4.2 (4.4)、(5.1)、Proposition 5.8、(5.9) の出典を持つ。Phase 末尾の現行 `tests/` 全体 pytest は一度実施して成功した。HEAD `90e8025c31841e522b3bb36f002ec44dfd4b89aa`; pytest `3546 passed in 38.52s`; stdout SHA-256 `5b1265843809af137f21982ddf34ddf08e1af08660109185d13c29834dfcb766`; stderr SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.

**未解決の既知の境界：** Phase 174 の古い HEAD／関数スナップショットに固定された Source Guard テスト4件は現行アクティブ `tests/` 範囲外であり、既知の失敗のまま維持する。これらを PASS と見なさない。R4R14R14 は既存の数学的規則、文献 GIVEN、DB Provenance、旧 Source Guard を変更しない。正式終了の認定範囲は k=4 登録群とアクティブテストに限定し、任意の群・全文献命題の独立検証を意味しない。

<!-- PHASE176_FINAL_CLOSEOUT_20261125 -->

## Phase 176 — $\pi_8^3=\mathbb Z/2\{\nu'\eta_6^2\}$ の完成証明

対象 $(n,k)=(3,5)$。公開結果 `generic-complete-proof`、Open Goals 0。検証済み証明木62段階（INFERENCE 51、GIVEN 11）、内部出典10件、表示出典9件。以下は実 Web Narrative に基づく数学的記録である。

### 使用する結果（表示用番号）

- [R1] 先行 DB（sphere.csv, n=2, k=5）：$\pi_7^2=\mathbb Z/2\{\eta_2\nu'\eta_6\}$。
- [R2] Lemma 5.7：$\Delta(\nu_5)=\pm\eta_2\nu'$、$E(\eta_2\nu')=0$。
- [R3] Proposition 4.2 (4.4)：EHP 完全性。
- [R4] 先行 DB（sphere.csv, n=5, k=3）：$\pi_8^5=\mathbb Z/8\{\nu_5\}$（参考：Proposition 5.6）。
- [R5] 先行 DB（sphere.csv, n=2, k=4）：$\pi_6^2=\mathbb Z/4\{\eta_2\nu'\}$。
- [R6] Proposition 2.2：$H(\alpha E\beta)=H(\alpha)E\beta$。
- [R7] Toda (5.3)：$H(\nu')=\eta_5$。
- [R8] Chapter V, i)：$\eta_n=E^{n-2}\eta_2$（$n\ge2$）。
- [R9] Toda (5.5)：$4\nu_n=\eta_n^3$（$n\ge5$）。

### 証明

[R3] の完全列

$$
\pi_7^2\xrightarrow{E}\pi_8^3\xrightarrow{H}\pi_8^5\xrightarrow{\Delta}\pi_6^2
$$

を考える。[R1], [R2] より、右合成と懸垂の関手性によって

$$
E(\eta_2\nu'\eta_6)=E(\eta_2\nu')E\eta_6=0.
$$

生成元が零に写るので E は零写像。完全性より H は単射。[R4], [R5], [R2] より Δ は位数8の巡回群の生成元を位数4の巡回群の符号付き生成元に写す。したがって

$$
\ker\Delta=\langle4\nu_5\rangle.
$$

[R6], [R7], [R8] により

$$
\begin{aligned}
H(\nu'\eta_6^2)&=H(\nu'E\eta_5^2)\\
&=H(\nu')E\eta_5^2\\
&=\eta_5 E\eta_5^2=\eta_5^3.
\end{aligned}
$$

[R9] の $4\nu_5=\eta_5^3$ を用いて $H(\nu'\eta_6^2)=4\nu_5$。完全性より

$$
\operatorname{Im}H=\ker\Delta=\langle4\nu_5\rangle,\qquad
\operatorname{ord}(4\nu_5)=\frac{8}{\gcd(8,4)}=2.
$$

H は単射であり、上の像はこの部分群を生成する。よってその原像は位数2の生成元であり、

$$
\pi_8^3=\mathbb Z/2\{\nu'\eta_6^2\}.
$$

□

内部の10出典には Chapter V, iii) の ν-family 定義も含まれる。R3R60R2 はこれを表示だけから省略し、内部番号10の (5.5) を表示9へ移す。ProofStep と出典リンクを保持し、表示番号を内部証明に戻さない。原著印刷版の全命題の独立照合を意味しない。先行 DB 3件を再証明せず、型付き先行結果として利用する。

R2 で修正後の現行アクティブ `tests/` 全体 pytest を1回実施し、成功を確認した。HEAD `7b4e071b735d8c309c2155c04c96869e7e774bdb`; pytest `3546 passed in 41.33s`; stdout SHA-256 `a85672383551328c0752687200efacf8ff2cd95bd46da5ba61f85ac5663846b9`; stderr SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.

旧 Phase 174 の固定 HEAD・関数スナップショット依存 Source Guard 4件は、現行アクティブ範囲外の既知失敗として残す。今回再実行・解決・PASS 計上していない。任意の球面ホモトピー群、5-stem 全体、全文献命題の独立検証を認定しない。

初回 Closeout（HEAD `471d79109d3054b088c7f910372b5f4f6cd5efa1`）は、混入した旧 Phase 77 テストの import エラーで収集時に停止した（終了コード2）。R1 は混入4ファイルを `.py.txt` として保存し、現行テストの合格条件や除外方針を変更せず、限定5件 PASS、3546件の収集成功を確認した。R2 は修正後の現行全体テストを実行した。初回 stdout SHA-256 `41156466594bef2736fac8d1fe0f5ae43203e7c997a08d1ec5aca1cf40320b22`、stderr SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`。初回失敗記録と R1 収集記録を成功した終了記録とは別に保持する。

R2 は修正後の全体 pytest に合格したが、文書生成・適用時の Windows PermissionError により終了 Gate は FAIL となった。R3 は保存済みの R2 合格証拠を検証し、全体 pytest を再実行せず主要5文書の全文更新を復旧した。R2 の失敗記録は変更せず保持する。R2 report SHA-256：`5b41bc648eaa9c2bfddba380b090e4a2349ff36721d0d3dbb94d0edfa6c784e9`。

<!-- PHASE177_FINAL_CLOSEOUT_20261126 -->

## 2026-11-26 — Phase 177：5-stem の完成証明

選定目標 $(n,k)=(5,5)$：

$$
\pi_{10}^{5}=\mathbb Z/2\{\nu_5\eta_8^2\}.
$$

`generic-complete-proof`、証明木43段階（INFERENCE 35、GIVEN 8）、出典8件、先行 DB 結果4件、Open Goals 0、対象結論の直接 GIVEN 0。R18 限定 pytest 101件 PASS。公開の型付き参照探索、Trust Boundary（信頼境界）、Narrative（証明表示）を確認した。

使用する結果：R1 `sphere.csv` (4,5)、R2 同 (9,2)（参考 Proposition 5.3）、R3 Proposition 2.5、R4 (5.11)、R5 Proposition 4.2 (4.4)、R6 `sphere.csv` (9,1)（参考 Proposition 5.1）、R7 同 (4,4)、R8 Chapter V, iii) $\nu$-family definition。

R5 の完全列：

$$
\pi_{11}^{9}\xrightarrow{\Delta}\pi_9^4\xrightarrow{E}\pi_{10}^5\xrightarrow{H}\pi_{10}^9\xrightarrow{\Delta}\pi_8^4.
$$

R1, R2 より $\pi_9^4=\mathbb Z/2\{\nu_4\eta_7^2\}\oplus\mathbb Z/2\{E\nu'\eta_7^2\}$、$\pi_{11}^9=\mathbb Z/2\{\eta_9^2\}$。R4 の $\Delta(\eta_9)=E\nu'\eta_7$ と R3 の条件付き合成公式から $\Delta(\eta_9^2)=E\nu'\eta_7^2$。

R6, R7 より $\pi_{10}^9=\mathbb Z/2\{\eta_9\}$、$\pi_8^4=\mathbb Z/2\{\nu_4\eta_7\}\oplus\mathbb Z/2\{E\nu'\eta_7\}$。生成元の像の位数が2なので後側の Δ は単射、完全性から E は全射。さらに

$$
\ker E=\operatorname{Im}\Delta=\mathbb Z/2\{E\nu'\eta_7^2\}.
$$

R8 と懸垂合成から $E(\nu_4\eta_7^2)=\nu_5\eta_8^2$。準同型定理と商群の生成元により

$$
\pi_{10}^5\cong\pi_9^4/\ker E,
\qquad \pi_{10}^5=\mathbb Z/2\{\nu_5\eta_8^2\}.
$$

これは共通 Renderer による検証済み証明の記録であり、新しい GIVEN ではない。補助等式の表示省略は内部43段階・出典8件を変更しない。

CSV の重複除去後の831座標（$n\ge2, k\ge0$）のうち、現行安定判定 `is_in_toda_stable_range`（$n\ge k+2$）に従い、$k\le5$ の非安定登録群15件を監査し、15件すべて complete、Open Goals 0、未完成・未測定0件。k=1,2,3,4,5 の非安定群は各1,2,3,4,5件。k=5 の登録6群（安定範囲1群を含む）も初回実測ですべて complete。安定群313件は既存完成方針に従い R1 の個別探索対象外、将来の非安定群503件も対象外。初回は75座標まで探索したが、全831群の完成を認定しない。安定群313件すべてを今回再検証したとは主張しない。

現行アクティブ `tests/` の全体 pytest は HEAD `70d3ba540adebe96ada08728d045c1153e7e919a` で1回実行し、**3546 passed in 40.59s**（終了コード0）。stdout SHA-256：`c4ae4d18ff61978278a266ff55e3a9acd88ef56b517f6997cfba2c9179ded572`、stderr SHA-256：`e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`。範囲修正 R1 report SHA-256：`adcb8904e39bc801bc6d03f626e4c009a5a406a9bb86897a89100bd0dee60e96`。初回は全体 pytest 成功後、過大な登録群探索中の KeyboardInterrupt により終了 Gate が FAIL となった。R1 は非安定群8件の既存観測を再利用し、不足7件のみ探索した。全体 pytest は再実行していない。最終文書 Gate でも再探索・再テストしない。歴史的な Phase 174 Source Guard 4件は現行範囲外の既知失敗として残し、再実行・解決・PASS 計上していない。

<!-- PHASE178_FINAL_CLOSEOUT_20261127 -->

## 2026-11-27 — Phase 178：非安定6-stem の完成証明

$$
\begin{aligned}
\pi_8^2 &= \mathbb Z/2\{\eta_2\nu'\eta_6^2\},\\
\pi_9^3 &= 0,\\
\pi_{10}^4 &= \mathbb Z/8\{\nu_4^2\},\\
\pi_{11}^5 &= \mathbb Z/2\{\nu_5^2\},\\
\pi_{12}^6 &= \mathbb Z/2\{\nu_6^2\},\\
\pi_{13}^7 &= \mathbb Z/2\{\nu_7^2\}.
\end{aligned}
$$

非安定6-stem の6群はすべて `generic-complete-proof`。根祖先83段階（INFERENCE 56、GIVEN 27）、モデル出典延べ27件、Open Goals 0、対象群の直接 GIVEN 0。出典数は群間の重複を含む。

- n=2, k=6：3 段階（INFERENCE 1、GIVEN 2）、モデル出典 2 件。
- n=3, k=6：20 段階（INFERENCE 15、GIVEN 5）、モデル出典 5 件。
- n=4, k=6：6 段階（INFERENCE 2、GIVEN 4）、モデル出典 4 件。
- n=5, k=6：18 段階（INFERENCE 12、GIVEN 6）、モデル出典 6 件。
- n=6, k=6：18 段階（INFERENCE 13、GIVEN 5）、モデル出典 5 件。
- n=7, k=6：18 段階（INFERENCE 13、GIVEN 5）、モデル出典 5 件。

以下は Closeout Measurement の各公開探索で保存した共通 Narrative の記録である。新たな GIVEN や専用証明として登録するものではない。

### n=2, k=6：保存済み共通 Narrative

使用する結果

**[R1] 先行データベース結果 $\pi_{8}^{3}$（sphere.csv, n=3, k=5）.**

**[R2] (5.2).**

$i\ge 3$ に対し, $\eta_2\circ(-):\pi_i^3\xrightarrow{\cong}\pi_i^2$ は同型.

証明

$\pi_{8}^{2}$の群構造を決定する.

[R1]より, $\pi_{8}^{3} = \mathbb{Z}/2\{\nu'\eta_{6}^{2}\}$.

[R2]を用いて, $\pi_{8}^{2} = \mathbb{Z}/2\{\eta_{2}\nu'\eta_{6}^{2}\}$.

□

### n=3, k=6：保存済み共通 Narrative

使用する結果

**[R1] Proposition 5.8.**

$\pi_{9}^{5} = \mathbb{Z}/2\{\nu_{5}\eta_{8}\}$.

**[R2] 先行データベース結果 $\pi_{7}^{2}$（sphere.csv, n=2, k=5）.**

**[R3] Proposition 4.2 (4.4).**

$\pi_i^n\xrightarrow{E}\pi_{i+1}^{n+1}\xrightarrow{H}\pi_{i+1}^{2n+1}\xrightarrow{\Delta}\pi_{i-1}^{n}\xrightarrow{E}\pi_i^{n+1}$ は完全.

**[R4] Lemma 5.7.**

$E(\eta_2\nu')=0$.

**[R5] 先行データベース結果 $\pi_{8}^{2}$（sphere.csv, n=2, k=6）.**

証明

$\pi_{9}^{3}$の群構造を決定するために, [R3]を用いて次の完全列を考える.

$\pi_{8}^{2} \xrightarrow{E} \pi_{9}^{3} \xrightarrow{H} \pi_{9}^{5} \xrightarrow{\Delta} \pi_{7}^{2} \xrightarrow{E} \pi_{8}^{3}$.

[R1]より, $\pi_{9}^{5} = \mathbb{Z}/2\{\nu_{5}\eta_{8}\}$.

[R2]より, $\pi_{7}^{2} = \mathbb{Z}/2\{\eta_{2}\nu'\eta_{6}\}$.

[R4]より, $E(\eta_{2}\nu'\eta_{6})=0$.

$E:\pi_{7}^{2}\to \pi_{8}^{3}$ は零写像.

完全性より, $\Delta: \pi_{9}^{5}\to \pi_{7}^{2}$ は全射.

$|\pi_{9}^{5}|=|\pi_{7}^{2}|=2$ であり, $\Delta$ は全射なので, $\Delta: \pi_{9}^{5}\to \pi_{7}^{2}$ は単射.

完全性より, $\operatorname{Im}H=\ker\Delta=0$ なので, $H$ は零写像.

よって, $\operatorname{Im}E=\ker H=\pi_{9}^{3}$ となり, $E: \pi_{8}^{2}\to \pi_{9}^{3}$ は全射.

[R5]より, $\pi_{8}^{2} = \mathbb{Z}/2\{\eta_{2}\nu'\eta_{6}^{2}\}$.

[R4]より, $E(\eta_{2}\nu'\eta_{6}^{2})=0$.

$E:\pi_{8}^{2}\to \pi_{9}^{3}$ は零写像.

以上より, $\pi_{9}^{3} = 0$.

□

### n=4, k=6：保存済み共通 Narrative

使用する結果

**[R1] Proposition 4.4.**

$\alpha\in\pi_{2n-1}^{n}$ で $H(\alpha)=\pm\iota_{2n-1}$ とする.
このとき, 任意の $i$ に対して次の写像は同型である.
$\pi_{i-1}^{n-1}\oplus\pi_i^{2n-1}\xrightarrow{\;\cong\;}\pi_i^n,\quad(\beta,\gamma)\longmapsto E\beta+\alpha\circ\gamma$.
特に $E:\pi_{i-1}^{n-1}\to\pi_i^{n}$ は単射である.

**[R2] 先行データベース結果 $\pi_{9}^{3}$（sphere.csv, n=3, k=6）.**

**[R3] 先行データベース結果 $\pi_{10}^{7}$（sphere.csv, n=7, k=3）［参考: Proposition 5.6］.**

**[R4] Lemma 5.4.**

$\nu_4\in\pi_7^4$, $H(\nu_4)=\iota_7$ および $2E\nu_4=E^2\nu'$.

証明

$\pi_{10}^{4}$の群構造を決定する.

[R2]より, $\pi_{9}^{3} = 0$.

[R3]より, $\pi_{10}^{7} = \mathbb{Z}/8\{\nu_{7}\}$.

[R4]より, $H\left(\nu_{4}\right) = \iota_{7}$.

[R1]を用いて, $\pi_{10}^{4} = \mathbb{Z}/8\{\nu_{4}^{2}\}$.

□

### n=5, k=6：保存済み共通 Narrative

使用する結果

**[R1] 先行データベース結果 $\pi_{10}^{4}$（sphere.csv, n=4, k=6）.**

**[R2] 先行データベース結果 $\pi_{12}^{9}$（sphere.csv, n=9, k=3）［参考: Proposition 5.6］.**

**[R3] (5.13).**

$\Delta\left(\nu_{9}\right) = \pm 2\nu_{4}^{2}$.

**[R4] Proposition 4.2 (4.4).**

$\pi_i^n\xrightarrow{E}\pi_{i+1}^{n+1}\xrightarrow{H}\pi_{i+1}^{2n+1}\xrightarrow{\Delta}\pi_{i-1}^{n}\xrightarrow{E}\pi_i^{n+1}$ は完全.

**[R5] (5.12).**

$\Delta:\pi_{n+7}^{2n+1}\to\pi_{n+5}^{n}$ は単射 $(n=4,5,6)$.

**[R6] Chapter V, iii).**

$n\ge 4$ に対し, $\nu_n=E^{n-4}\nu_{4}$ と定義する.

証明

$\pi_{11}^{5}$の群構造を決定するために, [R4]を用いて次の完全列を考える.

$\pi_{12}^{9} \xrightarrow{\Delta} \pi_{10}^{4} \xrightarrow{E} \pi_{11}^{5} \xrightarrow{H} \pi_{11}^{9} \xrightarrow{\Delta} \pi_{9}^{4}$.

[R1]より, $\pi_{10}^{4} = \mathbb{Z}/8\{\nu_{4}^{2}\}$.

[R2]より, $\pi_{12}^{9} = \mathbb{Z}/8\{\nu_{9}\}$.

[R3]より, $\Delta\left(\nu_{9}\right) = \pm 2\nu_{4}^{2}$.

[R5]より, $\Delta: \pi_{11}^{9}\to \pi_{9}^{4}$ は単射.

完全性より, $\operatorname{Im}H=\ker\Delta=0$ なので, $H$ は零写像.

よって, $\operatorname{Im}E=\ker H=\pi_{11}^{5}$ となり, $E: \pi_{10}^{4}\to \pi_{11}^{5}$ は全射.

完全性より, $\ker E=\operatorname{Im}\Delta=\mathbb{Z}/4\{2\nu_{4}^{2}\}$.

$E$ は全射なので, 準同型定理より $\pi_{11}^{5}\cong \pi_{10}^{4}/\ker E\cong \mathbb{Z}/8\{\nu_{4}^{2}\}/\mathbb{Z}/4\{2\nu_{4}^{2}\}$.

[R6]より, $E(\nu_{4}^{2})=\nu_{5}^{2}$.

以上より, $\pi_{11}^{5} = \mathbb{Z}/2\{\nu_{5}^{2}\}$.

□

### n=6, k=6：保存済み共通 Narrative

使用する結果

**[R1] 先行データベース結果 $\pi_{11}^{5}$（sphere.csv, n=5, k=6）.**

**[R2] 先行データベース結果 $\pi_{13}^{11}$（sphere.csv, n=11, k=2）［参考: Proposition 5.3］.**

**[R3] (5.13).**

$\Delta(\eta_{11}^{2})=0$.

**[R4] Proposition 4.2 (4.4).**

$\pi_i^n\xrightarrow{E}\pi_{i+1}^{n+1}\xrightarrow{H}\pi_{i+1}^{2n+1}\xrightarrow{\Delta}\pi_{i-1}^{n}\xrightarrow{E}\pi_i^{n+1}$ は完全.

**[R5] (5.12).**

$\Delta:\pi_{n+7}^{2n+1}\to\pi_{n+5}^{n}$ は単射 $(n=4,5,6)$.

証明

$\pi_{12}^{6}$の群構造を決定するために, [R4]を用いて次の完全列を考える.

$\pi_{13}^{11} \xrightarrow{\Delta} \pi_{11}^{5} \xrightarrow{E} \pi_{12}^{6} \xrightarrow{H} \pi_{12}^{11} \xrightarrow{\Delta} \pi_{10}^{5}$.

[R1]より, $\pi_{11}^{5} = \mathbb{Z}/2\{\nu_{5}^{2}\}$.

[R2]より, $\pi_{13}^{11} = \mathbb{Z}/2\{\eta_{11}^{2}\}$.

[R3]より, $\Delta(\eta_{11}^{2})=0$.

$\Delta: \pi_{13}^{11}\to \pi_{11}^{5}$ は零写像.

完全性より, $\ker E=\operatorname{Im}\Delta=0$ なので, $E: \pi_{11}^{5}\to \pi_{12}^{6}$ は単射.

[R5]より, $\Delta: \pi_{12}^{11}\to \pi_{10}^{5}$ は単射.

完全性より, $\operatorname{Im}H=\ker\Delta=0$ なので, $H$ は零写像.

よって, $\operatorname{Im}E=\ker H=\pi_{12}^{6}$ となり, $E: \pi_{11}^{5}\to \pi_{12}^{6}$ は全射.

単射性と全射性より, $E: \pi_{11}^{5}\to \pi_{12}^{6}$ は同型.

$E(\nu_{5}^{2})=\nu_{6}^{2}$.

以上より, $\pi_{12}^{6} = \mathbb{Z}/2\{\nu_{6}^{2}\}$.

□

### n=7, k=6：保存済み共通 Narrative

使用する結果

**[R1] 先行データベース結果 $\pi_{12}^{6}$（sphere.csv, n=6, k=6）.**

**[R2] 先行データベース結果 $\pi_{14}^{13}$（sphere.csv, n=13, k=1）［参考: Proposition 5.1］.**

**[R3] (5.13).**

$\Delta(\eta_{13})=0$.

**[R4] Proposition 4.2 (4.4).**

$\pi_i^n\xrightarrow{E}\pi_{i+1}^{n+1}\xrightarrow{H}\pi_{i+1}^{2n+1}\xrightarrow{\Delta}\pi_{i-1}^{n}\xrightarrow{E}\pi_i^{n+1}$ は完全.

**[R5] (5.12).**

$\Delta:\pi_{n+7}^{2n+1}\to\pi_{n+5}^{n}$ は単射 $(n=4,5,6)$.

証明

$\pi_{13}^{7}$の群構造を決定するために, [R4]を用いて次の完全列を考える.

$\pi_{14}^{13} \xrightarrow{\Delta} \pi_{12}^{6} \xrightarrow{E} \pi_{13}^{7} \xrightarrow{H} \pi_{13}^{13} \xrightarrow{\Delta} \pi_{11}^{6}$.

[R1]より, $\pi_{12}^{6} = \mathbb{Z}/2\{\nu_{6}^{2}\}$.

[R2]より, $\pi_{14}^{13} = \mathbb{Z}/2\{\eta_{13}\}$.

[R3]より, $\Delta(\eta_{13})=0$.

$\Delta: \pi_{14}^{13}\to \pi_{12}^{6}$ は零写像.

完全性より, $\ker E=\operatorname{Im}\Delta=0$ なので, $E: \pi_{12}^{6}\to \pi_{13}^{7}$ は単射.

[R5]より, $\Delta: \pi_{13}^{13}\to \pi_{11}^{6}$ は単射.

完全性より, $\operatorname{Im}H=\ker\Delta=0$ なので, $H$ は零写像.

よって, $\operatorname{Im}E=\ker H=\pi_{13}^{7}$ となり, $E: \pi_{12}^{6}\to \pi_{13}^{7}$ は全射.

単射性と全射性より, $E: \pi_{12}^{6}\to \pi_{13}^{7}$ は同型.

$E(\nu_{6}^{2})=\nu_{7}^{2}$.

以上より, $\pi_{13}^{7} = \mathbb{Z}/2\{\nu_{7}^{2}\}$.

□

CSV の重複除去後の831座標（$n\ge2,k\ge0$）について、現行安定判定 `is_in_toda_stable_range`（$n\ge k+2$）に従い、$k\le6$ の非安定群21件を測定した。各 stem の件数は1、2、3、4、5、6。全21件 complete、Open Goals 0、未完成・未測定0件。安定群313件および将来の非安定群497件は一括探索対象外。安定境界 $\pi_{14}^8=\mathbb Z/2\{\nu_8^2\}$ は別枠の観測で `generic-partial-proof`、Open Goals 8、対象 GIVEN 0。Phase 179 に持ち越す。全831座標または文献全命題の独立検証を認定しない。

測定時 HEAD `c3e873b8c5fe5b69c895a48d0c55bad759b7f107` にて現行アクティブ `tests/` の全体 pytest を Phase 末尾に1回実行し、**3546 passed in 54.95s**（終了コード0）。別枠の限定 pytest は 189 件 PASS（訂正済み R4C 全6件を含む）。全体 stdout SHA-256：`4d8f2852c9ff59ea60ebe07f19fd3f86b0e112cd47c1b89b4a79adfe4bcda2bd`、stderr SHA-256：`e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`、JUnit XML SHA-256：`c11f1f8b1d9f5aa754140be7719616c577ca9c902b49f8e590039e1848478af8`。測定 report SHA-256：`96a8e35ca5547b7d7b0bc29b6fbe52565deecfa5e5a28bab402858e35e1ce5f2`。最終文書 Gate は実測記録を再利用し、pytest・再探索を行わない。旧 R4C の出典条件を独立した Proposition 4.4 直前の Hopf 分解、Proposition 4.2、(5.1)、文献順序と証明木再検証に訂正し、全6テスト PASS を確認した。これとは別の Phase 174 履歴専用 Source Guard 4件は現行範囲外の既知失敗として維持し、再実行・解決・PASS 計上していない。

<!-- PHASE179_FINAL_CLOSEOUT_20261201 -->

## Phase 179 — 6-stem 安定接続と7-stem の完成証明記録（2026-12-01）

自由部分と2-primary（2一次成分）について、終了前の実探索で以下の9群を確認した。

$$
\begin{aligned}
\pi_{14}^{8} &= \mathbb Z/2\{\nu_8^2\},\\
\pi_9^2 &= 0,\\
\pi_{10}^3 &= 0,\\
\pi_{11}^4 &= 0,\\
\pi_{12}^5 &= \mathbb Z/2\{\sigma'''\},\\
\pi_{13}^6 &= \mathbb Z/4\{\sigma''\},\\
\pi_{14}^7 &= \mathbb Z/8\{\sigma'\},\\
\pi_{15}^8 &= \mathbb Z\{\sigma_8\}\oplus\mathbb Z/8\{E\sigma'\},\\
\pi_{16}^9 &= \mathbb Z/16\{\sigma_9\}.
\end{aligned}
$$

すべて `generic-complete-proof`。根祖先段階数は上から順に 14, 3, 19, 7, 13, 11, 11, 5, 19。出典数は 4, 2, 5, 3, 6, 4, 4, 4, 6。計102段階（INFERENCE 64、GIVEN 38）、出典延べ38件。各群の Trust Boundary 通過、型付き根の一致、Open Goals 0、目標群の直接 GIVEN 0 を確認した。

### 非安定7-stem の直和：$\pi_{15}^{8}$

公開証明で用いた出典は Proposition 4.4、先行 DB $\pi_{14}^7$、先行 DB $\pi_{15}^{15}$、Lemma 5.14（根祖先5段階、出典4件）。

$$\pi_{14}^7=\mathbb Z/8\{\sigma'\},\qquad \pi_{15}^{15}=\mathbb Z\{\iota_{15}\},\qquad H(\sigma_8)=\iota_{15}.$$

Proposition 4.4 より、次の写像は同型である。

$$\pi_{14}^7\oplus\pi_{15}^{15}\xrightarrow{\cong}\pi_{15}^8,$$

$$(\beta,\gamma)\longmapsto E\beta+\sigma_8\circ\gamma.$$

この同型で $(\sigma',0)\mapsto E\sigma'$、$(0,\iota_{15})\mapsto\sigma_8$。したがって、

$$\pi_{15}^8=\mathbb Z\{\sigma_8\}\oplus\mathbb Z/8\{E\sigma'\}.$$

### 7-stem 安定基点：$\pi_{16}^{9}$

R33R1 の公開 Narrative に従う代表証明。根祖先19段階、出典6件。

- [R1] Chapter IV, immediately before Proposition 4.4. Hopf fibration $h:S^{2n-1}\to S^n$ が $n=2,4,8$ で存在し、$E+h_*$ が同型。
- [R2] Proposition 4.2 (4.4). EHP 完全列。
- [R3] (4.8). 偶数 $n$ について $\Delta(\iota_{2n-1})=0$ の条件の下で二重懸垂は単射、その像の指数は2。
- [R4] 先行 DB $\pi_{14}^{7}=\mathbb Z/8\{\sigma'\}$。
- [R5] Lemma 5.14. $2E\sigma_8=E^2\sigma'$。
- [R6] Chapter V, σ-family definition (after Lemma 5.14). $\sigma_n=E^{n-8}\sigma_8$（$n\ge8$）。

[R1]より、$E:\pi_{13}^7\to\pi_{14}^8$ は単射である。[R2]より、

$$\pi_{15}^{15}\xrightarrow{\Delta}\pi_{13}^{7}\xrightarrow{E}\pi_{14}^{8}$$

は完全。したがって $\Delta:\pi_{15}^{15}\to\pi_{13}^{7}$ は零写像である。

[R3]と $\Delta=0$ より、

$$E^2:\pi_{14}^7\hookrightarrow\pi_{16}^9,$$

$$\pi_{16}^9/E^2(\pi_{14}^7)\cong\mathbb Z/2.$$

[R4]より、$\pi_{14}^7=\mathbb Z/8\{\sigma'\}$。

[R5], [R6]より、

$$2\sigma_9=2E\sigma_8=E^2\sigma'.$$

よって $|\pi_{16}^9|=2\cdot8=16$。また $\sigma_9$ は位数16を持ち、この群を生成する（単射性から $2\sigma_9$ の位数は8）。以上より、

$$\pi_{16}^9=\mathbb Z/16\{\sigma_9\}.$$

□

R31 はこの証明に必要な整数倍等式を既存規則で証明するための公開接続を追加した。R33 の集約は表示だけで、元の等式、文献引用、内部証明木は保持される。

### 証明監査の範囲と終了記録

7-stem の非安定登録7件・安定基点1件を個別測定し、高次安定登録22件は未測定。6-stem 安定基点は別枠1件である。Phase 178 の非安定21群を今回再測定したとはしない。既存の先行 DB 引用は順序を検証して採用したもので、引用された群の全証明を毎回再帰的に再生したという意味ではない。

測定 report SHA-256 `ac13cd8ad9141e7a90187321a37456ee7722160889f1e5847e4cd42598b1b83d`。終了時の現行アクティブ `tests/` 全体 pytest **3546 passed in 59.29s**（終了コード0）、HEAD `8acd1e9d7a2cb4ba0c8f3862e0054daa0e3002e1`、stdout SHA-256 `a1af0b6104e976559394db2b7952b04fff24f3407301a578df590b553dee3023`、stderr SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`、JUnit XML SHA-256 `092ee196ad33f8e9672aabddef2e8a92835ec17829d916427a6e226afee40d10`。Phase 174 の履歴専用 Source Guard 4件は現行アクティブ範囲外の既知失敗であり、PASS・解決済みとして数えない。

<!-- PHASE180_FINAL_CLOSEOUT_20261203 -->

## Phase 180 — 既存完成証明と公開表示の再検証（2026-12-03）

Phase 180 は新しい群の数学的完成を主張しない。自由部分と2-primary（2一次成分）を対象とする既存の正規証明経路を再測定した。測定座標 $(n,k)$ は次の33件である。

- $n=2$：$k=1,2,3,4,5,6,7$
- $n=3$：$k=1,2,3,4,5,6,7$
- $n=4$：$k=3,4,5,6,7$
- $n=5$：$k=3,4,5,6,7$
- $n=6$：$k=4,5,6,7$
- $n=7$：$k=6,7$
- $n=8$：$k=6,7$
- $n=9$：$k=7$

内訳は非安定 $k\le7$ の28群、安定基点 $\pi_{14}^8,\pi_{16}^9$ の2群と、追加安定回帰 $\pi_4^3,\pi_8^5,\pi_{10}^6$ の3群。33群で `generic-complete-proof`、型付き登録群との一致、信頼境界通過を確認した。延べ証明段階553、モデル出典161、公開本文非空行359。未解決 Goal、対象群の直接 GIVEN、未使用公開引用は各0。R11F の型付き構造と引用所有・出典本文は全33群一致。R11G2 の証明モデル・公開 Markdown・Web 表示とも全33群一致。正規 Web 経路・数式文章分割も一致。先行 DB 群の適格な引用は目標群の直接 GIVEN とは異なる。

### 代表表示：$\pi_7^3$

既存の検証済み巡回群の持ち上げ証明で用いた生成元の像を R11G1 の共通合成 Renderer で表示する。出典は η-family 定義（Chapter V, i)）、Proposition 2.2、(5.3) に対応する公開引用 [R5], [R6], [R7] である。Lemma 5.7 などの既存の証明前提・出典も維持する。

$$
\begin{aligned}
H(\nu'\circ\eta_6)
&=H(\nu'\circ E\eta_5)\\
&=H(\nu')\circ E\eta_5\\
&=\eta_5\circ E\eta_5\\
&=\eta_5^2.
\end{aligned}
$$

$\pi_7^5=\mathbb Z/2\{\eta_5^2\}$ の生成元に達し、既に検証された単射性と合わせて R11G2 は次の説明を表示する。

$$H:\pi_7^3\to\pi_7^5\text{ は全射},\qquad H:\pi_7^3\xrightarrow{\cong}\pi_7^5.$$

$$\pi_7^3=\mathbb Z/2\{\nu'\circ\eta_6\}.$$

これは既存証明の代表的な表示記録であって全出典・全証明段階の再掲ではない。全射・同型の説明2行を加えても独立の ProofStep は追加しない。重複した結論行がない場合も、型付き証明と出典・表示位置を照合できるときだけ説明を投影する。

### 重複全射性の監査：$\pi_6^3$

現行証明の全射性ステップは $H:\pi_7^3\to\pi_7^5$ と $H:\pi_6^3\to\pi_6^5$ の異なる型付き写像である。後者は Δ が零写像であることと EHP 完全性から導出され、公開本文に1件表示される。同一写像の旧型 `TodaHopfInvariantSurjectiveStatement` を前提とする重複省略対象は0件である。R11G3 は旧省略規則の正常・拒否条件をテスト専用 Fixture に分離し、実際の現在の証明経路の検査と両立させた。出典・推論規則・対象群の結果を変更しない。

### 終了監査の境界

`PASS_PHASE180_CLOSEOUT_MEASUREMENT` の測定 summary SHA-256 `3a76f80f629966a609fa64509189b3a65f516bbb039a2e6c5cc8985260b836bc`。初回の Phase 末尾の全体 pytest は3843件成功・1件失敗（96.80秒）。R11G3R1 で旧合成表記のテスト1関数を訂正し、限定28件に合格した。修正後の現行アクティブ `tests/` 全体 pytest を1回再実行し、**3844 passed in 96.83s**（終了コード0）、測定 HEAD `533462636320f71ba21956377bc33894e488981c`、最終テスト HEAD `60e189766bddd1e4ee5177099c199fe6a4966160`（差分は検証済みのテスト1ファイルのみ。33群の測定を再利用）、stdout SHA-256 `791a5dd1578b1ac4bf705a9c099ca78a7da012a6e8de46c38a5d8381e452e0bb`、stderr SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`、JUnit XML SHA-256 `00c140ebd90bdc7e5e18801a0e54e8efa9238a78141c9d08aac0edfff421fcb7`。限定 pytest 52件の結果は別枠。履歴専用 Phase 174 Source Guard 4件は現行アクティブ範囲外の既知失敗であり、解決済み・PASS とはしない。全登録座標、全文献命題、全入力での正しさ、ブラウザ画素品質を認定しない。

<!-- PHASE181_FINAL_CLOSEOUT_20261204 -->

## Phase 181 — 完成証明の閲覧と先行群リンクの再検証（2026-12-04）

Phase 180 の33測定座標と同一の範囲（非安定28群、安定基点2群、追加安定回帰3群）を対象とする。自由部分と2-primary（2一次成分）の既存証明を変更せず、新たな数学的完成群を主張しない。R5 は全33群の実 GET を実行し、正規型付き結論、信頼境界、延べ553 ProofStep、161出典、非空の公開本文359行（証明終了記号を含む）を確認した。未解決 Goal・対象群の直接 GIVEN・未使用引用は各0。R1 基準の旧公開経路と現行の Markdown・引用所有情報・Web 表示行等は完全一致した。

### 先行群の閲覧例

安定基点の既存結論は

$$\pi_{16}^{9}=\mathbb Z/16\{\sigma_9\}.$$

その引用 R4（ProofStep index 7）は先行 DB の型付き結果

$$\pi_{14}^{7}=\mathbb Z/8\{\sigma'\}$$

を参照する。カタログの $(n,k)=(7,7)$ への閲覧リンクは `/?n=7&k=7#group-proof-heading`。閲覧時に正規探索を再実行して現在の型付き登録結果と照合し、既存の信頼境界を通過した結果を表示する。元の証明に先行群の証明木を再帰展開することはない。

別の既存結論

$$\pi_{15}^{8}=\mathbb Z\{\sigma_8\}\oplus\mathbb Z/8\{E\sigma'\}$$

では引用 R2 が同じ完成群 $\pi_{14}^{7}$ へのリンクを持つ。引用 R3 の $\pi_{15}^{15}=\mathbb Z\{\iota_{15}\}$ は今回のカタログ測定範囲外なのでリンクを持たない。これは数学的未完成の宣言ではない。リンクは閲覧用であり、証明の新規前提ではない。既存の引用番号、証明本文、結論は維持する。

### 測定結果と境界

先行 DB 引用対応52件のうち、型付き結論と完成群の対応が確認された35件（異なる行先24群）をリンクする。17件は測定範囲外。全33群について探索と信頼境界を各1回、計33回確認した。R5 基準 HEAD `04a23899559f6e712121a7a85efc8a2411315f94`、検証 HEAD `b684168e25a5c24262b6a26f793266824b6eaafa`、Gate `PASS_PHASE181_R5_CLOSEOUT_VERIFICATION`。R5 summary SHA-256 `371952af4263603d82df0543766c0bdd0e84172c997c82085c8442f28cd05eab`、JUnit XML SHA-256 `59a06ff83844b9c89647f3d58f108080a6707e332fa178da44b97ffb04bc5f35`。現行アクティブ `tests/` 全体 pytest 3890件合格（287.28秒、失敗・エラー・スキップ0）。既存の先行 DB 採用規則は維持する。全登録群・全文献命題・全入力の独立数学検証を認定せず、過去の別測定範囲を自動的にカタログに加えない。

<!-- PHASE182_FINAL_CLOSEOUT_20261215 -->

## 2026-12-15 — Chapter V, Lemma 5.2 の条件付き証明と共通基盤の記録

### 命題と適用範囲

$i$ を正の整数とする。局所仮定は

$$\alpha\in\pi_i(S^3),\qquad 2\alpha=0,\qquad \beta\in\{\eta_3,2\iota_4,E\alpha\}_1.$$

現行の型付き証明で確認した四結論は次のとおりである。

$$H(\beta)=E^2\alpha,$$
$$2\beta=\eta_3\circ E\alpha\circ\eta_{i+1},$$
$$\beta\in\pi_{i+2}^3,$$
$$\Delta(E^2\alpha)=0.$$

これは局所仮定に依存する命題であり、任意の具体的な群構造を直接 GIVEN として登録するものではない。`\pi_i(S^3)` の通常のホモトピー群と Toda の群所属を区別する。Corollary 3.7 は先行文献の引用のみで、独立証明の完成は主張しない。

### 検証済み証明の概要

Hopf 値は Toda の Proposition 2.6、η-family の定義、(5.1)、Lemma 4.5、Proposition 5.1 等に基づく。$2\alpha=0$ を用いて符号の不定性を処理する。二倍元については Toda bracket の変換と代表元・不定性の条件を検証し、添字の場合分けを保持する。二倍元の結論から四倍元が零となることを用いて2一次成分への所属を得る。最後に EHP の完全性と Hopf 値の等式から $\Delta(E^2\alpha)=0$ を得る。これは証明の概要であり、完全な検証済み木と各型付き前提を置き換えるものではない。

C4E の実測モデルは223段階、四根（0始まり索引35、88、146、222）、13引用、局所仮定3件。Web の結論表示は上記4件であり、表示番号と内部モデル索引を区別する。引用 locator は実測順に Proposition 2.6、Chapter V, i)、(5.1)、Lemma 4.5、Proposition 5.1、(2.1)、Proposition 4.2 (4.4)、Proposition 1.3、Proposition 1.4、Corollary 3.7、Proposition 1.2、`LABEL lem:double-coset`、(4.3)。最後から2番目の locator は保存記録の表記のままとする。

`/statements?chapter=5&statement=lemma-5-2` では現行証明候補を検証し、共通 `ProofNarrativeModel` と Renderer を用いて表示する。完成カタログは検証の代替ではない。群構造と一般命題の共通基盤を使用し、単一根専用の引用付き Hopf 投影は四根の Lemma 5.2 に適用しない。個別投影の成立条件は証明データと区別する。

### 公開証明回帰と監査範囲

33群の従来の測定範囲（非安定28群、安定基点2群、追加安定回帰3群）は553段階・161引用・35先行群リンクを維持し、Lemma 5.2 を加えた34証明では776段階・174引用・35リンクである。これは延べ記録数であり、群や文献の全登録数ではない。C4D6B の $H(\nu'\circ\eta_6)$ 等式列圧縮と引用対応を維持し、C4E で21投影の効果、297過去入出力の一致、所有情報不整合0を確認した。表示の省略で数学的証明木を変更しない。

測定 HEAD `2a3c5124472d00c6cfbf1e94e8b2e552cdedebac`、最終テスト HEAD `220568afe9de7ce23146ca72fa0a418757a67218`。`PASS_PHASE182_R8R6DC8E3C6C4_FINAL_AUDIT`、`PASS_PHASE182_FULL_PYTEST_RERUN`。現行アクティブ `tests/` 4487件合格（553.97秒）。初回の3失敗・12セットアップエラーは R1 でテスト契約だけを訂正し、既存の数学的証明と本番 Renderer を変更せず解消した。証拠 ZIP SHA-256 `5d4c1791507337002a0610a3a38b636bd21ec0b19fd11ef42967d37a83036c7f`、JUnit XML `bb7edce01b1394ac3e9e6140e2fd76ef284a0dd4089d4d1bf68f98f17e641bdb`。Phase 174 の履歴固定 Source Guard 4件は範囲外・未解決。全入力・全文献命題の独立検証、8-stem の新規完成、Render デプロイを認定しない。
