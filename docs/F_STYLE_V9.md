> 旧v9の仕様・比較証拠。F表示仕様は現v10へ継承し、GPU配置は[v10受入済み修正](DMA_PACKET_V10.md)で置換した。本文の専用GPU領域・試用待ちはv9時点の記録。

# EX F方式統一 v9 試用候補

2026-11-03。本人要件（Slack EX thread `1792895020.585919`、message `1793670417.645149`）に基づく。完成基準v8を保持する。v9のゲーム実行・画面比較は未確認であり、本人受入前の試用候補とする。

## 実装した差分

- MISSをFと同じ3×5文字・1px影・45tickの独立scriptで表示する。元の数字atlasの白/黒runを使い、素材を持ち込まない。最初のpalette設定と終了時のpalette処理をFに揃える。
- 命中ダメージ0は通常の数字rootで「0」を表示し、MISSと区別する。非攻撃のFB/FC/FD選択や撃破済み相手からの反撃はMISSにしない。
- EX/Fの数字・ゲージ17spriteの画素と形状は一致。12個のpalette指定16→13、3色FFBD→FFFFの計15byteだけを補正する。原EXの8分の1px座標、桁間8px、元scriptによるゲージ/数字の同期・重複表示を維持する。
- 既存のcapture世代・private script snapshot・CRC・metadata所有権を維持。MISS46descriptor分644byteを退避/復元する。数字終了signal、10tick以上かつtask/queue空を確認して次の対象へ進む。
- GPU packetを2×2560byteの専用領域へ分離し、元SDKのDrawSync成功後に元pointerを復元する。異常時に未完了packetを返却しない。
- 元数字scriptが行うscenario発見bitのORは、同じowner/IDのbitが既に立っている場合だけ許可する。未成立/変更時は原演出へ戻し、原ゲームデータを書き換えて条件を作らない。

## 変更しなかった処理

実コードで、EXは既にBGM準備 `80011CF3` → 完了待ち `80011CF5` → 敵側確認 `80011D6B` / 自軍確認 `80011DE0` の順序と確認した。同曲再利用、取消、再選択の原分岐を変更しない。通常演出素材の読込みは決定/計算後、`80011E72` からのscriptにある。既存スキップはこの区間を回避して `80011E7A` の共有後処理へ戻る。新固有の確認枠先行表示対策は移植しない。

EXの原防御処理には、命中bitを保持したままdamage0へ変更する経路がある。防御のEN消費は共有後処理89/0Eへ残す。Fの特殊結果maskを流用せず、EXの既存許可分類を維持する。未知の特殊結果・回復・代替対象は通常演出へ戻す。技能名称の完全対応と全技能のスキップ対応を主張しない。

v8のプロローグ、タイトル（人物/終了暗転除外含む）、限定MAP兵器cut-in除外、音楽rawキャッシュ、MAP不変索引は保持。元BOOT/MAPへの変更はv8とbyte一致。34hookの設置箇所は同じで、表示entry移動に伴う参照値のみ更新する。計算・資源・確定・イベントの元処理は変えない。

## 基準と再現検証

- EX main基準: `d98798237766538fbad0701947e55977abba5800`。原BOOT SHA256 `9cdc5cd2a63540d62a8f9c2edaa837eea6e06fb30580777a989f393f1e106f7b`。
- F現行source: `4ea695fbc72320b4b7bb39fed051ebc8bbd0a865`、`driver/skip/f_skip_display.c` blob `92176a35c5ef52acc9cab7b641bd5d46837918d1`。今回取得した全文は比較基準sourceと一致。
- 原EX/F EFFECTを直接展開し17sprite画素・形状と15byte差分を比較。EX原scriptは完全hash、命令/table/短script/相対callを固定して検証する。F original BOOT/MAP全体の今回再取得はしておらず、F native script同一性は記録済みroot hashとの比較を含む。
- v8を現sourceから再生成し、配布CHD再展開全579259968byteと一致（変更61sector）。v9も原媒体hash、変更sector、全byte読み戻し、逆復元で検証する。
- `tools/verify_f_battle_flow.py`、`tools/verify_f_display_basis.py` と `analysis/result-display/test_f_style.py` / `test_unpack_guard.py` / `test_gpu_lease.py` に根拠と拒否試験を残す。合成MIPS試験のnative GPU/SDKはstubであり、実機結果ではない。

## 試用確認

8 MiB RAM対応DuckStationでCHDを選び、旧ステートではなくcold bootする。通常のゲーム内セーブは利用可。自軍通常/移動後攻撃、敵反撃/防御/回避、命中/MISS/0/撃破、両側結果、通常→skip→通常、取消・再選択・連続戦闘を確認する。Fと同じ見え方・操作を実画面で確認するまでは完成としない。v8へ戻せるよう既存配布物を残す。

## 保存結果

2026-11-03、[v9配布フォルダ](https://drive.google.com/drive/folders/179OUUYtzI-E9FeqHU0LwejBtwShWEb-p)へ11fileを保存し全内容を読戻した。4part結合ZIPのCRC・CHD hash、source ZIPのCRC・全本文を確認。全fileはowner-only。ID・hashは[DISTRIBUTION_V9.json](DISTRIBUTION_V9.json)に記録。ソースsnapshotはcommit `9480871575a188d700321dbb4128054654ac0df6`。配布リンクだけの後続追記はsource ZIPへ混在させない。旧v8は保持し、v9の実動と受入は未確認。
