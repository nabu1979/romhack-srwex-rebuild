# SRW3からの適用計画

## 参照基準

確認日：2026-10-25。SRW3参照commit：`a2c50c9decf5aec9b9186f33ccc76a5519e20450`。

- [SRW3 README](https://github.com/nabu1979/romhack-srw3-rebuild/blob/a2c50c9decf5aec9b9186f33ccc76a5519e20450/README.md)
- [現行要件](https://github.com/nabu1979/romhack-srw3-rebuild/blob/a2c50c9decf5aec9b9186f33ccc76a5519e20450/requirements/CURRENT_SCOPE.md)
- [CHD単体skip](https://github.com/nabu1979/romhack-srw3-rebuild/blob/a2c50c9decf5aec9b9186f33ccc76a5519e20450/analysis/ps1-ui/battle-skip/chd-native-resumption/README.md)
- [再現・EX移植手順](https://github.com/nabu1979/romhack-srw3-rebuild/blob/a2c50c9decf5aec9b9186f33ccc76a5519e20450/analysis/ps1-ui/battle-skip/chd-native-resumption/PORTING_PROCEDURE.md)
- [戦闘関連I/O設計](https://github.com/nabu1979/romhack-srw3-rebuild/blob/a2c50c9decf5aec9b9186f33ccc76a5519e20450/analysis/ps1-ui/expanded-ram-cache/BATTLE_IO_REVIEW.md)

参照資料の旧「EXへ並行着手しない」はSRW3側の当時の工程条件。EXの現在の許可範囲は[現行範囲](../requirements/CURRENT_SCOPE.md)に従い、repo整理だけとする。参照資料に過去の未検証表現が残る場合は、後日の具体的な本人確認記録と区別する。

## 再利用する原則

- 元媒体と版をhashで固定し、出力を別versionへ生成する。
- 計算→演出選択→共有後処理→結果表示→元結果確定を分離し、原処理を一回だけ通す。
- 通常攻撃と移動後攻撃のcallerを同じと仮定しない。敵側反応、撤退台詞、VM call/returnも保全する。
- 8 MiB独立bank検査を行い、元値を復元する。標準2 MiBのmirrorを空きRAMと誤認しない。
- 低RAM stagingへ読み込み、長さ/CRC→CPUコピー→コピー先CRC→命令cache flush→変更前命令照合→hook公開の順を守る。未成立時は通常ゲームへ戻す。
- 画像の不変素材と毎回の配置context/VRAM packetを分ける。古い描画packetやHP等の進行状態を保持しない。
- 音楽はsource/sequenceの寿命とSDKが保持するpointerを確認し、closeまで使用中entryをpinする。mutable headerと不変sourceを分離する。
- 容量不足・未知形式・不一致では元処理へ戻す。元heapを根拠なく縮小して空きを作らない。

## EXで独立して確定するもの

媒体版・BOOT、track構成、VM形式、命令/関数位置、入力caller、計算/commitと結果layout、特殊効果、renderer/task/callback ABI、CD loader、overlay所有領域、素材format、音声SDKのopen/stop/reset/close寿命。

**SRW3のアドレス、opcode意味、hash、script番号、5 MiB poolや64 KiB coreの配置を、そのままEXへコピーしない。** 容量・配置・hook集合はEX側を調べて決める。

## 着手許可後の工程

1. 4分割入力を順序照合して取得・hash固定。結合ZIPのCRC、媒体内部・BOOT・版・trackを確認する。
2. EX原版の同条件の表示/操作を基準に、対象プロローグ・ステージ開始・戦闘制御と頻出I/Oを調べる。
3. 元ゲーム結果を変えずskipが成立する最小経路と、拡張RAM配置を設計する。
4. hashとpreimage必須の自作patch recipeを実装し、branch/delay slot/範囲/所有権を限定確認する。
5. sector/LBA/EDC/ECC/track構成を保全して別CHD生成。限定差分、逆復元、verify、再抽出byte一致を確認する。
6. 再現手順、source commit、工具版、入力/出力hash、対応/未対応/未確認を一緒に固定する。実動確認結果は取得した範囲のみ記録する。

これは未着手の工程表。現在は媒体取得・展開を進めず、本人の開始指示を待つ。

## SRW3の証拠と限界

- skip/prologue版 CHD SHA256 `498e0a2e112c09813dcdbdab2f1d4d55516ece84f68886d5cca5d0154eafec8e` は、本人から想定どおり・移動後skip・画像乱れ解消の報告あり。全戦闘分類・全campaign証明ではない。
- 最新resident v2 CHD SHA256 `67c46714b057f0307f12a3d23083d9c73573a6ed51d895d89e4826112abba9ea` は画像/音楽A→B→A等の合成確認と媒体整合・保存読戻しを確認した段階。実ゲーム/DMA/SPU/体感速度は未確認。
- 上記いずれもEXでの動作・効果を証明しない。原版と同じ起動待ちを改修不具合と推定せず、必要なら同条件で比較する。
