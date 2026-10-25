# EX原処理と実装準備

2026-10-25。原媒体は未変更、改修CHD未生成、実ゲーム未確認。

## 戦闘制御：同系でも同一仕様とはしない

- EXのhandler tableから89/sub04（計算入口）・89/sub05（結果確定）を独立確認。通常/移動後/敵側の呼出しには対応候補がある。
- 計算入口から結果確定直前までの命令構造はSRW3と一致するが、内部helperの呼出先全体やデータ条件まで同一と証明したものではない。
- **EXの結果確定処理にはSRW3との構造差がある。** SRW3にある識別値条件付きの状態更新ブロックがEXの対応箇所に存在しない。名称や技能の意味は未確定。SRW3の確定処理を移植せず、EX原本を一度通す。
- 本人の特殊技能差の指摘を受け、演出経路と共有後処理に効果・資源消費・防御側状態更新が残っていないかを優先監査する。未知分類は通常演出へ戻し、全技能対応済みとはしない。
- 数字/HP表示scriptの一致は、表示poolやVRAM・metadataの所有権一致を意味しない。EXの表示所有権は調査中。敵側は固定depthを仮定せず元promptのfull prefixを捕捉・照合する。SRW3の私有表示metadataをそのまま持ち込まない。

読取専用再確認：`python -B tools/verify_battle_contract.py private/original-identity/BOOT.bin`。

## 音楽rawキャッシュ部品

[自作sourceと契約](../analysis/music-cache/README.md)。EXの2つのmusic read、allocator、正常no-decode完了を個別preimageで同定して部品を実装した。元低RAM宛先・SDK/SPU・画像処理は変更しない。

EX原caller/allocator/完了命令を使う合成モデルで、A→B→A、padding、元state差分、古いjob拒否、busy順序、範囲外fallback、世代overflowを確認。実CD DMA/SPU・実音声の試験ではない。音楽部品と3群のプロローグ限定callbackを、領域衝突・元BOOT preimage確認付きで64KiB coreへ統合した。戦闘skipは未組込み。ステージタイトルは原sprite経路を保つ任意recipeを別途統合し、wrapperの対象BOOT CRCと一致させる。

## ローダー部品

[EX専用bootstrap](../implementation/loader/README.md)。原BOOTのhash/entry/load/stackを固定し、8MiB検査・低RAM staging・CRC・cache flush・全preimage後のhook公開を維持。合成モデルで正常/故障11経路と2サイズ境界を確認。実BIOSは未確認。

## 次の判断

特殊技能の原処理保全と表示所有権が判明するまで戦闘skipを媒体へ組み込まない。プロローグはEXの3群だけを対象とした入力guardとナレーションredirect候補を確認した。既存画像処理はそのままとする。

## 私的な初期core

`implementation/build_core.py` は原版BOOTのhashを照合し、音楽部品とプロローグcallbackだけを結合する。原callbackを保持しtask pointerのみ差替え候補にする。core `822d350fe8df286298a7d2a45015cf8f07c2b46c32276a8ff44a94dfaf24a000`（65,536 bytes）、wrapper `cbcd07a513e7ccb385ad3c1fda47e5995a54f01d3038257ef9fd7f4376b95912`（38,912 bytes）。元ROMは変更せず、出力は私的領域で全量読戻し確認した。

これは未完成の統合準備物。ナレーションredirectは別のscenario recipe、戦闘skipは未統合。タイトル込み候補は別のprivate buildとして保持する。ゲーム実動や完成配布物として扱わない。

## 原版短絡経路と未設置制御部

EXの計算後D0には元から短絡分岐があり、3つの処理を省略して元の共有後処理へ合流する。原条件のまま残る89/0Eの資源/状態更新や、EX固有の結果確定へ直接飛ばさない。[未設置制御部](../analysis/battle-skip/README.md)は元計算receiptとexact D0分岐だけをモデル確認した。

**入力issuerとHP表示が揃っていないため設置不可。** prefix一致だけを入力の真正性とせず、原prompt/menu、release/press、cancel、actor/recipient条件を独立に確認する。未分類技能を通常flagだけで許可しない。制御部を現在のcoreへ混ぜていない。

[EX固有ステージタイトル候補](../analysis/presentation/STAGE_TITLE.md)は原sprite演出を保つ。任意title recipe込みのwrapper CRCと原BOOT preimageの非重複を確認し、媒体dry planは60sector候補まで。媒体書込み・ゲーム確認は未実施。

## 入力・表示の現在の境界

元promptのmenu種別・選択位置・mapped入力・通常/移動後/敵側callerを独立確認した。□だけの押下、同promptでのrelease、再promptでの失効を持つissuerを準備中。元の確認入力へ補助し、raw入力bankを書き換えない。

EXにも元のVRAMメタデータをRAMへStoreImageする経路がある。転送完了後の小さな不変metadata捕捉が候補だが、GPU完了と所有世代、最初のskip前に準備できることは未確定。SRW3の抽出metadata流用や元ゲーム状態処理の再実行で代用しない。

MAP兵器のキャラクターcut-in除外は追加要件。対象機体・武器の例を確認中で、通常MAP効果や能力/資源処理を一括省略しない。
