# EX：v6修正と残項目の統合ソース確認

2026-10-25。本人試用を進行条件とせず、v6のbank3／zero表示metadata・CPU描画script寿命修正に、別保存していたタイトル人物描画抑止・fade短縮・MAP開始索引再利用を組み合わせて確認した。v6診断付き配布物は変更しない。新CHDは生成・配布していない。

## 組合せ

- `implementation/build_core.py --battle --map-cutin --title-character --title-fade --map-index`
- 原版BOOT/MAP_EFFを私的入力として指定する。各recipeは原SHAと変更前byteを要求する。
- diagnosticはOFF。索引と拡張診断はコード領域を共有するため同時指定を拒否する。
- 新タイトル人物処理は描画だけを抑止し、元job・パレット係数・同期・後処理を維持する。本人が画面で確認したものではない。
- fadeは専用rampだけ16更新から4更新へ短縮し、同じ端点と完了信号を保持する。
- 索引は不変の開始位置24Bだけを再利用する。画像payloadを常駐化せず、元低RAM消費先とSDKは変えない。
- 会話ウィンドウ変更や英語タイトル除外は含めない。

## 確認

全source hash、CORE／wrapper、元版から再合成した最終BOOT/MAP全文を照合。capture/displayの再emitがCOREと一致、34 hookは重複なし・元命令一致、全領域非競合。修正済みdisplay5120B・capture838B、索引cold init／root invalidate、最終MAP CRCと捕捉認証の一致を独立に確認した。

媒体plannerも原入力から読取専用で通し、組合せ後のsector計画とhashを保存した。writerは実行していない。実ゲームのスキップ・表示・索引再利用の成功、全map／全技能への対応は未確認。

機械検証値は[INTEGRATED_SOURCE_VALIDATION.json](INTEGRATED_SOURCE_VALIDATION.json)。既存配布は[v6](CANDIDATE_V6.md)。次の媒体化ではこの組合せか診断付き修正版かを明示し、両者を同じ配布物として扱わない。

## v6寿命修正との統合

専用snapshot `0x80250000` とcapture公開ABIを統合。最終MAPは前統合版と同一、CRC `34cd318c`、限定HP script 3範囲も不変。copy完全性・世代認証を維持し、34 hook・全領域・初期化・索引無効化の整合を独立確認した。媒体計画だけを再生成し、統合CHDは作成していない。v6の本人試用結果もまだ未確認。
