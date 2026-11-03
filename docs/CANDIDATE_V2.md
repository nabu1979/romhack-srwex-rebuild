# EX candidate v2

旧版の記録。本文の状態・候補名・検証範囲は当時のもの。現行は[v10受入済み](DMA_PACKET_V10.md)、版ごとの後続確認は[旧版索引](HISTORY.md)を参照。

2026-10-25。既存不具合を修正した試用候補。本人はMAP兵器のカットイン除外を確認した。一方、戦闘スキップは未成立。通常・移動後・反撃のいずれも□で開始できるが通常演出になる（messages `1792916144.824359`、`1792916399.425799`）。静的検証通過を実動成功としない。

- 内部BOOTを `SRWEXMOD.EXE` に分け、DuckStationの識別を `SRWEXMODEXE` にする。外側は `SRWEX_candidate_v2.chd`。
- MAP分岐起点の誤りを修正。元の準備・完全cleanupを保持し、対象共通カットイン前段の3 byteだけ変更。v1の隣接effect4Fへの誤変更を原版からの再構築で除去。
- HP表示のMAP基点は自然実行operandから求め、範囲・全CRC・重要命令が一致したときだけ採用。元の復元01呼出で捕捉状態を消さない。
- プロローグのナレーション除外/R1早送り、元PS1ゲームシステム、原音声trackを維持。

タイトル時人物カットイン、fade短縮、索引再利用は追加していない。未知の条件は元演出へ戻る。8MB RAMを有効にし、旧ステートを復元せず新規起動して試す。

ソースcommit: `1d45f7afcef1c63e9a6eec5ce2a581b985048a86`。
CHD: 347249179 bytes、SHA256 `945a9640ea50ca0e57cd08efa2d7fe306abf27de7bcdddc6292c4cb853e34a88`。
原Track1からの変更61sector、全出力読戻し、chdman raw/overall SHA1、再抽出両track一致、逆復元原SHA一致、音声pregap150sector維持を確認した。これらはゲーム実動検証ではない。

保存先は本人指定の `Projects/romhack-srwex-rebuild/agent-work`。4分割を同じ場所に置き、`.001` を7-Zip等で開いて展開する。配布記録の版の区別は[旧版索引](HISTORY.md)を参照。現行のDISTRIBUTION.jsonはv10の記録であり、v2の表ではない。
