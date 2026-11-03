# EX v8：タイトル終了の暗転除外

旧版の記録。本文の状態・候補名・検証範囲は当時のもの。現行は[v10受入済み](DMA_PACKET_V10.md)、版ごとの後続確認は[旧版索引](HISTORY.md)を参照。

完成採用済みv7からの追加変更は、タイトル終了で画面を暗転せず、タイトルだけ消してMAPへ戻る処理に限定する。本人指示 `1792974115.880539`。v7は比較基準として保全する。

## 内容

EX固有のMAP script終了暗化と直後のBOOT caller明化、各3byteを元VMの次命令分岐へ置換。タイトル入口fade、後続の既に明るい場合のfade呼出、日本語タイトル・人物抑止・signal/wait/return・resource処理を保持する。全fadeの無効化ではない。

`--title-exit` は明示option。v7のfade短縮と重なる2operandだけ、元recipe所有者・既存値64・指定offset一致時に上書きを許容。他の衝突は拒否。原BOOTと最終MAPの認証は維持し、限定HP script範囲は不変。

## 確認と限界

原入力4partと比較v7の4partをDriveから復元し、全hash・ZIP CRC・媒体/BOOT識別を再確認。v7 CORE/wrapper/MAPを再生成して旧hashと完全一致した。EX元MIPSによる分岐・phase reset・色・暗化明化端点、入口/cleanup保持を独立確認。新規エミュレータ導入・SRW2住所の流用はしていない。

2026-10-26、本人はv8について「想定通り動作した」と報告（Slack EX thread `1792895020.585919`、message `1792975736.163329`）。タイトル終了暗転除外を本人の試した範囲で正常確認済みとし、v7正式採用を引き継ぐ現完成基準はv8とする。全MAP・全技能の網羅確認ではない。RAM 8 MiB設定のDuckStationで旧ステート復帰なしに起動する。通常ゲーム内セーブは可。

## 媒体・配布

`SRWEX_v8.chd` 347250405 bytes、SHA256 `7fa6c64b6e3b3adcfef099d812d98a8a5351779e41d56efaef87607e1568837f`。verify・両track再展開579259968B全byte一致・61sector逆復元原SHA・音声pregap150sector保全を確認。source commit `932ae9434025e255dcc5e6afe0d4b359d43d8163`。非公開EX/agent-workへ4分割ZIP・説明・manifestを保存し、全6file全内容読戻しSHA一致とownerのみの権限を確認した。
