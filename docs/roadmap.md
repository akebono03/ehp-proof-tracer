# EHP Proof Tracer ロードマップ

<!-- PHASE182_FINAL_CLOSEOUT_20261215 -->

## Phase 182 終了時の現在地（2026-12-15）

当初予定していた Render デプロイから作業範囲を変更し、Chapter V, Lemma 5.2 の条件付き証明を実装した。群構造命題と一般命題の共通 ProofResult、探索文脈、推論・検証、文章モデル・投影基盤を整備した。C4 Final Audit は33群＋Lemma 5.2 の34公開証明、776証明段階、174引用、35先行群リンクを確認。21投影の実測効果を維持、297過去入出力一致、実測所有情報不整合0。C4D の本番コード純削減31行。現行アクティブ `tests/` は R1 のテスト3ファイル修正後に4,487件合格（553.97秒、失敗・エラー・スキップ・新規除外0）。測定 HEAD `2a3c5124472d00c6cfbf1e94e8b2e552cdedebac`、テスト HEAD `220568afe9de7ce23146ca72fa0a418757a67218`。Phase 174 の履歴固定 Source Guard 4件は現行範囲外・未解決。新たな完成群は主張しない。

### 次 Phase の候補（未実装）

- 8-stem：Phase 181 時点の Phase 183 候補を引き継ぐ。$k=8$ の非安定登録群を `data/sphere.csv` と現行安定判定から列挙し、出典監査・現行探索から開始する。不足を出典、一般数学規則、探索接続、探索順、表示に分類する。必要な安定基点は別枠とし、実測で完成した群だけをカタログに追加する。
- Render 試験デプロイ：Phase 182 から延期した別枠の課題。現行 Python 依存関係、Flask 起動経路、データ・静的資産、公開設定を確認し、群・一般命題の閲覧経路を検証する。サービス費用と公開範囲はその時点で決定する。今回の終了処理でデプロイしない。
- 一般命題登録：Lemma 5.2 の共通基盤を再利用する。Corollary 3.7 の独立証明は未完了であり、引用済みを独立証明済みと扱わない。新たな命題の追加順序や必要な数学規則は個別の出典監査から決める。

上記の具体的な着手順・Phase 番号は次の計画決定時に確定する。本節は未実装の候補であり、次 Phase の実装を先取りしない。

### 残存技術課題

局所的な同一性・引用・消費側の探索、グラフ文脈の繰り返し取得、後段投影の型付き所有情報への移行を今後の必要性に応じて監査する。古い所有位置の再利用は避け、責務の異なる Hopf 投影・持ち上げ・定義省略・引用省略を一律に統合しない。Phase 180 の候補05/06/07は Phase 182 の関連実装との重複を再確認してから残存分を判断し、全面解消とは断定しない。

Source-first、First Successful Proof Search、唯一性検査なし、一般規則優先を維持する。全体 pytest は Phase 末尾にのみ実行し、失敗時は原因を分類・限定検証してから同じ全体範囲を再検証する。以下の Phase 181 時点の計画は歴史的記録であり、現在の優先順位は本節による。

<!-- PHASE181_FINAL_CLOSEOUT_20261204 -->

## Phase 181 正式終了後の計画（履歴、2026-12-04）

完成群カタログ、型付き先行群リンク、Completed Group Explorer、正規 GET 閲覧を実装・検証した。測定対象は非安定 $k\le7$ の28群、安定基点2群、追加安定回帰3群の計33群。完成群一覧33リンク、先行群引用35リンク（24異なる行先）、測定範囲外17件。33群の実 GET は探索・信頼境界通過各33回、553証明段階・161出典・359非空本文行を維持し、R1 との証明出力は完全一致。未解決 Goal・対象群の直接 GIVEN・未使用引用は各0。数学的完成群は追加していない。現行 `tests/` 全体 pytest は3890件合格（287.28秒、失敗・エラー・スキップ0）。検証 HEAD `b684168e25a5c24262b6a26f793266824b6eaafa`、`PASS_PHASE181_R5_CLOSEOUT_VERIFICATION`。R5 summary SHA-256 `371952af4263603d82df0543766c0bdd0e84172c997c82085c8442f28cd05eab`。

### 当時の Phase 182 計画 — Render への試験デプロイ（延期）

現行コード、Python 依存関係、Flask の起動経路、データファイル、静的資産、公開設定を確認した上で、必要な最小限のデプロイ構成を決定する。デプロイ後はトップ画面・Group query・完成群一覧・直接 GET・先行群リンク遷移・未完成表示を確認する。サービス公開範囲、費用、起動方法は実際の Render 仕様とユーザーの判断を踏まえる。数学的推論規則や証明本文をデプロイのために変更しない。今回の Closeout では Render への公開を実施していない。

### 当時の Phase 183 候補 — 8-stem の数学的証明構築（未着手）

`data/sphere.csv` と現行安定判定から非安定 $k=8$ の登録群を列挙し、Source-first（出典優先）の実探索・出典監査から開始する。未完成 Goal の不足を出典・一般数学規則・公開探索接続・探索順序・表示に分類する。必要な安定基点は別枠とし、実測で完成が確認された群だけをカタログへ追加する。将来 Phase の数学規則を先取りしない。

### 継続課題（未着手）

Phase 180 の R11G4 候補05/06/07は下記の履歴に記載のとおり未着手であり、現行33群に誤りが確認されたという意味ではない。測定範囲外の17引用（重複を除く12群）は未完成と断定せず、必要に応じて個別に再測定する。既存の定理・補題等の証明や出典をリンクで辿れる仕組み、依存関係の閲覧、定理・補題への問い合わせ機能は長期的な検討課題とする。Phase 181 は既存の先行群証明へのリンクに限定した。

今後も Source-first、First Successful Proof Search、唯一性検査なし、一般規則優先、共通の検証済み証明木 → `ProofNarrativeModel` → Renderer → Web を維持する。全体 pytest は各 Phase の末尾のみ。本節および以下の過去のロードマップは履歴として保持し、現在の優先順位は冒頭の Phase 182 節による。

<!-- PHASE180_FINAL_CLOSEOUT_20261203 -->

## Phase 180 正式終了後の計画（履歴、2026-12-03）

Phase 180 は既存証明の監査・統合を実施した。非安定 $k\le7$ の28群、6・7-stem 安定基点2群、追加安定回帰3群を再計算し、全33群で完成証明、Trust Boundary（信頼境界）通過、型付き登録結果との一致を確認した。未解決 Goal、対象群の直接 GIVEN、未使用公開引用は各0。モデルの証明段階延べ553、出典延べ161、公開証明本文359行。R11F の数学的構造、R11G2 の公開表示とも33群一致。R11G3 の限定 pytest は52件合格。R11G4 の静的分類は51ソース・20候補、未分類0、現行範囲の必須追加修正0である。新たな8-stem の完成群は主張しない。

初回の Phase 末尾の全体 pytest は3843件成功・1件失敗（96.80秒）。R11G3R1 で旧合成表記のテスト1関数を訂正し、限定28件に合格した。修正後の現行アクティブ `tests/` 全体 pytest を1回再実行し、**3844 passed in 96.83s**（終了コード0）。測定 HEAD `533462636320f71ba21956377bc33894e488981c`、最終テスト HEAD `60e189766bddd1e4ee5177099c199fe6a4966160`（差分は検証済みのテスト1ファイルのみ。33群の測定を再利用）。測定 summary SHA-256 `3a76f80f629966a609fa64509189b3a65f516bbb039a2e6c5cc8985260b836bc`、stdout SHA-256 `791a5dd1578b1ac4bf705a9c099ca78a7da012a6e8de46c38a5d8381e452e0bb`、stderr SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`、JUnit XML SHA-256 `00c140ebd90bdc7e5e18801a0e54e8efa9238a78141c9d08aac0edfff421fcb7`。旧 Phase 174 履歴専用 Source Guard 4件は現行アクティブ範囲外の既知失敗のまま保持する。

### Phase 180 時点の次の開発候補（履歴）

8-stem の非安定登録群を `data/sphere.csv` と現行の安定判定に従って列挙し、Source-first（出典優先）の実探索・出典監査から始める。未完成 Goal の不足を、出典・一般数学規則・公開探索接続・探索順序・表示に分離する。必要な安定基点は別枠とする。Phase 181 の具体的な実装対象や作業順はこの Closeout では確定しない。

### R11G4 から引き継ぐ安全性強化候補（未着手）

1. 候補05：`phase168_r3_27_typed_statement_projection.py::element_tex()` の旧 η 2因子 fallback と共通型付き合成・累乗処理を照合する。添字・装飾だけでなく定義域・終域の接続を検査し、異常入力に対する回帰テストを整備する。
2. 候補06：同ファイル `typed_sentence()` の GeneratorImage 零像表示で左右を個別描画する処理を監査し、合成式全体の共通描画と演算子の優先順位・混合累乗表記を整合させる。
3. 候補07：`toda_human_readable_renderer.py::_toda_public_eta_composition_factors()` に関連する公開生成元 Renderer の η・ν-family 累乗 fallback を監査し、型付き接続の検査強化を検討する。因子収集自体を描画責務と混同しない。

これらは静的監査で特定した将来課題であり、現行33群の誤りが確認されたという意味ではない。着手時は現行コード・関連テストを確認し、既存表示の回帰を防ぐ。次 Phase の開始時点で数学的対象との優先順位を決める。

Source-first、First Successful Proof Search（最初の成功で終了）、唯一性検査なし、一般規則優先、共通の検証済み証明木 → `ProofNarrativeModel` → Renderer → Web を維持する。対象群を直接 GIVEN にしない。全体 pytest は各 Phase の末尾にのみ実施する。高次安定座標や全文献命題を一括で認定しない。以下の過去の計画も履歴であり、現在地は冒頭の Phase 181 節を優先する。


<!-- PHASE179_FINAL_CLOSEOUT_20261201 -->

## Phase 179 正式終了時の現在地（履歴・2026-12-01）

Phase 179 の7-stem 非安定7群と6・7-stem 安定基点2群は、公開探索で全9件 `generic-complete-proof`。型付き登録結果と一致、Trust Boundary 通過、未解決 Goal 0、目標群の直接 GIVEN 0。根祖先102段階（INFERENCE 64、GIVEN 38）、モデル出典延べ38件。

Phase 178 から持ち越した $\pi_{14}^8=\mathbb Z/2\{\nu_8^2\}$ と、7-stem の安定基点 $\pi_{16}^9=\mathbb Z/16\{\sigma_9\}$ はいずれも完成した。7-stem の非安定範囲 n=2〜8 は全7群完成。Phase 178 で測定した非安定21群の記録はそのまま保持する（Phase 179 で全21件を再測定したわけではない）。

7-stem の登録30座標のうち、今回測定したのは非安定7件と安定基点1件である。n=10 以降の登録安定22件の個別証明測定は未実施であり、今回の Gate で独立した完成件数に含めない。奇数一次成分・全登録座標・全文献命題の全面検証は対象外である。

Phase 末尾の現行アクティブ `tests/` 全体 pytest は1回実施し、**3546 passed in 59.29s**（終了コード0）。HEAD `8acd1e9d7a2cb4ba0c8f3862e0054daa0e3002e1`。測定 report SHA-256 `ac13cd8ad9141e7a90187321a37456ee7722160889f1e5847e4cd42598b1b83d`、stdout SHA-256 `a1af0b6104e976559394db2b7952b04fff24f3407301a578df590b553dee3023`、stderr SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`、JUnit XML SHA-256 `092ee196ad33f8e9672aabddef2e8a92835ec17829d916427a6e226afee40d10`。旧 Phase 174 履歴専用 Source Guard 4件は範囲外の既知失敗のままであり、今回の PASS に含めない。

### Phase 179 時点の次工程候補（履歴：Phase 180 は実際には監査・統合を実施）

8-stem の非安定登録群を `sphere.csv` と現行安定判定に基づき列挙し、まず Source-first（出典優先）の実探索・出典監査を行う。未完成 Goal の不足を、出典・数学規則・公開探索への接続・探索順序・表示のどこにあるか区別する。必要な安定境界は別枠で扱う。今回の Closeout では将来の数学規則・GIVEN・専用 Narrative を追加しない。

First Successful Proof Search（最初の成功で終了）、唯一性検査なし、共通 Verified Proof Tree → `ProofNarrativeModel` → Renderer → Web を維持する。全体 pytest は各 Phase の末尾にのみ実施する。以下の旧節にある「未完成」「次 Phase」は各時点の履歴であり、最新状態は本節を優先する。

<!-- PHASE178_FINAL_CLOSEOUT_20261127 -->

## Phase 178 正式終了時の現在地と Phase 179 の境界（履歴）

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

CSV の重複除去後の831座標（$n\ge2,k\ge0$）について、現行安定判定 `is_in_toda_stable_range`（$n\ge k+2$）に従い、$k\le6$ の非安定群21件を測定した。各 stem の件数は1、2、3、4、5、6。全21件 complete、Open Goals 0、未完成・未測定0件。安定群313件および将来の非安定群497件は一括探索対象外。安定境界 $\pi_{14}^8=\mathbb Z/2\{\nu_8^2\}$ は別枠の観測で `generic-partial-proof`、Open Goals 8、対象 GIVEN 0。Phase 179 に持ち越す。全831座標または文献全命題の独立検証を認定しない。

測定時 HEAD `c3e873b8c5fe5b69c895a48d0c55bad759b7f107` にて現行アクティブ `tests/` の全体 pytest を Phase 末尾に1回実行し、**3546 passed in 54.95s**（終了コード0）。別枠の限定 pytest は 189 件 PASS（訂正済み R4C 全6件を含む）。全体 stdout SHA-256：`4d8f2852c9ff59ea60ebe07f19fd3f86b0e112cd47c1b89b4a79adfe4bcda2bd`、stderr SHA-256：`e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`、JUnit XML SHA-256：`c11f1f8b1d9f5aa754140be7719616c577ca9c902b49f8e590039e1848478af8`。測定 report SHA-256：`96a8e35ca5547b7d7b0bc29b6fbe52565deecfa5e5a28bab402858e35e1ce5f2`。最終文書 Gate は実測記録を再利用し、pytest・再探索を行わない。旧 R4C の出典条件を独立した Proposition 4.4 直前の Hopf 分解、Proposition 4.2、(5.1)、文献順序と証明木再検証に訂正し、全6テスト PASS を確認した。これとは別の Phase 174 履歴専用 Source Guard 4件は現行範囲外の既知失敗として維持し、再実行・解決・PASS 計上していない。

Phase 179 は $k=7$ の非安定登録群の Source-first 監査から開始する。Lemma 5.14 による $\sigma_8$ の存在と (5.15) の分解を型付きの独立した出典・前提として監査し、$\pi_{14}^8=\mathbb Z/2\{\nu_8^2\}$ の証明への接続を検討する。後続の出典を先行目標に循環使用しない。R27 では (5.15) と Lemma 5.14 が archive に存在するが必要な型付き GIVEN が未接続であり、既存の Proposition 4.4 直前の分解の単射規則は n=4 に限定されていることを確認した。今回の Closeout では新規の数学規則や将来 Phase の機能を先取りしない。

今後の終了測定も開発済み stem までの非安定登録群を対象とし、安定群の一括再探索と将来の非安定群の探索を行わない。必要な安定境界の個別監査は別枠に記録する。全体 pytest は Phase 末尾に実施する。


<!-- PHASE177_FINAL_CLOSEOUT_20261126 -->

## Phase 177 正式終了時の計画（履歴）

選定目標 $(n,k)=(5,5)$：

$$
\pi_{10}^{5}=\mathbb Z/2\{\nu_5\eta_8^2\}.
$$

`generic-complete-proof`、証明木43段階（INFERENCE 35、GIVEN 8）、出典8件、先行 DB 結果4件、Open Goals 0、対象結論の直接 GIVEN 0。R18 限定 pytest 101件 PASS。公開の型付き参照探索、Trust Boundary（信頼境界）、Narrative（証明表示）を確認した。

CSV の重複除去後の831座標（$n\ge2, k\ge0$）のうち、現行安定判定 `is_in_toda_stable_range`（$n\ge k+2$）に従い、$k\le5$ の非安定登録群15件を監査し、15件すべて complete、Open Goals 0、未完成・未測定0件。k=1,2,3,4,5 の非安定群は各1,2,3,4,5件。k=5 の登録6群（安定範囲1群を含む）も初回実測ですべて complete。安定群313件は既存完成方針に従い R1 の個別探索対象外、将来の非安定群503件も対象外。初回は75座標まで探索したが、全831群の完成を認定しない。安定群313件すべてを今回再検証したとは主張しない。

現行アクティブ `tests/` の全体 pytest は HEAD `70d3ba540adebe96ada08728d045c1153e7e919a` で1回実行し、**3546 passed in 40.59s**（終了コード0）。stdout SHA-256：`c4ae4d18ff61978278a266ff55e3a9acd88ef56b517f6997cfba2c9179ded572`、stderr SHA-256：`e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`。範囲修正 R1 report SHA-256：`adcb8904e39bc801bc6d03f626e4c009a5a406a9bb86897a89100bd0dee60e96`。初回は全体 pytest 成功後、過大な登録群探索中の KeyboardInterrupt により終了 Gate が FAIL となった。R1 は非安定群8件の既存観測を再利用し、不足7件のみ探索した。全体 pytest は再実行していない。最終文書 Gate でも再探索・再テストしない。歴史的な Phase 174 Source Guard 4件は現行範囲外の既知失敗として残し、再実行・解決・PASS 計上していない。

次の Phase 178 は $k=6$ の非安定登録群の Source-first 監査を開始候補とする。現行コード・出典・未完成 Goal の確認後に対象を確定し、今回新規規則や将来 Phase の機能を追加しない。以後の Closeout は開発済み stem までの非安定登録群を対象とし、安定群は個別再探索せず、将来の非安定群も対象外とする。取得済み実測を再利用し、全体 pytest は Phase 末尾にのみ実行する。


<!-- PHASE176_FINAL_CLOSEOUT_20261125 -->

## Phase 176 正式終了時の計画（履歴）

選定目標 $(n,k)=(3,5)$ は $\pi_8^3=\mathbb Z/2\{\nu'\eta_6^2\}$、`generic-complete-proof`、Open Goals 0。証明木62段階（INFERENCE 51、GIVEN 11）、内部出典10件、共通 Narrative 本文18行・表示出典9件を確認した。Phase 175 の k=4 登録6群の終了記録は履歴として維持する。

次 Phase は残る k=5 登録群の完成・未完成状態と出典・型付き前提の不足を監査してから選定する。この段階で特定の追加目標や将来機能の実装を確定しない。DB 上の群構造と証明の完成を区別する。既に証明済みの群を先行結果として利用する場合は出典と順序を検証し、不要な再証明をしない。Source-first、First Successful Proof Search、唯一性検査なし、一般規則と共通 Renderer の方針を維持する。

R2 で修正後の現行アクティブ `tests/` 全体 pytest を1回実施し、成功を確認した。HEAD `7b4e071b735d8c309c2155c04c96869e7e774bdb`; pytest `3546 passed in 41.33s`; stdout SHA-256 `a85672383551328c0752687200efacf8ff2cd95bd46da5ba61f85ac5663846b9`; stderr SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.

旧 Phase 174 の固定 HEAD・関数スナップショット依存 Source Guard 4件は、現行アクティブ範囲外の既知失敗として残す。今回再実行・解決・PASS 計上していない。任意の球面ホモトピー群、5-stem 全体、全文献命題の独立検証を認定しない。

初回 Closeout（HEAD `471d79109d3054b088c7f910372b5f4f6cd5efa1`）は、混入した旧 Phase 77 テストの import エラーで収集時に停止した（終了コード2）。R1 は混入4ファイルを `.py.txt` として保存し、現行テストの合格条件や除外方針を変更せず、限定5件 PASS、3546件の収集成功を確認した。R2 は修正後の現行全体テストを実行した。初回 stdout SHA-256 `41156466594bef2736fac8d1fe0f5ae43203e7c997a08d1ec5aca1cf40320b22`、stderr SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`。初回失敗記録と R1 収集記録を成功した終了記録とは別に保持する。

R2 は修正後の全体 pytest に合格したが、文書生成・適用時の Windows PermissionError により終了 Gate は FAIL となった。R3 は保存済みの R2 合格証拠を検証し、全体 pytest を再実行せず主要5文書の全文更新を復旧した。R2 の失敗記録は変更せず保持する。R2 report SHA-256：`5b41bc648eaa9c2bfddba380b090e4a2349ff36721d0d3dbb94d0edfa6c784e9`。


<!-- PHASE175_R4R14R12_DOCS_20261119 -->

## 履歴：Phase 175 R4R14R12 時点の終了工程（2026-11-19）

登録された k=4 の6群について、R4R14R11 により当初未完成の3群 `(3,4),(5,4),(6,4)` もすべて `complete`／Open Goal 0 件であることが確認された。R4R14R10 は $\pi_{10}^{6}=0$ の14ステップ・出典4件の証明木を監査済み。これは Phase 175 の数学的対象に関する到達点であり、Phase の正式終了ではない。

**終了前に残る義務：** (1) 旧 Phase 174 Source Guard 4件の歴史的な固定条件と現行 HEAD でのテスト運用を区別し、既知失敗を隠さない。(2) `.pytest_cache` の追跡差分がある場合は数学的コード変更と混同せず、ユーザーの変更を無断で破棄しない。(3) 主要5文書の全文出力・内容・Git 差分を確認する。(4) Phase 175 の末尾に限り全体 pytest を実行し、失敗時は証拠を保全する。(5) 最終 Gate で実測結果、Reference、出典の属性、変更ファイルを審査して正式 Closeout 可否を決める。

**次 Phase の境界：** k=4 の登録対象外の群、未完成の記名生成元 Goal、文献全件の独立数学検証、Phase 176 の新機能は今回先取りしない。Source-first、共通 Verified Proof Tree → ProofNarrativeModel → Renderer → Web、および First Successful Proof Search を維持する。





この文書は**今後の機能依存関係と Phase 順序**を記録する。



過去の実装履歴は `docs/development_log.md`、現在の設計は `docs/design.md`、代表的な証明記録は `docs/proof_records.md` を参照する。



---



# 1. 現在地



標準 group query:



```text

n,k

→ query-domain classification

→ foundational specialization

→ standard production repository

→ TodaGroupQuery

→ direct known-group lookup

→ concrete proof recovery

→ 必要なら theorem-specific stable specialization

→ TodaGroupResult

→ structured presentation

→ report

```



group-result proof:



```text

TodaGroupResult

→ existing proof_step / source_entry

→ recursive provenance

→ depth-limited replay

→ TodaGroupProofPresentation

→ Trace / Outline / Narrative

→ human-readable Narrative labels

→ theorem-specific natural Narrative blocks

→ shared presentation primitives

→ CLI / Web

```



operation query:



```text

query

→ direct lookup

→ direct miss

→ exact theorem-specific handoff

→ presentation

→ query-proof

```



基本境界:



```text

direct lookup first

limited theorem-specific handoff != general query inference

query != general evaluator

GROUP_MEMBERSHIP != general membership evaluator

group containment != operation result

LOOKUP_MISS != evaluator required

stable specialization != general AST substitution

concrete proof recovery != arbitrary theorem mining

negative stem input != negative homotopy group definition

pi_0 information != ordinary group result

Web UI != new mathematical engine

depth control != new proof search

candidate selection != theorem ranking

group-result replay != generator lookup

group-result replay != theorem search

proof narrative != new proof

Narrative deduplication != proof graph deletion

Narrative label != theorem fact

Narrative semantic role != theorem fact

presentation primitive != proof semantics

theorem-specific Narrative != generic theorem synthesis

```



---



# 2. 完了済み機能



## Phase 90–111



```text

Toda group query / normalization

EHP / proof provenance

reporting

generator exploration

recursive proof scope

applicability discovery

qualified execution

known-group identity

indexed sigma specialization

show-proof

operation query / query-proof

3-term top-level composition query

replay --depth

```



## Phase 112–115



```text

real workflow pressure audit

symbolic sigma_n → TodaGroupQuery integration

E(nu_5)=nu_6 handoff

E(sigma_11)=sigma_12 handoff

```



## Phase 116–125



```text

Flask / KaTeX Web UI

group query

operation query / query-proof

generator show-proof

generator explore

generator explore-proof

generator explore-applicable

generator execute

workflow navigation

```



## Phase 126–129



```text

proof-scope / applicability / executable relevance separation

operation-query capability pressure audit

E(nu_5 o eta_8)=0 handoff

E(nu_prime) membership semantics

E nu' in pi_7^4 handoff

GROUP_MEMBERSHIP result classification

```



Phase 129 final:



```text

9268 passed in 569.71s (0:09:29)

```



## Phase 130



```text

low-dimensional query recovery

stem 1 eta specialization

stem 2 eta^2 specialization

stem 3 nu specialization

stem 4 Prop.5.8 zero specialization

stem 5 Prop.5.9 concrete + zero specialization

stem 6 Prop.5.11 nu^2 specialization

k=0 diagonal Z{iota_n}

n=1 higher groups zero

negative stem acceptance

positive below-diagonal connectivity zero

pi_0 boundary information

negative dimension out-of-domain information

pi16_9 = Z/16{sigma_9} concrete standard-query connection

stale CLI negative-k test correction

```



final:



```text

9308 passed in 577.02s (0:09:37)

```



Phase 130 完了。



## Phase 131



```text

group-result → ProofStep path audit

TodaGroupResultProofReplayStep

TodaGroupResultProofReplayResult

build_toda_group_result_proof_replay()

existing recursive provenance reuse

depth 0 / 1 / 2

ProofStep identity preservation

source_entry identity preservation

zero-group replay

connectivity-zero replay

CLI group-proof n k

CLI group-proof n k --depth N

Web group result → Show proof

Web proof depth 0 / 1 / 2

pi_0 / negative-dimensional domain-only result exclusion

existing generator show-proof semantics preservation

```



final:



```text

9333 passed in 583.64s (0:09:43)

```



Phase 131 完了。



## Phase 132



Phase 132 は group-result proof replay の presentation layer を拡張した。



完了内容:



```text

proof narrative capability audit

ProofStep.premises edge semantics confirmation

TodaGroupProofPresentation

deterministic Outline

deterministic Narrative

safe statement / rule / type fallback

shared dependency Narrative deduplication

CLI group-proof --mode trace|outline|narrative

Trace default preservation

shared --depth semantics

Web Trace / Outline / Narrative selector

Web KaTeX preservation

proof graph non-mutation

repository non-mutation

```



final:



```text

9392 passed in 587.98s (0:09:47)

```



Phase 132 完了。



## Phase 133



Phase 133 は post-Phase-132 workflow pressure から Narrative readability を選択した。



完了内容:



```text

representative Narrative readability audit

shared dependency 再参照文面の整理

premise 1件 → このことから

premise 2件以上 → これらから

代表 aggregate statement の human-readable label

低次元 / nu-family / Proposition 5.11 / Proposition 5.15 / sigma-family label

sigma 系 bridge / branch 表現の最終日本語化

representative five-group depth 1 / 2 final audit

```



代表監査:



$$

\pi_6^3,\quad

\pi_8^5,\quad

\pi_{10}^4,\quad

\pi_{12}^5,\quad

\pi_{16}^9

$$



```text

Internal wording audit

→ 0件



Old / awkward Narrative wording

→ 0件

```



final:



```text

9403 passed in 605.52s (0:10:05)

```



Phase 133 完了。



## Phase 134



Phase 134 は Narrative を代表的な数学的証明として自然に読める形へ改善し、その後 presentation-only 共通化を行った。



代表3例:



$$

\pi_6^3=\mathbb Z/4\{\nu'\},

$$



$$

\pi_8^5=\mathbb Z/8\{\nu_5\},

$$



$$

\pi_{15}^{8}

=

\mathbb Z\{\sigma_8\}

\oplus

\mathbb Z/8\{E\sigma'\}.

$$



完了内容:



```text

pi_6^3: order / membership / group-structure Narrative

pi_8^5: nu_5 order / boundary / quotient Narrative

pi_15^8: Proposition 4.4 transport Narrative

TARGET / REFERENCE / DEFINITION / BOUNDARY / DERIVED fact roles

ORDER / MEMBERSHIP / GROUP_STRUCTURE / OTHER block roles

Narrative document shell commonization

REFERENCE block assembler

display-math presentation primitive

completed-boundary presentation primitive

final-conclusion presentation primitive

three-example cross audit

Phase-specific helper / hardcode re-audit

completion audit

```



維持した境界:



```text

presentation commonization only

!= theorem logic generalization

!= generic multi-generator proof synthesis

!= generic direct-sum theorem synthesis

!= new proof search

```



final focused regression:



```text

40 passed in 5.78s

```



final repository-wide regression:



```text

9495 passed in 282.46s (0:04:42)

```



Phase 134 完了。



---



# 3. standard-query coverage through stem 7



```text

k < 0

→ target dimension に応じて connectivity zero / pi_0 info / out-of-domain



k = 0

→ Z{iota_n}



k = 1

→ eta family



k = 2

→ eta^2 family



k = 3

→ nu family



k = 4

→ Prop.5.8 family / zero branch



k = 5

→ Prop.5.9 family / zero branch



k = 6

→ nu^2 family



k = 7

→ sigma family

```



具体的定理 branch がある場合は generic specialization より既存 concrete proof を優先する。



---



# 4. 現在の proof access



generator 起点:



```text

generator

→ known-group identity

→ show-proof

```



group query 起点:



```text

n,k

→ TodaGroupResult

→ replay

→ Trace / Outline / Narrative

→ CLI / Web

```



operation fact 起点:



```text

query

→ selected operation fact

→ query-proof

```



これらは同じ `ProofStep` / provenance infrastructure を利用する。



---



# 5. Phase 135–137 presentation cleanup



Phase 135 は Web Narrative の display / inline math presentation を監査し、既存 KaTeX 経路を Narrative に適合させた。



Phase 136-2 は



$$

\pi_6^3=\mathbb Z/4\{\nu'\}

$$



の Narrative を数学的依存関係に合わせて再構成した。



Phase 137 は Phase 136-2 closure audit で確認した Web presentation-only pressure を修正した。



完了内容:



```text

Group query の \pi_{n+k}^{n} を static KaTeX へ接続

窶・ separator 6か所を em dash へ復元

operation / generator input syntax examples は plain text 維持

Phase 137-2 focused: 3 passed

Phase 137-3 related Web regression: 56 passed

Phase 137-4 manual Web verification

Phase 137-5 documentation update

main docs display math → GitHub-friendly $$ blocks

```



境界:



```text

static math display → KaTeX

query / generator input syntax examples → plain text

Web presentation cleanup != mathematical semantics change

Web presentation cleanup != parser change

documentation delimiter cleanup != mathematical content change

```



Phase 137 final の repository-wide regression は Phase-final step で実行する。



Phase 137 完了後の次段階は Phase 138 capability audit とする。



候補:



```text

未対応群への theorem-specific Narrative 拡張

Web workflow の次の実利用 pressure

operation query の残存 concrete pressure

stem 8 以降の coverage

```



事前に優先順位を固定せず、現行 workflow の監査結果から選ぶ。



---



# 6. 残存数学 pressure



```text

H(nu_5)

→ DEFER

→ element-level H proof support の再監査が必要



Delta(nu_prime)

→ DEFER

→ element-level Delta proof support の再監査が必要



H(sigma_11)

→ DEFER

→ sigma_11 Hopf transport / proof support の再監査が必要



Delta(sigma_11)

→ DEFER

→ concrete Delta proof / EHP window support の再監査が必要

```



---



# 7. proof presentation の今後の候補



Phase 132–134 で以下は実装済み。



```text

Trace

Outline

Narrative

shared-dependency Narrative dedup

shared-dependency natural reuse wording

human-readable aggregate statement labels

natural theorem-specific Narrative blocks

fact-role / block-role classification

Narrative document shell

REFERENCE block assembler

display-math / boundary / conclusion presentation primitives

CLI mode selection

Web mode selection

KaTeX rendering

```



今後の改善候補:



```text

未対応 theorem-specific Narrative の追加

より広い representative group の Narrative audit

Phase 番号付き generic helper の rename-only cleanup

rich graph visualization

```



ただし実利用 pressure が確認されるまで実装しない。



---



# 8. 先取りしないもの



```text

general E evaluator

general H evaluator

general Delta evaluator

general membership evaluator

arbitrary recursive containment → operation result

general target-zero evaluator

general operation-query grammar

general symbolic AST substitution

arbitrary theorem mining from proof scope

new theorem ranking

automatic best-target selection

general premise-component dependency engine

unbounded proof search

free-form provenance-free proof generation

generic multi-generator theorem synthesis

generic direct-sum theorem synthesis

```



---



# 9. test / backup 運用



Phase 完了時:



```powershell

python -m pytest tests -q

```



backup は repository 外へ保存する。



repo 内 backup に copied `test_*.py` を置かない。



最新 full regression:



```text

9517 passed in 575.31s (0:09:35)

```



---



# 10. 長期保留



```text

semantic theorem ranking

semantic executable-target ranking

automatic best-target selection

general premise-component dependency engine

general operation-query grammar

general E/H/Delta evaluator

general membership evaluator

general target-zero evaluator

general Toda bracket solver

coset / indeterminacy computation

proof-cost optimization

producer ranking

unbounded backtracking

persistent cache / parallelization

repository snapshot / versioning

rich graph proof visualization

odd-primary integration

all-primary ordinary sphere-homotopy calculation

authentication

database persistence

deployment automation

rich SPA architecture

```



---



# 11. 完了判断原則



```text

既存数学を先に再利用する

direct fact を上書きしない

新しい theorem root を不要に作らない

provenance を失わない

一般 evaluator を必要性なしに作らない

parser を需要なしに一般化しない

generic specialization より concrete proof を優先する

focused regression で境界を固定する

CLI / Web manual integration で表示境界を確認する

repository-wide regression で Phase を閉じる

```



# Phase 144 完了後のロードマップ



## 現在地



Phase 144 完了。



確定した基盤:



```text

group result

→ existing ProofStep provenance

→ replay / complete replay

→ presentation graph

→ semantic sidecar

→ argument / block structure

→ proof chains / contributions

→ contribution-aware generic Narrative

```



Phase 144-6 R25-30-R3 で ownership / argument-boundary classification を current gate として

確定した。



current six-group boundary:



```text

selected=192

participating=35

detached=157

detached_insertable=3

missing=0

```



`detached_insertable=3` は boundary leak として修正対象にしない。



また、$\pi_{15}^8$ / $\pi_{16}^9$ などで確認した巨大な proof-subtree 再展開は

result-reuse problem として分離済みであり、Phase 144 の未完了事項とはしない。



Phase 144 closure evidence:



```text

canonical repository-wide:

10298 collected

10273 passed

25 failed

2321.20s (0:38:41)



historical R5-39..43 snapshot maintenance:

66 passed in 1308.82s (0:21:48)

```



25 failures は historical fixed-count / completion snapshots に限定され、production renderer

を変更せず structural invariant へ maintenance した。maintenance 後の whole suite は

再実行していないため、未観測の全PASS件数は記録しない。



## Phase 145 — 完了



Phase 145 の目的は次の default presentation change に限定した。



```text

group-proof default mode

trace → narrative



group-proof default depth

→ 2

```



CLI / Web の default を Narrative + depth 2 に変更し、explicit user selection の

Trace / Outline / Narrative および depth 0 / 1 / 2 は維持した。



Phase 145 では次を実装していない。



```text

result-reuse の一般化

ownership model の追加変更

新しい semantic statement type の先回り実装

新しい theorem fact

新しい proof search

general E/H/Delta evaluator

```



repository cleanup 後に canonical test import dependency を修復し、mixed import style

に対する test-only compatibility layer を追加した。



最終 repository-wide regression:



```text

10303 passed in 2375.31s (0:39:35)

```



Phase 145 完了。



## Phase 146 — 完了: historical Narrative difference audit



Phase 146 は $\pi_6^3$ の current generic Narrative と historical Phase 136-2 Narrative を

比較し、一般化不足を root cause 単位に分類した。



Phase 146-7 では generic argument-purpose prose fusion を実装した。



Phase 146-8 / 146-9 は audit only。



Phase 146-9 の最終分類:



```text

12 visible difference families

→ 6 root causes

```



```text

RC1 Argument-method ownership

RC2 Recursive exactness evidence exposure

RC3 Contribution ownership / insertion ordering

RC4 Generic provenance / reason prose

RC5 EHP semantic naming

RC6 Final equation numbering / prose formatting

```



dependency order:



```text

RC1 → RC2 → RC3 → RC4 → RC5 → RC6

```



Phase 146 完了時点では $\pi_6^3$ public route gate を削除しない。



---



## Phase 147 — 完了: RC1 Argument-method ownership



Phase 147 は historical proof-purpose と current argument-method ownership の差を、

target-specific special case ではなく一般 ownership API で整理した。



完了内容:



```text

RC1-1 ownership boundary audit

RC1-2 minimal ownership API design

RC1-3 minimal ownership API implementation

RC1-4 ownership integration audit

RC1-5 final regression

```



確定した経路:



```text

Narrative Argument

→ existing method evidence

→ exactness method components

→ argument-owned primary exactness method

→ renderer

```



multi renderer は primary-method selection に ownership API を使用する。



旧 inline primary selector は multi renderer から除去した。



body / evidence handling 用の method evidence extraction は維持し、RC2 を先取りしていない。



$\pi_6^3$ では、



```text

establish_order

→ primary exactness method



establish_group_structure

→ a different primary exactness method

```



を確認した。



final regression:



```text

10314 passed in 2942.66s (0:49:02)

```



Phase 147 完了。



---



## 現在地: Phase 148 — RC2 Recursive exactness evidence exposure



## Phase 148 — RC2: Recursive exactness evidence exposure



目的:



primary method に吸収されない recursive exactness evidence のうち、main Narrative に

必要なものと補助 provenance を一般規則で区別する。



主対象:



```text

主要 exact-sequence window selection

auxiliary exactness suppression

exactness contribution duplication の RC2 部分

```



RC3 の contribution insertion ordering は扱わない。



---



## Phase 149 — RC3: Contribution ownership / insertion ordering



目的:



argument dependency narration と post-render contribution placement のずれを一般規則で解消する。



主対象:



```text

contribution duplication の RC3 部分

dependency order に沿った式配置

map-property chain placement

short exact sequence → group structure ordering

```



---



## Phase 150 — RC4: Generic provenance / reason prose



目的:



stored provenance から Reference と derived fact の関係を一般的に文章化する。



主対象:



```text

Reference section detail

[R#] → derived fact reason prose

definition reasoning prose

```



historical $\pi_6^3$ 専用の `[R#]` 文面は埋め込まない。



---



## Phase 151 — RC5: EHP semantic naming



目的:



exactness method の stored semantics から、適切な場合に



```text

EHP 完全列

```



という method family name を一般的に表示する。



単なる文字列置換ではなく semantic classification に基づく。



---



## Phase 152 — RC6: Final equation numbering / prose formatting



目的:



RC1〜RC5 後の final selected / ordered Narrative stream に基づき、equation numbering と

prose formatting を確定する。



RC6 を最後にする理由:



```text

equation numbering

→ selection / ordering の下流

```



したがって RC1〜RC5 より先に historical tag を固定しない。



---



## Phase 147〜152 共通原則



```text

1 Phase = 1 root cause

minimum general rule

target-specific special handling を作らない

future Phase の機能を先取りしない

focused regression で既存 proof を守る

whole suite は各 Phase の最後だけ

```



各 Phase の完了条件:



> 対象 root cause を concrete proof pressure に基づく最小一般規則で解決し、

> 既存 proof semantics と provenance を壊さない。



---



## 将来候補



RC1〜RC6 と独立した具体的利用圧が出た時点で個別 Phase として検討する。



```text

Narrative reference から既存証明への navigation

Web reference click → proof replay

7-stem 全体の proof-backed Narrative audit

result-reuse / already-established-result reuse

rich proof graph visualization

stem 8 以降の coverage

```



候補の並びは実装順を固定しない。



## 維持する数学的境界



```text

free part + 2-primary focus

odd-primary full integration は deferred

general E/H/Delta evaluator は未実装

general Toda bracket solver は未実装

unbounded proof search は未実装

theorem ranking は未実装

```



---



# Phase 148 完了後ロードマップ



## Phase 148 — 完了



RC2 `Recursive exactness evidence exposure` を完了した。



```text

RC1 Argument-method ownership

→ Phase 147 完了



RC2 Recursive exactness evidence exposure

→ Phase 148 完了

```



Phase 148 では proof provenance を削除せず、Narrative 本文への exactness evidence の

表示範囲だけを一般規則で制御した。



## Phase 149 — RC3 Narrative ordering



次 Phase は contribution ownership / insertion ordering

（寄与の所有と挿入順序）を扱う。



主要 pressure は、数学的説明の順序として



```text

method / short exact sequence

→ derivation

→ final group conclusion

```



と読むべき箇所で、final conclusion が method contribution より先に現れる場合があること。



Phase 149 では次を守る。



```text

RC2 exposure classification

→ 変更しない



proof graph

→ 変更しない



theorem facts

→ 追加しない



depth semantics

→ 変更しない



ordering / placement

→ 必要最小限の一般規則だけを追加

```



$\pi_6^3$ の historical prose を直接 special case として復元するのではなく、

Argument、transition、contribution ownership から導ける ordering rule を監査する。



## その後



Phase 146 の root-cause 順序を維持する。



```text

RC3 → RC4 → RC5 → RC6

```



- RC3: Contribution ownership / insertion ordering

- RC4: Generic provenance / reason prose

- RC5: EHP semantic naming

- RC6: Final equation numbering / prose formatting



下流の formatting を先に固定せず、selection / ownership / ordering の意味構造を先に確定する。



---



<!-- PHASE149_RC3_CLOSURE -->

# Phase 149 完了 — RC3 Narrative contribution ordering



Phase 149 / RC3 は完了。



目的:



```text

RC2 で表示対象になった evidence を

owner Argument の論証順に配置する

```



達成した一般規則:



```text

method

→ evidence

→ derivation

→ conclusion

```



代表6群の cross-group audit:



```text

pi_6^3:  ordering_ok=True

pi_8^5:  ordering_ok=True

pi_10^4: ordering_ok=True

pi_12^5: ordering_ok=True

pi_15^8: ordering_ok=True

pi_16^9: ordering_ok=True

AUDIT_RESULT=PASS

```



focused regression:



```text

57 passed in 10.85s

```



repository-wide final:



```text

﻿10416 passed in 1315.93s (0:21:55)

```



## 次の順序



Phase 146 で整理した残課題は引き続き次の依存順で扱う。



```text

Phase 150 / RC4

Generic provenance / reason prose



Phase 151 / RC5

EHP semantic naming



Phase 152 / RC6

Final equation numbering / prose formatting

```



Phase 150 では RC3 の ordering を再設計しない。表示された fact に対して、一般的な provenance / reason prose をどのように付与するかを対象とする。



$\pi_6^3$ の order Argument 内にある derived calculation



$$

2\nu'=\eta_3^3

$$



の局所的な表示順改善候補は記録するが、Phase 150 の RC4 を先取りして Phase 149 に追加実装しない。

---



<!-- PHASE150_CLOSURE -->

# Phase 150 完了 / Phase 151 以降の計画



## Phase 150 — 完了



Phase 150 / RC4 `Generic provenance / reason prose` は完了した。



完了根拠:



```text

typed reason semantics established

visible reason multiplicity contract established

six representative groups audited

final nine-failure repair focused regression: 17 passed

final full regression: 10478 passed

```



最終全体回帰:



```text

10478 passed in 2505.44s (0:41:45)

pytest exit code: 0

```



Phase 150 の重要な architectural conclusion は、段階的な group-by-group generic route

移行をここで止めることである。



複数 renderer の共存中に個別群を順番に切り替えると、route 差と generic rule の欠陥を

切り分けにくい。



---



# Phase 151 — All-Group Generic Baseline



## 目的



対象群全体を同じ generic Narrative route へ通した baseline を取得する。



public route はまだ変更しない。



## Phase 151-1



現行コードと関連 test を確認し、対象 population 全体を generic renderer へ強制的に通す

audit harness の feasibility を確認する。



production behavior は変更しない。



## baseline で記録する項目



少なくとも次を群ごとに記録する。



```text

generic render success / failure

rendered length

Narrative blocks

Narrative arguments

semantic categories

typed reasons

OTHER blocks

raw / rule-name / type fallback

renderer exception

```



必要に応じて snapshot を保存する。



## Phase 151 の禁止事項



```text

group-specific prose repair

group-specific route exception

public renderer switch

dedicated renderer deletion

legacy renderer deletion

future Phase の defect repair

```



Phase 151 は観測と基準線確立に限定する。



---



# Phase 152 — Generic defect classification



Phase 151 baseline を入力として、generic output の問題を種類ごとに分類する。



例:



```text

selection

ownership

ordering

reason prose

semantic naming

fallback

formatting

result reuse

```



個別群の名前を defect category の代わりにしない。



Phase 152 では「どの一般規則が不足しているか」を決める。



---



# Phase 153 以降 — one general defect per Phase



Phase 152 で確定した defect を1種類ずつ修正する。



各修正後に対象 population 全体の generic baseline を再生成し、局所改善が他群を壊していないかを

確認する。



```text

one defect category

→ minimum general rule

→ focused tests

→ all-group generic regeneration

```



群固有 special case は追加しない。



---



# Public route unification



generic route が全体 population で必要な品質を満たした後、public renderer selection を

一度に generic route へ統一する。



その後に dedicated / legacy route の削除可否を判断する。



```text

generic quality established

→ one-shot public route switch

→ canonical regression

→ dedicated / legacy retirement audit

```



route 削除を先取りしない。



---



# Test Suite Consolidation



Phase 150 final full regression は約42分を要した。



今後は full historical suite を毎 Phase の必須作業にしない。



標準:



```text

focused tests

→ implementation / repair



canonical regression

→ Phase closure



complete historical regression

→ major integration / release milestone

```



別途 Test Suite Consolidation を行い、次を分類する。



```text

current canonical contract

historical compatibility

audit-only

superseded snapshot

duplicate coverage

performance-heavy integration

```



目的は単純な test 数削減ではなく、現在の仕様を十分に保証しながら通常の開発 feedback loop を

短縮することである。



---



# 直近順序



```text

Phase 150 documentation closure

→ Phase 151 All-Group Generic Baseline

→ Phase 152 Generic defect classification

→ Phase 153+ one general defect per Phase

→ public generic route unification

→ dedicated / legacy retirement audit

```



---



<!-- PHASE153_CLOSURE -->

# Phase 153 完了後のロードマップ



## 現在地



Phase 153 `Reference selection / granularity` 完了。



depth 2 の標準112群



$$

n=2,\ldots,15,

\qquad

k=0,\ldots,7

$$



について Reference invariant を監査し、



```text

scanned groups: 112

render errors: 0

violations: 0

```



を確認した。



Phase 153 で確定した一般規則:



```text

root theorem != external Reference

proof-use ancestry を Reference selection に優先

consumer-relevant aggregate component を粒度として選択

displayed Reference を reusable proof boundary として利用

marker-bearing route の unused Reference を除外

generic no-marker route は displayed step usage で attribution

literature Reference identity は locator-first

legacy / generic / specialized route で同じ root-exclusion boundary

```



## Phase 154 — Proof prose generation refinement



Phase 154 の implementation / closure audit は完了し、documentation closure まで到達した。



対象:



```text

internal fallback leakage

English statement prose

transition repetition

semantic duplication

Reference-to-proof-body linkage

sentence composition

punctuation normalization

```



一般規則による改善結果:



```text

Phase 154 focused regression:

44 passed



ordering / reason regression boundary:

57 passed



112-group public Narrative closure:

scanned groups: 112

rendered groups: 112

exceptions: 0

violations: 0

```



category 別:



```text

transition_repetition: 0

semantic_duplication: 0

internal_fallback_leakage: 0

english_prose: 0

reference_linkage: 0

ordering: 0

punctuation: 0

```



punctuation policy:



```text

prose comma  = ", "

prose period = "."

```



112群すべてで ASCII comma prose / ASCII period prose を確認した。



Phase 154 は $\pi_6^3$ 専用 prose hardcoding ではなく shared source / graph-backed rule を優先した。



documentation closure 時点では repository-wide final full regression はまだ実行していない。



```text

Phase 154 implementation closure

→ documentation closure

→ final full regression

→ Phase 154 formal completion

```



### Phase 155 — Test Suite Consolidation — 完了



Phase155 は保留していた Test Suite Consolidation を独立 Phase として実施した。



```text

10384 total

10382 routine

2 audit-only

routine sharded regression: PASS

final audit-only: 2/2 PASS

monolithic repository-wide pytest: NOT run

```



### Phase 156 — Reference statement relevance / minimal display



Phase156 は Reference selection 自体を作り直さず、Reference section に表示する statement の必要性と粒度を監査する。



開始 pressure:



```text

Phase155 R4 で観測:

117 exact selected-statement/body duplicates

```



主な問い:



```text

Reference title は必要

↓

statement lines は proof body が実際に必要とするものだけか



group-result statement は本文で利用されているか

aggregate statement の余分な component が表示されていないか

Reference section と本文で同じ statement を不必要に重複していないか

```



方針:



```text

Proof graph / consumer usage

→ necessary Reference statement set

→ minimal display

```



stable range の表示は維持するが、Phase156 を stable computation 拡張へ広げない。



## 今後も先取りしないもの



```text

new Toda theorem facts

general theorem ranking

automatic best proof selection

general E/H/Delta evaluator

unbounded proof search

provenance-free LLM proof generation

target-specific prose hardcoding

```



<!-- PHASE158_DOCUMENTATION_CLOSURE -->

# Phase 158 完了後ロードマップ



## 現在地



Phase 158 `Public Narrative contract unification` 完了。



Phase 158 で確定した public depth-2 contract:



```text

TodaGroupProofPresentation

→ semantic closure

→ semantic sidecar

→ Narrative blocks

→ Narrative arguments

→ contribution-aware generic renderer

→ public normalization

```



最終 shell:



```text

# Group proof narrative

## 証明対象

## 使用する結果

---

## 証明

□

```



追加で確定した規則:



```text

Reference section は [R1] から直接開始

depth >= 2 public Narrative は single generic route

equation numbering != proof-item numbering

later reference のない式には equation tag を付けない

forward equation reference を作らない

structured root Argument の dependency order を public / Web で維持

legacy dedicated public route を full depth-2 contract の基準にしない

```



Phase 158-R5-6 最終 focused verification:



```text

direct repaired-contract:

32 passed



R5 focused closure:

45 passed



git diff --check:

PASS

```



repository-wide pytest は利用者判断により実行しない。



---



# Phase 159 — Sequential proof completion from low stems



## 目的



Phase 159 は「現在登録されている群を一括分類する Phase」ではない。



実際に低い stem から順番に proof を生成し、証明に不足する一般規則を発見した時だけ追加する。



開発順序そのものを数学的順序に合わせる。



最初は:



$$

k=1

$$



について



$$

n=2,3,4,\ldots

$$



と進む。



すなわち開始点は



$$

\pi_3^2

$$



である。



$k=1$ の非安定部分と stable boundary を処理できた後に、



$$

k=2,3,\ldots

$$



へ進む。



## Phase 159-R1 — $k=1,n=2$ starting-point audit



最初に current repository の既存規則だけで



$$

\pi_3^2

$$



の proof replay / public Narrative を生成する。



確認するもの:



```text

root conclusion まで証明が到達するか

必要な premise が proof graph に存在するか

semantic rendering が不足していないか

fallback が proof gap を隠していないか

literature statement が不足していないか

群専用表示 route に依存していないか

```



不足がなければ $n=3$ へ進む。



## missing-rule の処理原則



ある $(k,n)$ で証明が止まった場合:



```text

failure / missing derivation

→ 数学的に不足する statement を特定

→ 他の群にも適用できる一般規則か確認

→ minimum generic rule を実装

→ focused verification

→ 同じ群を再確認

→ 次の n

```



禁止:



```text

その群だけ通す n/k hardcoding

将来の k で必要かもしれない規則の先取り

proof provenance と無関係な説明文による穴埋め

一般 evaluator の無制限導入

```



## stable boundary



このプロジェクトの主対象は unstable homotopy groups（非安定ホモトピー群）である。



したがって各 $k$ について、



```text

lowest n

→ unstable proof を順番に完成

→ stable boundary を確認

→ それ以降は Freudenthal suspension theorem による同型移送

```



という終了条件を検討する。



stable 判定の一般 API を先に作って全群へ適用するのではなく、sequential proof audit から実際に必要になった時点で最小限実装する。



## Phase 159 の想定 progression



```text

159-R1:

k=1, n=2 starting-point audit



159-R2以降:

n を1ずつ増やす

↓

最初の proof gap を分類

↓

必要なら generic rule を1つ追加

↓

focused verification

↓

次の n



k=1 closure

↓

k=2

↓

同じ手順

```



Phase 159 は固定された「112群」を母集団として設計しない。



今後 repository に群が増えても同じ $(k,n)$ の数学的走査規則で進められる構成とする。



## test boundary



利用者方針により repository-wide pytest は自動的には実行しない。



各 repair では、その一般規則に直接関係する focused verification を使用する。



---



# 最新の直近順序



```text

Phase 158 documentation closure

→ Phase 159-R1: k=1, n=2 starting-point audit

→ k=1 を n 昇順で sequential proof completion

→ stable boundary まで到達

→ k=2 へ

```





<!-- PHASE159_DOCUMENTATION_CLOSURE -->

# Phase 159 完了後の roadmap



Phase 159 は $k=1$ の低次 public proof、特に $\pi_3^2$ と $\pi_4^3$ の監査を完了し、stable / unstable routing の設計境界を確定した。



次 Phase の主対象は generic stable transport（一般安定移送）である。



## 次 Phase の開始条件



まず GitHub 現行コードと関連テストを再確認し、現在の $k=1$ stable implementation を inventory する。Phase 159 で確定した設計を基準に、次の責務を既存コードのどこから抽出できるかを確認する。



```text

is_in_toda_stable_range(target)

canonical_stable_base(target)

build_toda_45_stable_transport_step(base, target)

resolve_stable_generator_transport(base_generator, target)

```



## 実装順序



最初に stable range



$$

n\ge k+2

$$



と canonical base



$$

\pi_{2k+2}^{k+2}

$$



を semantic rule として扱う。次に Toda (4.5) の general-form Reference と target specialization を分離したまま、群構造の transport を generic 化する。



generator normalization は同じ generic rule に押し込まず、family-specific layer として接続する。



## 継続する境界



unstable range



$$

n<k+2

$$



では、引き続き既存 literature fact、EHP sequence、proof provenance を使った詳細 proof を優先する。stable transport の導入を理由に unstable proof を省略しない。



次 Phase でも、対象 Phase に必要な最小変更だけを行い、未監査の stem や generator family を一度に先取り実装しない。





<!-- PHASE160_DOCUMENTATION_CLOSURE -->

# Phase 160 完了後の roadmap



Phase 160 で Phase 159 の stable-transport design を production path へ実装した。



stable range



$$

n\ge k+2

$$



では、stem 1–7 について canonical stable base



$$

\pi_{2k+2}^{k+2}

$$



から Toda (4.5)



$$

E^{n-k-2}:

\pi_{2k+2}^{k+2}

\overset{\cong}{\longrightarrow}

\pi_{n+k}^{n}

$$



を使う共通経路が利用できる。



## 完了した stable infrastructure



```text

stable target / stem semantics

canonical stable base selection

canonical Toda (4.5) specialization

generic finite-cyclic transport

generic zero-group transport

eta-family normalization connection

nu-family normalization connection

nu-squared normalization

sigma-family normalization

stem 1–7 public stable Narrative

Group query Result / Conclusion canonical generator notation

```



stable stems:



```text

1: Z/2{eta_n}

2: Z/2{eta_n^2}

3: Z/8{nu_n}

4: 0

5: 0

6: Z/2{nu_n^2}

7: Z/16{sigma_n}

```



## Phase 161 — unstable proof audit の再開



次 Phase は stable layer の追加一般化を目的としない。



このプログラムの主対象である unstable homotopy groups（非安定ホモトピー群）へ戻る。



Phase 159 では stem 1 の低次境界



$$

\pi_3^2,

\qquad

\pi_4^3

$$



を確認した。



Phase 161 では残る unstable target



$$

n<k+2

$$



を低い $(k,n)$ から順に実際の public proof で監査する。



自然な開始候補は stem 2 の unstable range:



$$

\pi_4^2,

\qquad

\pi_5^3

$$



である。



進行原則:



```text

existing proof を生成

→ public Narrative を数学的に読む

→ missing proof step を特定

→ 必要最小限の一般規則を追加

→ focused verification

→ 次の unstable target

```



stable target は Phase 160 の common transport を再利用し、同じ stable 証明を stem ごとに再実装しない。



## Phase 161 で先取りしないもの



```text

generic DirectSumGroup stable transport

generic FreeCyclicGroup stable transport

new stable theorem database

arbitrary generator normalization

unbounded theorem search

proof provenance と無関係な文章による補完

未遭遇の unstable defect の先回り修正

```



## test boundary



利用者方針により、Phase 160 documentation closure では full pytest を実行しない。



Phase 161 も各 repair では focused verification を基本とし、全体テストは Phase の最後に利用者が実行を選択した場合のみ行う。



## 最新の直近順序



```text

Phase 160 documentation closure

→ Phase 161: unstable proof audit を再開

→ stem 2 の低次 unstable target から確認

→ 実際に不足する一般規則だけを追加

→ stable range に入ったら Phase 160 transport を再利用

```



## Phase 161 — Concrete Backward-Driven Reconstruction（完了：focused 検証のみ）



当初の unstable proof audit を具体的な不足能力の監査へ絞り、$E:\pi_4^2\to\pi_5^3$ の同型性を目標とする Backward Goal Schema（逆向き目標スキーマ）と証明再構築の縦断経路を実装した。



- R1：既存7規則の入力・結論・guard 実体監査。

- R2：同型性から単射性・全射性への分解。

- R3：EHP 完全性の4つの窓を保持した逆向き展開。

- R4：文献由来の既存 `ProofStep` の構造的照合。

- R5：7規則を前向きに適用する、目標依存の証明再構築。

- R6：前提除去・依存関係・祖先未検証の制限監査。

- R7：推論祖先と承認済み `GIVEN` を検証する別入口。



局所テスト報告：R2 3 PASS、R2–R3 7 PASS、R2–R4 11 PASS、R2–R5 17 PASS、R6 4 PASS、R7 と R6 回帰10 PASS。全体 pytest は利用者指定により **Phase 161 でも実行しない**。Phase 161 の終了は full-suite all-pass の主張を伴わない。



### Phase 162 — Reconstructed Proof Narrative Connection（次の作業）



R7 の検証済み `ProofStep` を既存の共通証明表示経路へ接続できるか監査し、$E:\pi_4^2\to\pi_5^3$ の文章表示を確認する。Reference（一般形の文献命題）と Proof（具体的適用）を分離し、証明末尾の $\square$ 等、既存の表示規則を保持する。まず実出力の数学的順序と重複を確認し、必要最小限の修正だけを行う。新しい renderer や未確認の一般規則は先取りしない。



### その後の一般化



任意の非安定目標への規則選択、文献検索、一般的な EHP Goal Schema、より広い provenance trust policy は後続の設計監査対象とする。Phase 161 の具体的目標が成功したことを、任意目標での自律探索の完成とは扱わない。



<!-- PHASE162_CLOSURE_20261010 -->



## Phase 162 — 終了時点の判断（2026-10-10）



$\pi_5^3$ の Backward Reconstruction（逆向き証明再構築）と Narrative 接続の監査を進めた。`ProofStep` の再利用、文献出典の帰属、不要な内部証明の混入、Reference と Proof 本文の境界、推論の順序を確認したが、任意目標からの一般的な文献選択や、掲載順による引用資格判定は未完成である。Phase 162 は**監査・計画上の区切り**とし、数学的な一般自動証明の完成や全体テスト成功は主張しない。



## Phase 163 — 全登録命題の統一管理（次 Phase）



1. Production に登録された全 Statement / Reference / `ProofStep` / `InferenceRule` を横断的に棚卸しし、重複・未対応・出典不明を可視化する。

2. 文献・命題・命題内主張の安定識別子を定義する。数学的 Statement の型と適用範囲は再利用する。

3. 命題掲載順、命題内の主張順、証明完了による利用可能位置、依存関係を別々に記録する。不明情報は未確認のまま保持する。

4. fixed statement と proof-internal fact を区別し、外部引用の際に証明内部を無条件に展開しない。

5. 既存 API を壊さず統一 Registry から全登録 Statement を検索・照合可能にする。循環・自己引用・未確立の後続主張の使用を検出する軽量な局所テストを段階的に整備する。



**完了条件**: 既存の全登録対象について統一検索のカバレッジを監査でき、出典・主張順・利用可能性を判定できるか、不明として明示できること。未確認の掲載順から許可を捏造しない。



## Phase 164（仮）— Backward Search への統合



Phase 163 で統一した登録情報を、一般的な推論規則選択と根拠探索に接続する。まず $\pi_5^3$ を代表例として、既存の完成証明木や後続命題への依存がないことを確認し、その後に他の非安定群へ広げる。Phase 163 ではこの機能を先取りしない。



## 今回の検証境界



2026-10-10 の文書更新では pytest を実行しない。全体テストは実装 Phase の終わりにのみ実行する方針とし、今回の Phase 162 文書区切りをテスト完了と混同しない。



## Phase 164 — 証明生成・表示方式の統一（2026-10-13 文書区切り）



**状態：実装・限定検証に基づく区切り。全体 pytest はユーザー指定により実施しない。**



- R1〜R4: 命題・引用資格と逆向き証明探索の代表経路を接続。

- R5: Web の証明を共通 Presentation / Renderer へ接続。

- R6: 旧経路と迂回候補を監査。

- R7: Generator・Group・Operation Resolver の対象経路を統一。

- R8: ProofStep Factory の生成・projection を統一。監査対象の未移行直接生成0件、中核10件は依存関係上の内部処理として維持。

- R9: 共通 Renderer の表示出口を維持し、inline TeX を含む完全列重複の共通正規化を修正。代表 Web 実行確認に合格。

- 文書区切り: README / design / development_log / roadmap / proof_records を現状に合わせて更新する。**追加 pytest・全体 pytest は実施しない。**



### 完了条件の解釈



Phase 164 が目標としたのは、証明生成・表示経路の統一である。全112群の公開 Narrative の完成、生成元表記の校正、全定理の数学的認証、原典完全照合は含まない。AST 監査と対象範囲の限定テストは実施されたが、全体テストや動的経路の完全網羅は認定しない。



### 後続 Phase



共通基盤上で証明の数学的な説明・引用境界・生成元輸送・文章品質を改善する。特に $\pi_5^3$ の表示における $E(\eta_2^2)=\eta_3^2$ の根拠・説明、および他の群への適用状況を点検する。今 Phase の理由で先行して内容を改変しない。

<!-- PHASE165_FINAL_CLOSURE_20261019 -->

## Phase 165 — 完了（2026-10-19）

旧証明生成・表示経路の直接依存を整理し、現行の型付き Goal-only Backward Search（目標駆動の逆向き証明探索）と fail-closed 境界を維持した。旧方式向けテストをバックアップして退避し、Reference の成分不明な集約命題を自動採用しないよう修正した。

**最終確認：** `python -m pytest tests -q --tb=short` → **3525 PASS、0 FAIL、0 ERROR**（2026-10-19）。退避分は成功したテストに含めない。Phase 165 は現行アクティブテスト集合について完了と判定する。

## 次 Phase — 個別証明の現行共通経路での検証（計画、未着手）

1. $\pi_3^2$、$\pi_4^3$、$\pi_5^3$ の具体的な型付き Goal と出典資格を登録情報から再確認する。
2. Goal-only Backward Search から実際の `ProofStep` が導出できるか、旧アダプターなしで対象ごとに限定検証する。
3. Reference / Proof Internal の分離、生成元の懸垂輸送、Narrative 表示を証明木に基づき確認する。
4. 個別群の未証明状態を隠さない。適用範囲を拡張する場合は次 Phase で計画し、旧方式の fallback を復活させない。

全体 pytest は次 Phase の終了時にのみ実行する。


<!-- PHASE166_HANDOFF_20261021 -->
## Phase 166 — 実装停止・終了記録（2026-10-21）

- **状態：** 実装作業を終了して次 Phase へ引き継ぐ。全体 pytest 成功による正式完了は**未認定**。
- **実施範囲：** 掲載順を用いる参照候補の探索、DB からの typed Goal 構築、公開 Web adapter 接続の限定監査。
- **残件：** 全体 pytest の現行収集範囲確定、過去の適用スクリプト・旧 helper に依存するテストの整理、$\pi_4^3$ の文章品質、$\pi_5^3$ の incomplete な証明探索。

## Phase 167 — 証明修正（次に実施）

1. $\pi_4^3=\mathbb Z/2\{\eta_3\}$ の現行 ProofStep / Reference / Web Narrative と関連テストを確認し、数学的導出と公開文章の不足を区別する。
2. 内部推論名 `infinite cyclic quotient structure` の露出、$\eta_3=E\eta_2$ と $E(\eta_2)=\eta_3$ の重複、$\pi_3^2$ の出典対応、および $\pi_4^5=0$ の根拠を、共通 Renderer と証明経路で必要最小限修正する。
3. 対象限定 pytest と公開 Web 表示で正しさを検証する。群別の固定文章や過去方式の fallback を復活させない。
4. $\pi_5^3$ では表示済み Goal と実際の ProofStep / open goals の差異を調査し、`generic-partial-proof` の原因を特定する。$\pi_4^3$ の証明木を不要に再帰表示させない。
5. 全体 pytest は Phase 167 の末尾にのみ行う。歴史的テスト整理を証明修正と混同しない。

**補足：** 上記は Phase 165 終了時に記載された「次 Phase（計画）」を現在の実施段階に更新する記録であり、旧履歴は削除しない。

<!-- PHASE167_CLOSURE_20261022 -->
## Phase 167 — 完了（2026-10-22）

**完了範囲：** 1-stem（$n=2$〜$31$、$k=1$）の30群すべてで現行公開 Narrative の `complete=True` と監査指摘0件を確認した。Toda (5.1) の一般形／特殊化結果の Reference 接続、Toda (4.5) の安定輸送の表示、Proposition 4.2 の完全列を Reference に入れず本文に1本表示する方針を維持した。

**Phase 終了時全体 pytest：** `python -m pytest tests -q --tb=short --disable-warnings --ignore=tests/test_phase144_6_pi6_generic_production_route.py --ignore=tests/test_phase144_6_public_route_cutover.py` → **3543 PASS、FAIL 0、ERROR 0**（2026-10-22、終了コード0）。除外2件は削除済みの旧 helper に依存する Phase 165 退避対象であり、PASS に算入しない。

<!-- PHASE168_FINAL_CLOSURE_20261025 -->

## Phase 168 — 完了（2026-10-25）

当初の計画は「2-stem 証明生成」を開始することだったが、Phase 168 の実際の完了範囲は、標準 Web 証明に対する共通 Narrative / Reference / Citation の統一と、完全証明の検証境界の確定である。2-stem 全体の証明完成は認定していない。

- Backward Search → Proof Tree → 検証 → Proof Narrative Model → 共通 Renderer → Web を標準経路とする。
- $\pi_3^2$、$\pi_4^3$、$\pi_5^4$ の全文・Reference・Citation が固定基準と一致。
- GIVEN 14件の掲載順監査 PASS。
- 限定回帰86件 PASS、現行 `tests/` と Phase 168 関連回帰3546件 PASS、FAIL 0、ERROR 0。
- Origin Observation（探索時の由来観測）は認証ではなく、標準 Web の検証器と Renderer の互換性防御を維持する。
- Phase 144 の退避済み旧テスト2件の重複を整理し、Phase 167 の現行 Reference 契約テスト3ファイルを改訂した。

## 次 Phase — 未完成証明の導出に戻る

1. 最初に $\pi_5^3=\mathbb Z/2\{\eta_3^2\}$ の**現在の公開探索状態**を再監査する。過去 Phase 166 の `generic-partial-proof` は当時の観測値であり、現在も未完成であると推測して断定しない。
2. 必要な出典・既存の型付き規則・探索で採用された ProofStep・open goals を照合し、数学的に不足している部分だけ修正する。
3. 2-stem の各対象群は低次から順に確認する。$E(\eta_2^2)=\eta_3^2$ 等の生成元輸送は、実際の既存命題と推論から導く。登録済み群構造の**証明木全体**を引用時に再展開しない。
4. 一般規則の必要性が確認できるまで、他の stem・群専用 Narrative・新しい認証フラグ・別の数学エンジンを導入しない。
5. 各修正は限定 pytest で検証し、全体テストは次 Phase の終了時だけ行う。現行アクティブテストと退避済み旧テストの範囲を明確に区別する。

**終了境界：** Phase 168 の合格は共通表示・検証経路の完成判定であり、全112群や任意の2-stem について自動数学的証明が完成したという認定ではない。

<!-- PHASE169_R10ET_DOCUMENT_CLOSEOUT_20261028 -->

## Phase 169 — 現行計画と R10ET 区切り（2026-10-28）

**R10ET 時点の状況：Phase 169 進行中（終了前の履歴）。** R10ET の共通 Definition（定義）の本番探索優先・Root Reachability（結論からの到達可能性）に基づく Reference 修正・残存依存監査は完了した。R6D における必須16件と追加3件の完成証明・Trust・引用・Definition 依存は **19/19 PASS**、限定 pytest **24 PASS**。R6C の限定 pytest は **43 PASS**。全体 pytest は未実施であり、Phase 169 の終了認定ではない。

### 完了済みの R10ET 範囲

1. 型付き安定 `GeneratorImage` に対する共通 Definition 優先の本番採用（R5D）。適用外の Goal は既存探索を保つ。
2. 巡回群・直和群を含む証明の表示と、DB prior・Toda (4.5) に由来する独立した引用祖先の保持。
3. $\pi_{10}^{8}$ の未使用 DB prior 混入を、完成証明の root 祖先だけを表示する共通方針で修正（R6C）。
4. 19例の独立した R6 再監査を完了（R6D）。過去の個別 Definition が登録されていることと、現在の証明が実際に依存することを区別した。
5. Git の競合コピー隔離・長い生成ファイルのローカル除外・`fc07630e8c2ca04b16f0e3eb08a06ea4f12e9b79` への同期を確認（Closeout R1）。

### R10ET 時点の次工程（終了時に実施済み）

1. 本文書と `README.md`・`docs/design.md`・`docs/development_log.md`・`docs/proof_records.md` の更新を検査し、証明記録と監査根拠の対応を確定する。
2. Phase 169 全体の未完了項目と既存テストのアクティブ範囲を監査し、必要な変更があれば個別 Phase / R の範囲に限定して対応する。
3. Phase 169 の終盤にのみ全体 pytest を実行し、収集範囲・除外理由・合否を記録してから、全体の完了可否を判断する。
4. 次 Phase はその時点で確定した未達成事項に基づき計画し、未検証の Definition 一般化、旧台帳削除、任意の stem の自動証明を先取りしない。

### 完了条件の区別

`R10ET_R6_REQUIRED_PASS=True`、`R10ET_R6_PROBES_PASS=True`、`R10ET_R6_AUDIT_ONLY_COMPLETE=PASS` は R10ET の限定監査の合格条件である。これを Phase 169 全体の終了条件、すべての $\pi_{n+k}^{n}$ における証明完成、原典全命題の形式的認証と混同しない。

<!-- PHASE169_FINAL_CLOSEOUT_20261028 -->

## Phase 169 — 正式終了（2026-10-28）

**状態：Phase 169 完了（検証済み対象範囲に限定）。** R10ET R5D の共通 Definition 本番優先、R6C の root 到達可能な引用、R6D の独立した19件監査、主要文書の R10ET Closeout R3A 整合性監査を完了した。終了時 Gate では関連回帰 **67 PASS**、アクティブな `tests/` **3546 PASS**、FAIL 0、ERROR 0、終了コード0、Git index 保全を確認した。事前の Gate 補助テストは **8 PASS**。古い Phase 169 計画に記載された「未実施」は過去時点の記述とし、この節を現在の終了状態とする。

終了条件は (1) 対象実装と限定監査の完了、(2) R10ET 文書5件と本体の整合性確認、(3) Phase 169 終了時の関連回帰と全アクティブテストの PASS、(4) Proof Tree・引用・Trust Boundary の回帰維持、(5) 本節および設計・開発ログ・証明記録の正式更新である。今回、テストまでの (1)〜(4) が既に PASS したことを前提に (5) を記録する。

### 次 Phase — 数学的残件・DB 適用範囲の監査（計画のみ）

次 Phase は、2-stem の低次群（$\pi_4^2$、$\pi_5^3$、$\pi_6^4$）から、最新の Proof Tree・Reference・完了状態と登録 DB の根拠を再確認する。続いて他の stem の不完全な Goal、未採用の Toda 命題、`HyoujiGen.csv` と群構造・関係式 DB の整合、共通 Definition の非適用条件を監査する。未確認の対象が実際に不足している場合に限り、新 Phase で最小実装を計画する。

**先取りしない事項：** 全 stem の自動完成、旧 Definition 台帳の一括削除、Generator family 別の例外実装、新しい数学的認証機構、退避テストの一括復活。Phase 170 の実装範囲は未確定とする。

<!-- PHASE170_FINAL_DOCUMENT_CLOSEOUT_20261029 -->

## Phase 170 — 正式終了（2026-10-29）

Phase 170 は、Phase 169 の次工程として、登録 DB に明示された $n=2$、$1\le k\le33$ の33群における Backward Search（逆向き証明探索）と Web Trust Boundary（信頼境界）を全件監査した。Toda (5.2) に基づく型付き $\eta_2\circ-$ 輸送を利用し、唯一残った $\pi_{14}^{2}$ の生成元表示差異を Toda (7.12) の出典付き等式で解消した。

**最終結果：** R3-R10R1 の fresh audit **33/33 `COMPLETE_AND_WEB_VERIFIED`**、未完成0件。R3-R11R2 の Phase 末尾の現行アクティブ `tests/` 全体 pytest **3,546 PASS**（34.94秒、終了コード0）、Git 追跡済みファイル不変。これは登録済み $n=2$ の有限範囲だけの認定であり、任意の $(n,k)$ の証明完成とは異なる。

### Phase 171 以降 — 現時点の調査方針（未実装）

1. $n\ge3$ や現在の監査範囲外で、DB に明示された Goal を実際に探索し、未完成の Proof Tree・open goals・出典資格を先に確定する。
2. `HyoujiGen.csv`、`sphere.csv`、Toda の採用済み転写の関係を、表示文字列ではなく型付き関係と引用可能な命題によって検証する。
3. 必要な数学的根拠の不足が確認された対象に限り、既存の共通 Backward Search と Trust Boundary を再利用した最小限の修正を計画する。
4. 全登録群の完成・原著全命題の数学的認証・旧 Definition の一括削除・生成元 family 別の個別実装を先取りしない。全体 pytest は次 Phase の末尾だけに実施する。

以前の節にある「Phase 170 の範囲は未確定」は Phase 169 終了時の計画記録であり、本節を Phase 170 の確定済み結果として参照する。

## Phase 171 — 証明完成、Closeout 最終 Gate 待ち（2026-10-31）

$\pi_6^3=\mathbb Z/4\{\nu'\}$ の公開証明探索は EHP 完全列・短完全列・生成元の非零な二倍関係により完成した。`complete`、`open_goals=0`、`generic-complete-proof`、Reference 8件を確認した。R20R12/R20R13 系の表示整理と内容検査、R1R1 の履歴的なステップ数固定テストの意味的修正も実施済み。R1R1 の限定回帰は 88 PASS、インストーラ検査 5 PASS。

Phase 171 Closeout R2 では、文書5ファイルの内容と版を監査し、実際の証明完成と「Phase 完了認定」を区別する。**Phase の終了宣言は、末尾のアクティブ `tests/` 全体 pytest 一回、Git 差分と監査出力の最終確認が PASS した後とする。** その Gate までは「正式終了」と記載しない。

### Phase 172 — 候補（未実装）

優先度の候補は、完成済み証明を損なわない表示改善である。具体的には $E(\eta_5)=\eta_6$ の重複、$H(\nu'\eta_6)=\eta_5^2$ の導出表示の長さ、$H$ の全射性説明の反復、Reference の `DB prior` 表記を個別監査する。新しい数学的 Goal を導入する場合は DB・原典・型付き推論の不足を独立に特定し、未証明の `GIVEN` を増やさない。Phase 171 Closeout でこれらを先取りしない。


<!-- PHASE171_FINAL_CLOSEOUT_20261031 -->

## Phase 171 正式終了／Phase 172 の境界（2026-10-31）

Phase 171 は $\pi_6^3=\mathbb Z/4\{\nu'\}$ の公開完成証明、出典8件、未解決目標0件、限定回帰を確認し、終了時の現行アクティブ `tests/` 全体 pytest **3,546 PASS（3546 passed in 125.50s (0:02:05)、終了コード0）** により正式に Closeout した。以前の「Gate 待ち」は R2 時点の履歴記録であり、本節を最新の状態とする。

Phase 172 は完成済み証明の表示改善を別途監査する。$E(\eta_5)=\eta_6$ の重複、長い Hopf 表示、全射性説明の重複、`DB prior` 表記の扱いは数学的な新前提の追加と区別する。未登録群全体の完成はこの Phase 171 の認定範囲に含めない。

<!-- PHASE172_FINAL_CLOSEOUT_20261031 -->

## Phase 172 正式終了・次 Phase の境界（2026-10-31）

Phase 172 の R1〜R5 は、Phase 171 で完成した $\pi_6^3=\mathbb Z/4\{\nu'\}$ の Web 表示を、証明木と出典を不変にして改善した。懸垂等式の重複、Hopf 導出の過長表示、全射性の重複、`DB prior` の内部的見出しを整理済みである。R6 にて限定10セット・Web 5群の回帰検証が PASSし、現行アクティブ `tests/` 全体 pytest は**3,546 PASS（107.52秒、終了コード0）**である。`develop` の検証 HEAD は `6ac7fd8a4ccdf628a0767a0d865dddcf88bbd92a`、追跡済みファイルの状態は不変。**Phase 172 は正式終了。**

次 Phase は未決定であり、Phase 172 の終了認定は未完成群の新規証明・一般化・未検証の文献内容には及ばない。新たな目標は、現行の登録結果・Proof Tree・必要な出典を個別に監査してから設定する。全体 pytest は次 Phase の終了 Gate まで再実行しない。

旧節の「Phase 172 — 候補（未実装）」は当時の計画の履歴であって、最新の状態は本節による。

<!-- PHASE173_R15R17_CHECKPOINT_20261104 -->

## Phase 173 — R15R17 HTTP Gate 通過後の終了前計画（2026-11-04）

**現在の段階：** R15R17 の共通 Proof Narrative Model（証明文章モデル）・Reference（引用）・Renderer（表示器）統合、型付き Goal の表示集約、歴史的公開 Web テストの整合化は実装・限定テスト済み。Flask HTTP の4対象 $(n,k)=(4,8),(4,9),(5,3),(4,4)$ は監査 PASS。Phase 173 自体は未終了。

残る依存は (1) 実ブラウザにおける MathJax 数式と画面構成の目視確認、(2) 本チェックポイント記録のレビューと最終文書更新、(3) Phase 末尾で一度だけ行うアクティブ `tests/` の全体 pytest、(4) Git 差分・監査結果・未完成範囲の確認による正式 Closeout である。

**次 Phase との境界：** 記名生成元を含む $\pi_{12}^{4}$ や $\pi_{13}^{4}$ の未解決 Goal を証明完了にする新規数学規則、任意の $n,k$ への証明一般化、既存の Legacy API の一括削除は本 R15R17 の表示・監査作業には含めない。新しい ProofStep をでっち上げてステータスを昇格させない。

<!-- PHASE173_FINAL_CLOSEOUT_20261105 -->

## Phase 173 終了・次 Phase の境界（2026-11-05）

**Phase 173 は正式終了。** 最終訂正 Gate R2 は Git HEAD `25b1ee1f7c848356604061991db06265cfccb296` で、現行アクティブ `tests/` **3546 PASS（80.58秒、終了コード0）**、Source Guard PASS、Git index 保持 PASS を確認。初回 Gate は旧 Phase 167 Reference テストの不整合により **5 FAIL／3541 PASS** であり、修正3ファイルの限定 pytest **6 PASS** 後に訂正再実行した。旧失敗の機械生成原本は現在参照できず保存確認はできない。

共通 Narrative Renderer と単一 Reference の4対象 Web 表示は確認済み。ただしブラウザの MathJax レイアウト（画素）の独立検証は未了とする。抽象群構造が検証済みでも、記名生成元の Goal は未完成のまま保持する。

**次 Phase の候補：** 未解決の記名生成元証明、出典・型付き関係・必要な証明規則の監査から開始する。$\pi_{12}^{4}=\mathbb Z/2\{\varepsilon_4\}$、$\pi_{13}^{4}$ の記名直和分解、$\pi_8^5$ の生成元に関する Goal は本 Phase 173 で完成していない。特定の群のための例外的 Narrative 追加は行わず、必要なら Proof Search と型付き数学的推論を一般性・出典付きで拡張する。次 Phase の全体 pytest はその終了時にのみ実施する。

<!-- PHASE174_R73_CLOSEOUT_PREPARATION_20261111 -->

## Phase 174 R73 — 正式終了前の現在地と次の依存関係（2026-11-11）

**現在地：** R71 の完成8群回帰（限定 pytest 81 PASS）と R72 の文書・未完成境界監査（限定 pytest 38 PASS）を通過した。Phase 174 はなお終了前である。過去節で将来候補・未実装とされた Phase 172／173 の作業はその記録時点の状態であり、最新の状況は Phase 171〜173 の正式終了と、本節の Phase 174 終了準備を参照する。

**現在の証明済み範囲：** $\pi_{11}^{6}=\mathbb Z\{\Delta(\iota_{13})\}$ は一般推論規則による完成証明、$\pi_{12}^{7}=0$ は先行データベース結果から一般規則を用いる完成証明。いずれも `generic-complete-proof`。R71 はこの2群を含む完成8群を監査した。$\pi_8^5$ は Phase 173 の歴史的未完成状態から Phase 174 で完成に進展した。一方、$\pi_{12}^4$ と $\pi_{35}^4$ の記名生成元 Goal は R72 時点で未完成である。

**R73：** 現行 Git と R72 レポートの Source Guard に基づいて主要5文書の**全文版**を作成・確認・適用する。文書の英日区分と過去の開発記録を維持する。数学的な GIVEN、推論規則、Renderer、本番 API を変更しない。限定 pytest のみ行い、Phase を終了したとは記載しない。

**R73 の後の最終 Gate（次工程）：** (1) 本番・文書差分の確認、(2) R71/R72 の監査証拠と未完成範囲の再確認、(3) **Phase 末尾の現行アクティブ `tests/` 全体 pytest を1回のみ**実行、(4) 結果と HEAD を記録して正式 Closeout 可否を決定する。失敗時は失敗記録を保全し、原因を監査する。未実行の全体テストを PASS と記載しない。

**次 Phase との境界：** 任意の群への拡大、未完成記名生成元の新規数学証明、文献全件の独立検証、個別 Narrative 追加は本 Phase の Closeout に含めない。次 Phase の機能と Goal は終了 Gate の後に選定する。

<!-- PHASE174_FINAL_CLOSEOUT_20261111 -->

## Phase 174 正式終了と次 Phase の境界（2026-11-11）

R74 で Phase 末尾のアクティブ `tests/` 全体 pytest **3546 PASS**（`3546 passed in 40.86s`）を確認し、HEAD `38788cec179c16fba7bba606ed35aa1e890ee79f` に結び付けた証拠（stdout SHA-256: `6681f47c76e282204ea4a590349a74041f568d1cce46ece9f5260619ec3aa5f8`）を保存した。R71 完成8群の表示回帰、R72 未完成2群の境界、R73 主要5文書の全文整備と合わせて、**Phase 174 は正式終了**とする。

**次 Phase の作業候補（未実装）**：未完成の $\pi_{12}^{4}$ と $\pi_{35}^{4}$ の記名生成元 Goal や、出典付き数学的推論の不足を個別に監査する。さらに広い範囲の登録群については、群構造の既知性と証明の完成を区別して Scope（範囲）を先に確定する。今回の Closeout に未来 Phase の規則を先取りしない。

将来の Phase でも Source-first、First Successful Proof Search、唯一性検査なし、共通 Verified Proof Tree → `ProofNarrativeModel` → Renderer → Web を維持する。個別群専用 Narrative・結論直接 GIVEN の追加を避け、数学的に妥当な一般規則だけを検討する。全体 pytest はそれぞれの Phase 末尾に実施する。

<!-- PHASE175_R4R14R14_FINAL_CLOSEOUT_20261119 -->

## 2026-11-19 — Phase 175 正式終了（現行アクティブテスト範囲）

k=4 の登録6群（n=2〜7）は R4R14R14 終了監査で全群 `complete`、Open Goals 0。$\pi_{10}^{6}=0$ は文献由来の先行有限巡回群と生成元零像を結合した14段階の証明木で、Proposition 4.2 (4.4)、(5.1)、Proposition 5.8、(5.9) の出典を持つ。Phase 末尾の現行 `tests/` 全体 pytest は一度実施して成功した。HEAD `90e8025c31841e522b3bb36f002ec44dfd4b89aa`; pytest `3546 passed in 38.52s`; stdout SHA-256 `5b1265843809af137f21982ddf34ddf08e1af08660109185d13c29834dfcb766`; stderr SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.

**未解決の既知の境界：** Phase 174 の古い HEAD／関数スナップショットに固定された Source Guard テスト4件は現行アクティブ `tests/` 範囲外であり、既知の失敗のまま維持する。これらを PASS と見なさない。R4R14R14 は既存の数学的規則、文献 GIVEN、DB Provenance、旧 Source Guard を変更しない。正式終了の認定範囲は k=4 登録群とアクティブテストに限定し、任意の群・全文献命題の独立検証を意味しない。
