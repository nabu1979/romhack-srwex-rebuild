# 戦闘スキップ：診断v3／v4の実記録

2026-10-25。本人のステート添付（Slack EX message `1792919707.649729`）を、公式旧形式を照合した読取専用parserで確認した。ステート本体やraw RAMはGitへ保存しない。

## 確認した事実

- DuckStationステートversion82。内部識別は `SRWEXMODEXE`。
- RAM上のCORE 65536Bが診断v3のSHA256 `0523f03924efdabfdd399543598a37b7125323c6d99a763e01bbedc25cf5c9a2` と全byte一致。
- EXDG v1の最初の拒否記録は公開完了。stage `B8`（metadata registry／容量・件数条件）。記録SHA256 `d57e6863193f36dda3ff7428888acd3b4a5fc3ebea66cb2665f8dc1948ad844c`。
- 元計算後 `0x80011E66`、depth1、request generation50。callback0、renderer flags00400000、pool8018661C、D710=49、EBC8=200、owner+A0=0。
- 自然なmetadata捕捉AUTH/CAPTUREDは1、epoch5、MAP基点801C0000。B8より前の受付・元計算・idle/pool条件には到達している。

これにより「□未受付」「全CORE未適用」「この試行では新しい入力pollで要求が消えた」を原因とはしない。B8の個々の検査値はv1記録に含まれていないため、失敗した比較式までは未確定。

## 後刻のRAMを混同しない

保存時の現在RAMはcapture epoch6で、凍結した失敗epoch5とは異なる。現在のdescriptor/palette pointerは元animation-mode初期化に由来する別配置であった。これを失敗時の値と同一視しない。

## 原ソースとの照合で見つかった設計不足

- 現候補はallocation capacityとinstalled count/bank startを同じ固定配置の前提で検査していた。元installerはcountとstartを画面ごとに更新する。
- 原数字／HPゲージjobのBF03はdescriptor bank3を選ぶ。元rendererはtask高byteのbank番号からstart/countを解決する。現B8のbank0前提は原参照と一致しない。
- 必要なdescriptorは数字／ゲージのlocal181..197だけではない。ゼロ表示はlocal1..4を使用し、descriptor+12には相対連鎖がある。必要行の連鎖が範囲内で完結することを確認せず17行だけの表を公開してはならない。
- paletteもbank3 startを用いて解決する。既存表のpointer条件だけを置き換えたり、件数guardを削除したりしても所有権は成立しない。

## v3時点での未確定事項

元の画像payload・ゲーム計算を変えず、HP描画中だけ専用metadata registryを貸し出し、元registryを完全復元する方式は候補となる。ただし自然捕捉時の実bank3登録と必要行・連鎖の出典が未確定であり、まだ実装しない。

EXDG v2は空いていた診断領域にB8の11比較値を追加して凍結する。これは診断範囲の補完であり、スキップ修正成功を意味しない。自然捕捉時のregistryと必要descriptorを追加観測する場合も、私的RAM／ステートに限定し、ゲーム由来素材をrepoへ転載しない。

## 診断v4による拒否瞬間の確定

本人の追加ステート（Slack EX message `1792921543.248229`、2258613B、SHA256 `a5bd7a54b3dea4179892a16d19eb65fd6d5ca2c51c132314cbabf9c82e1526bf`）を確認した。

- RAM上のCOREはv4 `3c35f14e35ed7cf4c8b5a8b1ed9130f50d2de57b354acb8d13c957ef166a3968` と一致。EXDG v2とEXMD v1の公開完了を確認。
- 最初の拒否はB8、generation53。自然処理の前・直後・拒否時の3記録はすべてcapture epoch5／sequence5で一致する。
- descriptor tableは `0x8018E41C`、容量512／総数199。原処理が使うbank3はstart0／count199。一方bank0は未登録（start65535／count0）。従来のbank0条件は誤りだった。
- palette tableは `0x8018D41C`、容量2048／総数976。bank3はstart96／count272で必要範囲を保持する。
- 自然処理直後の必要descriptor21行（zero表示1..4、数字・ゲージ181..197）はすべて連鎖終端で範囲内。拒否時には表の内容が別用途で再利用され、同じ行の一部はこの描画用として無効になっている。
- 既存の17行＋palette272wordの捕捉は自然処理直後の記録と一致する。欠けていたzero表示4行も同じ時点で捕捉する必要がある。

この証拠から、全registryを高RAMへ移す大きな変更は採らない。元bank3の登録を認証し、必要21行の連鎖終端を確認した捕捉だけを公開する。HP表示中は既存のmetadata貸出・復元方式を拡張し、zero用4行も含めて退役後に元の値へ戻す。registry・画像payload・SDK転送先・元戦闘計算は変更しない。異なる登録や未対応連鎖は引き続き元演出へ戻す。実装後の本人実動確認は別途必要であり、診断記録から描画成功まで確認したとはしない。

## v5試用：未解決

本人message `1792923346.211029`でv5もスキップできないと報告。前の実記録で確定したのは最初のB8拒否とmetadataの不足までであり、B8を通過した後の全条件をゲーム上で検証したものではない。

後続のMAP認証B9、捕捉世代BA、コマンドBB、機体リンクBC、結果BD、D0分岐、描画貸出・退役、元結果確定への再合流は別々の成立条件。v5の既存診断とCORE一致を確認してから次の実拒否を判断する。同じ症状だから同じ原因と決めつけず、新たな推測修正版は出さない。
