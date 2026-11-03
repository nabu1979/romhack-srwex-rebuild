# SRW3から引き継いだ原則と出典

## 参照基準

確認日：2026-10-25。SRW3参照commit：`10b3cf948b99e16ca9bc5906ca429b4b3ecfc79a`。

- [SRW3 README](https://github.com/nabu1979/romhack-srw3-rebuild/blob/10b3cf948b99e16ca9bc5906ca429b4b3ecfc79a/README.md)
- [現行要件](https://github.com/nabu1979/romhack-srw3-rebuild/blob/10b3cf948b99e16ca9bc5906ca429b4b3ecfc79a/requirements/CURRENT_SCOPE.md)
- [CHD単体skip](https://github.com/nabu1979/romhack-srw3-rebuild/blob/10b3cf948b99e16ca9bc5906ca429b4b3ecfc79a/analysis/ps1-ui/battle-skip/chd-native-resumption/README.md)
- [再現・EX移植手順](https://github.com/nabu1979/romhack-srw3-rebuild/blob/10b3cf948b99e16ca9bc5906ca429b4b3ecfc79a/analysis/ps1-ui/battle-skip/chd-native-resumption/PORTING_PROCEDURE.md)
- [戦闘関連I/O設計](https://github.com/nabu1979/romhack-srw3-rebuild/blob/10b3cf948b99e16ca9bc5906ca429b4b3ecfc79a/analysis/ps1-ui/expanded-ram-cache/BATTLE_IO_REVIEW.md)

EXの現完成基準は[v10](DMA_PACKET_V10.md)。本書は移植元の出典と再利用する原則を残す資料であり、現況や未着手の工程表ではない。SRW3の検証結果をEXの成功証拠へ転記しない。2026-10-25にはSRW3 main `10b012316b654532070ddff5b3f4336ddf877293` のREADME・要件とも照合した。

## 再利用する原則

- 元媒体と版をhashで固定し、出力を別versionへ生成する。
- 計算→演出選択→共有後処理→結果表示→元結果確定を分離し、原処理を一回だけ通す。
- 通常攻撃と移動後攻撃のcallerを同じと仮定しない。敵側反応、撤退台詞、VM call/returnも保全する。
- 8 MiB独立bank検査を行い、元値を復元する。標準2 MiBのmirrorを空きRAMと誤認しない。
- 低RAM stagingへ読み込み、長さ/CRC→CPUコピー→コピー先CRC→命令cache flush→変更前命令照合→hook公開の順を守る。未成立時は通常ゲームへ戻す。
- 画像は元の読込み・decode・正規化・描画へ戻した完成版を採用基準とする。正規化済み画像の高RAM常駐、古い描画packetやHP等の進行状態の保持は導入しない。
- 音楽は成功したraw chunkのみ保存する。ヒット時も元の低RAM宛先へセクタ末尾paddingを含めてコピーし、元SDK・SPU・sequence開閉経路を通す。高RAMpointerのSDK直接参照やcloseまでの長期pinを再導入しない。
- CDキューやSDKの未完了処理をキャッシュhitが追い越さない。成功完了時のjob世代・入力識別・宛先を照合し、元の完了通知とキュー減算を一度だけ行う。未知形式・失敗・不一致時はcacheをpublishしない。
- 容量不足・未知形式・不一致では元処理へ戻す。元heapを根拠なく縮小して空きを作らない。

## EXで独立して確定するもの

媒体版・BOOT、track構成、VM形式、命令/関数位置、入力caller、計算/commitと結果layout、特殊効果、renderer/task/callback ABI、CD loader、overlay所有領域、素材format、音声SDKのopen/stop/reset/close寿命。

**SRW3のアドレス、opcode意味、hash、script番号、5 MiB poolや64 KiB coreの配置を、そのままEXへコピーしない。** 容量・配置・hook集合はEX側を調べて決める。

## 再現に残す工程原則

1. 4分割入力を順序照合して取得・hash固定。結合ZIPのCRC、媒体内部・BOOT・版・trackを確認する。
2. EX原版の同条件の表示/操作を基準に、対象プロローグ・ステージ開始・戦闘制御と頻出I/Oを調べる。
3. 元ゲーム結果を変えずskipが成立する最小経路と、拡張RAM配置を設計する。
4. hashとpreimage必須の自作patch recipeを実装し、branch/delay slot/範囲/所有権を限定確認する。
5. sector/LBA/EDC/ECC/track構成を保全して別CHD生成。限定差分、逆復元、verify、再抽出byte一致を確認する。
6. 再現手順、source commit、工具版、入力/出力hash、対応/未対応/未確認を一緒に固定する。実動確認結果は取得した範囲のみ記録する。

実際のコマンドと現行flagsは[再現・検証](BUILD_AND_VERIFY.md)、採否と原因は[研究結論](CURRENT_ANALYSIS.md)を参照。

## SRW3の証拠と限界

- 完成基準commitは `10b3cf948b99e16ca9bc5906ca429b4b3ecfc79a`。最終CHD SHA256は `bd84cff4b85d738c3f4a0f4d1400bd7946391bb39bcfba73aca720897a735170`。
- 本人は確認した範囲の正常動作と戦闘スキップを報告し、一旦完成とした。全campaign・全分類・全性能の保証ではない。
- [画像を元処理へ戻した判断](https://github.com/nabu1979/romhack-srw3-rebuild/blob/10b3cf948b99e16ca9bc5906ca429b4b3ecfc79a/analysis/ps1-ui/expanded-ram-cache/image-bypass-diagnostic/README.md)と[音楽raw chunk cache](https://github.com/nabu1979/romhack-srw3-rebuild/blob/10b3cf948b99e16ca9bc5906ca429b4b3ecfc79a/analysis/ps1-ui/expanded-ram-cache/music-chunk-cache-native/README.md)を採用基準とする。旧resident-v2の画像常駐と音声直接参照はEXの実装方針にしない。
- 合成モデルの一致だけでは画面遷移やゲーム全体の正常性を証明できない。EXの媒体解析・必要最小限の実動確認を別に行う。
- 原版と同じ起動ロゴ待ちを改修不具合と推定しない。起動ロゴ待ち短縮は今回の移植対象ではない。
