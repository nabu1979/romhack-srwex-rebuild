# 旧版・判断の索引

現完成基準は[v10](DMA_PACKET_V10.md)。旧版の資料は原因追跡と再現のために保持する。本文中の「候補」「未確認」「現基準」はその版の記録時点を指し、現行状態を上書きしない。日々の進行・再試行はGit履歴を参照する。

## 採用に至った変更

| 版 | 判断と結果 | 詳細・記録 |
| --- | --- | --- |
| v1 | プロローグは本人確認。MAP分岐起点誤認、skip未成立、内部BOOT名がSRW3と衝突 | [初回候補](INITIAL_CANDIDATE.md)、[識別調査](DUCKSTATION_IDENTITY.md) |
| v2 | 分岐起点を修正し対象MAP cut-in除外を本人確認。skipは未成立 | [v2](CANDIDATE_V2.md) |
| v3/v4 | 最初のB8拒否を凍結。bank3・zero用4行・metadata再利用を特定 | [診断候補](DIAGNOSTIC_CANDIDATE.md)、[実記録](SKIP_RUNTIME_FINDINGS.md)、[抽出器](SKIP_DIAGNOSTIC_EXTRACTION.md) |
| v5 | bank3/21行を修正。次のB9拒否はscript一時領域の再利用 | [v5](CANDIDATE_V5.md)、[検証](CANDIDATE_V5_VALIDATION.json) |
| v6 | 認証済みCPU scriptを保全。本人がskip正常を報告（`1792925345.349249`） | [v6](CANDIDATE_V6.md)、[検証](CANDIDATE_V6_VALIDATION.json) |
| v7 | 人物抑止・fade短縮・索引を統合、診断OFF。本人正常報告と正式採用（`1792927186.774089`、`1792927259.681739`） | [v7](CANDIDATE_V7.md)、[検証](CANDIDATE_V7_VALIDATION.json)、[統合checkpoint](INTEGRATED_SOURCE_CHECKPOINT.md)、[統合検証](INTEGRATED_SOURCE_VALIDATION.json) |
| v8 | タイトル終了暗転だけを除外。本人「想定通り動作した」（`1792975736.163329`） | [v8](RELEASE_V8.md)、[検証](V8_VALIDATION.json)、[配布](DISTRIBUTION_V8.json) |
| v9 | F表示統一。高RAM GPU packet配置に欠陥、敵ターン停止が発生。完成基準にしない | [v9](F_STYLE_V9.md)、[検証](V9_VALIDATION.json)、[配布](DISTRIBUTION_V9.json) |
| v10 | GPU packetを原低RAMへ戻しCPU退避復元。本人が停止修正を確認して受領（`1793691825.406799`） | [v10](DMA_PACKET_V10.md)、[検証](V10_VALIDATION.json)、[現配布](DISTRIBUTION.json) |

本人確認はいずれも試した範囲に限る。部品単位の静的検証・媒体一致とは別の証拠であり、全技能や全MAPの保証へ拡張しない。

## 正本とsnapshot

- v10ソース：`bd68c2e887a5190558c38504b0b6601ac1a6515c`。
- v10配布記録：`0c44f69ad67509e8803b7cfb5e9811fce66bd28f`。
- v10受入記録：`005342b2e631236e2c10eab8f3938673dd90e0e0`。
- 配布source ZIPはソースcommit時点の114本文。後続の配布リンク・受入記録・文書整理は含まない。
- v7の正式採用は内容の採用であり、実ファイル名 `SRWEX_candidate_v7.chd` の変更ではない。
- 旧v2などの配布当時の正本は各版source commitとGit履歴。当時の `DISTRIBUTION.json` を現v10配布表と取り違えない。

## 無改変原版との区別

無改変CHDは347240500 bytes、SHA256 `e816d05359f6aad5f2db4883c9ea71f357729bfb76d04ff9992062b512cb6655`。両track再抽出全byte一致、音声pregap150sector、verify、Driveの全4part読戻しSHA256一致を記録した。改修機能を含まない。初回改修CHDのhashは[初回候補](INITIAL_CANDIDATE.md)に保持する。
