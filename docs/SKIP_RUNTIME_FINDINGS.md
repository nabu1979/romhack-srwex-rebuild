# 戦闘スキップ：診断v3の実記録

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

## 次の判断

元の画像payload・ゲーム計算を変えず、HP描画中だけ専用metadata registryを貸し出し、元registryを完全復元する方式は候補となる。ただし自然捕捉時の実bank3登録と必要行・連鎖の出典が未確定であり、まだ実装しない。

EXDG v2は空いていた診断領域にB8の11比較値を追加して凍結する。これは診断範囲の補完であり、スキップ修正成功を意味しない。自然捕捉時のregistryと必要descriptorを追加観測する場合も、私的RAM／ステートに限定し、ゲーム由来素材をrepoへ転載しない。
