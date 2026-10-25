# EX原処理と実装準備

2026-10-25。原媒体は未変更、改修CHD未生成、実ゲーム未確認。

## 戦闘制御：同系でも同一仕様とはしない

- EXのhandler tableから89/sub04（計算入口）・89/sub05（結果確定）を独立確認。通常/移動後/敵側の呼出しには対応候補がある。
- 計算入口から結果確定直前までの命令構造はSRW3と一致するが、内部helperの呼出先全体やデータ条件まで同一と証明したものではない。
- **EXの結果確定処理にはSRW3との構造差がある。** SRW3にある識別値条件付きの状態更新ブロックがEXの対応箇所に存在しない。名称や技能の意味は未確定。SRW3の確定処理を移植せず、EX原本を一度通す。
- 本人の特殊技能差の指摘を受け、演出経路と共有後処理に効果・資源消費・防御側状態更新が残っていないかを優先監査する。未知分類は通常演出へ戻し、全技能対応済みとはしない。
- 数字/HP表示scriptの一致は、表示poolやVRAM・metadataの所有権一致を意味しない。EXの表示所有権と敵側full prefixは未確認。SRW3の私有表示metadataをそのまま持ち込まない。

読取専用再確認：`python -B tools/verify_battle_contract.py private/original-identity/BOOT.bin`。

## 音楽rawキャッシュ部品

[自作sourceと契約](../analysis/music-cache/README.md)。EXの2つのmusic read、allocator、正常no-decode完了を個別preimageで同定して部品を実装した。元低RAM宛先・SDK/SPU・画像処理は変更しない。

EX原caller/allocator/完了命令を使う合成モデルで、A→B→A、padding、元state差分、古いjob拒否、busy順序、範囲外fallback、世代overflowを確認。実CD DMA/SPU・実音声の試験ではない。全core統合はまだ行っていない。

## ローダー部品

[EX専用bootstrap](../implementation/loader/README.md)。原BOOTのhash/entry/load/stackを固定し、8MiB検査・低RAM staging・CRC・cache flush・全preimage後のhook公開を維持。合成モデルで正常/故障11経路と2サイズ境界を確認。実BIOSは未確認。

## 次の判断

特殊技能の原処理保全と表示所有権が判明するまで戦闘skipを媒体へ組み込まない。プロローグはEXの3群と別用途callbackを区別して調査中。既存画像処理はそのままとする。
