# Phase 179 Closeout Measurement R1

R32R1/R33R1 がコミット済みの reviewed HEAD ca12ccca44aafab0ed0a0c76681d1f2d4086609f を基準に測定する。旧 BASE からの既存のソース照合とハッシュ検査は維持する。R33 の CHANGED_CODE.md の末尾空行だけを、固定 blob と完全一致する過去の Git 診断として許容する。その他の診断、および reviewed HEAD 以降の差分検査エラーは停止する。既存ファイルは書き換えない。限定テスト4件、全体 pytest は実行しない。9群の実測結果を LOCALAPPDATA または一時ディレクトリに保存する。
