# v10: GPU packet DMA 到達範囲の修正（受入済み）

## 確認した不具合

v9試用中の敵ターン停止について、本人提供の2つのステートを比較した。VBlankカウンタは4,958進んだが、VMは次の戦闘BGM準備（80011CF6）、SPU転送完了イベント待ちのまま。前の結果表示・HP確定は完了し、表示taskとqueueは空、元GPU pointerは復元されていた。実行そのものの停止ではない。

DMA完了フラグとbus-error bit15が残り、I_STAT=1、I_MASK=1D、割込み線状態=9。DMA線はhighだがCPU側のDMA割込みラッチがなく、次の立上りが生じない。SPUイベント、IRQ dispatcher、DMA4 callbackは有効で破損していない。

保存形式82に対応するDuckStation公式revision `1ef1a2d3f4e473df3ddf461e9334bf654d374454` では、保存RAM_SIZE=0888は2MiBのDMAアクセス窓を指定する。一方v9はGPU packetを00260000/00260A00に移していた。この読取りはDMA bus errorを生じる。CPU fastmemは搭載RAMの8MiBを使えるため、CPU用の拡張RAMが動くことはGPU DMA到達性の証明にならない。後続の正常転送はbus-error bitを消さない。

これはv9の配置上の欠陥を示す。提供ステートは既にエラー発生後であり、最初にbit15を立てた命令の実行履歴までは取得できていない。保存形式番号だけで本人のAndroidビルドを一意に特定したとは扱わない。

一次根拠:
- [公式v82 bus.cpp](https://github.com/stenzek/duckstation/blob/1ef1a2d3f4e473df3ddf461e9334bf654d374454/src/core/bus.cpp): UpdateMappedRAMSize、CanUseFastmemForAddress
- [公式v82 dma.cpp](https://github.com/stenzek/duckstation/blob/1ef1a2d3f4e473df3ddf461e9334bf654d374454/src/core/dma.cpp): CheckForBusError、CompleteTransfer
- [公式v82 interrupt_controller.cpp](https://github.com/stenzek/duckstation/blob/1ef1a2d3f4e473df3ddf461e9334bf654d374454/src/core/interrupt_controller.cpp): エッジ検出と保存形式

## 最小修正

GPU packetは原版の80190A1C/8019001C、各64×40=2560byteを使用する。拡張RAM80260000/80260A00はCPUによる退避先だけとし、GPUに渡さない。

開始時は原SDK DrawSync成功後にepoch・結果同一性・資源所有を再確認し、両bankの全byteを退避する。終了時はtask/queueの排出とDrawSync成功、所有確認の後に全byteを復元して返却する。開始前の失敗は借用せず原経路へ、借用後の異常は既存fault経路で保持する。

MISSの46descriptor、命中0、数字/HP同期、metadataの退避復元、script寿命、元の戦闘計算・結果確定、既存の採用機能は変更しない。DICRを強制クリアして待ちだけを通す処理は追加しない。

## 検証と試用

合成MIPS試験ではGPU/SDK実行はstubである。低RAM範囲、全5120byteの退避復元、開始前フェンス失敗時の非変更、終了フェンス失敗時の返却禁止を検査する。配布時点では実画面・敵ターン連続実行は未確認だった。2026-11-03、本人から「直っている。受領するのでrepo更新してね」（Slack `1793691825.406799`）との報告を受け、本人の試した範囲で敵ターン停止の修正を確認済み、v10受入済みとする。全MAP・全技能・全戦闘条件の網羅確認や、dotによる実機・エミュレータ実行確認とは区別する。

試用はエミュレータを再起動し、修正版CHDを起動してゲーム内セーブから行う。停止ステートにはv9の常駐コードとDMAエラー状態が含まれるため、CHDだけを交換してそのステートを再読込みしても修正版の検証にならない。旧v8/v9と元セーブは保持する。
