# EXの研究結論

現完成基準は[v10](DMA_PACKET_V10.md)。2026-11-03、本人は敵ターン停止が直ったと報告し受領した（`1793691825.406799`）。以下は後から再利用するための結論であり、作業日誌ではない。版別の状態は[旧版索引](HISTORY.md)、仕様は[現行範囲](../requirements/CURRENT_SCOPE.md)、再現入口は[ビルド・検証](BUILD_AND_VERIFY.md)へ集約する。

## 1. CPU拡張RAMとDMA到達範囲は別

v9は実際のGPU packetを `0x80260000/0x80260A00` へ移した。本人の停止ステートではCPUが8 MiBを利用できても、RAM_SIZE `0x0888` は2 MiBのDMA窓だった。GPU DMAの範囲外読取りでbus-errorが残り、後続SPU完了待ちを妨げる配置上の欠陥があった。前のHP確定・表示task終了・pointer復元が済んでいることだけではDMAの健全性を証明できない。

v10は原版の低RAM GPU bank `0x80190A1C/0x8019001C`（各2560B）を使用し、高RAMはCPUによる計5120Bの退避先だけにする。開始・終了のDrawSyncと所有権確認を通して退避復元する。DICRを強制クリアして待ちを突破する処理は採らない。

一次資料と観測した割込み状態は[DMA修正記録](DMA_PACKET_V10.md)に保持する。最初にエラーbitを立てた命令の実行履歴は未取得である。保存形式82だけでAndroidビルドを一意に特定したとはしない。

## 2. metadataの所在と寿命を別々に認証する

診断v3/v4の最初の拒否B8は、未登録bank0を前提にした認証と必要行の不足に由来した。原数字/HP描画はbank3を使う。自然処理直後の21行（数字・ゲージ17行とzero用4行）は正常でも、拒否時には表が別用途に使われていた。

v5はbank3の登録・容量・連鎖終端を認証して必要metadataを捕捉し、描画中だけ借用して退役後に復元した。registry全体や画像payloadの高RAM移行、件数guardの撤去は採らない。v9以降のMISSでは必要46descriptor・644Bへ拡張する。[実ステート証拠](SKIP_RUNTIME_FINDINGS.md)、[捕捉契約](../analysis/result-display/CAPTURE.md)、[F表示仕様](F_STYLE_V9.md)を参照。

## 3. CPU scriptも一時領域に残るとは限らない

v5の追加2ステートは同じ最初のB9拒否を保持し、独立した2失敗とは数えない。この試行ではB8を通過したが、元MAP一時領域が再利用されていた。後刻のRAMと拒否時の凍結記録を混同しない。

v6は自然読込み時に完全CRCで認証したCPU script全53826Bを専用snapshotへ保全した。元source基点と描画用基点・世代を分離し、限定HP3rootの97命令・18相対edge・6子entryが同root内の命令境界に閉じることを要求する。元global bank・画像・SDK宛先は変更しない。CRCを外して通す方式は採らない。本人はv6でスキップ正常を報告した（`1792925345.349249`）。[v6修正](CANDIDATE_V6.md)、[閉包検査](../analysis/result-display/hp_script_closure.py)を参照。

## 4. 元の戦闘経路を保全して表示だけを短絡する

□受付は正規の通常/移動後/敵側確認画面、release→単独押下、menu・元command・VM prefixを認証する。元計算→短絡分岐→共有資源/効果処理→限定結果表示→元の結果確定一回を維持する。未知の特殊結果、回復、代替対象等は元演出へ戻す。

EXは元からBGM準備→完了待ち→最終確認の順。Fに揃える目的だけで順序を移設しない。MISSと命中0は区別し、非攻撃や撃破済み相手の無反撃をMISSにしない。EX/Fの数字・ゲージ17spriteの画素/形状一致に基づき、paletteの計15byteだけを補正した。Fの技能maskをEXへ流用しない。[制御契約](../analysis/battle-skip/README.md)、[F比較根拠](F_STYLE_V9.md)を参照。

## 5. 演出の入口・描画・cleanupを区別する

- MAP兵器cut-in：v1は分岐表起点を0x36と誤認し隣接effect4Fにも触れた。v2で0x32と確定し、原版から作り直して対象共通前段の3byteだけを変更。元準備と完全cleanupへ戻す。対象はサイフラッシュ349/354、サイコブラスター368で、全MAP兵器ではない。[v2](CANDIDATE_V2.md)
- タイトル人物：job自体を消さず、描画enable C3→disable C4の2箇所だけを変更。全13job・共有palette・同期・完了を保持。[人物描画recipe](../analysis/presentation/TITLE_CHARACTER_CANDIDATE.md)
- タイトルfade：専用operand 3箇所の16→64変更で16更新→4更新。同じ端点を保持。v8は終了暗化と直後明化の各3byteだけを除外し、入口fadeや他のfadeを残す。[fade](../analysis/presentation/TITLE_FADE_CANDIDATE.md)、[終了暗転](../analysis/presentation/TITLE_EXIT_NO_BLACKOUT.md)

## 6. 再利用するのは不変データだけ

音楽は成功した不変raw chunkを追加RAMへ保持し、cache hitでも元低RAM宛先・padding・元SDK/SPU経路・完了通知へ戻す。画像の読込み・復号・正規化・描画は元処理を維持する。[音楽cache](../analysis/music-cache/README.md)

MAP開始はEFFECT.BINの不変索引24Bだけを再利用し、scope・generation・identityが合う場合に同じヘッダ2048Bの読込み3回を省く。rootでactive/validを失効させ、画像payloadは保持しない。[索引契約](../analysis/map-start-index/README.md)

## 検証の強さと限界

- **静的・合成試験**：原hash/preimage、34hook、領域非重複、生成MIPSのABI・branch/load delay・取消・反復・故障経路。v10記録は30試験入口、失敗0。GPU/SDK等のstubを含み、実ゲーム実行ではない。
- **媒体**：CHD verify、両track全579259968B再展開一致、変更sectorの逆復元原SHA一致。未変更sectorのparityを勝手に修復せず、全sector EDC/ECC正常とは主張しない。
- **配布**：v10の9file全内容読戻し、4part結合ZIP CRC/CHD hash、source ZIP全114本文一致を記録。
- **実動**：本人のv10敵ターン停止修正確認と受入。全MAP・全技能・全戦闘条件、実機、全DuckStationビルド、体感性能の網羅保証ではない。

機械記録は[V10_VALIDATION.json](V10_VALIDATION.json)、配布と受入原文は[DISTRIBUTION.json](DISTRIBUTION.json)。今回の文書整理は再ビルド・再配布・新たな実動試験ではない。
