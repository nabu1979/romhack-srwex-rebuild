# romhack-srwex-rebuild

PS1版『スーパーロボット大戦EX』の戦闘・育成・シナリオ・会話・保存形式を維持し、操作・表示・読込みを改善する非公開のCHD単体改修です。

## 現完成基準

**v10受入済み（2026-11-03）**。本人が敵ターン停止の修正を確認し受領しました（Slack `1793691825.406799`）。確認範囲は本人の試用範囲です。全MAP・全技能・全戦闘条件の網羅確認ではありません。

対象は **RAM 8 MiB設定の対応DuckStation**。CHDはエミュレーター設定を変更しません。CPUから8 MiBが見えることと、GPU DMAの到達範囲は別です。

- プロローグの対象ナレーション除外とR1早送り。
- MAP上のステージタイトル、人物カットイン除外、fade短縮、終了時の暗転除外。
- 正規確認画面の□による限定戦闘スキップ、F基準のMISS・命中0・数字/HPゲージ表示。
- 指定MAP兵器の人物カットイン除外、音楽rawキャッシュ、MAP開始の不変索引再利用。
- 未分類の戦闘条件は元演出へ戻し、元の計算・資源消費・結果確定を保持。

詳細な対象・除外事項は[現行仕様](requirements/CURRENT_SCOPE.md)を参照してください。

## 調べたい内容から読む

1. [研究索引](docs/RESEARCH_INDEX.md)：結論・原処理の証拠・実装の対応表。
2. [研究結論](docs/CURRENT_ANALYSIS.md)：失敗原因と採用した設計、検証の限界。
3. [再現・ビルド・検証](docs/BUILD_AND_VERIFY.md)：原版入力、実行順、確認項目。
4. [v10 DMA修正](docs/DMA_PACKET_V10.md)：敵ターン停止の証拠と低RAM GPU bankの退避復元。
5. [旧版・判断の索引](docs/HISTORY.md)：比較に必要な変更点と当時の検証記録。

## v10受入済み配布

[保存フォルダ](https://drive.google.com/drive/folders/1gSNzq11KGoivub3VIVqb4BhSs0QJ7zLv)（Drive ID `1gSNzq11KGoivub3VIVqb4BhSs0QJ7zLv`）。ソースcommit `bd68c2e887a5190558c38504b0b6601ac1a6515c`。9fileの全内容読戻しhash、4part結合ZIP CRC・CHD hash、source ZIP全114本文の一致を確認。2026-11-03に本人が敵ターン停止の修正を確認し受領（`1793691825.406799`）。本人の試した範囲に限る。旧v8/v9とowner-only共有を保持。

- [SRWEX_v10_source.zip](https://drive.google.com/file/d/1UyedPjPfM7wPBVQu_XzSJWmlIszCqIMn/view?usp=drivesdk)
- [SRWEX_v10.zip.001](https://drive.google.com/file/d/1NiDxxrCD9Lq3CmbGiu4goHDnk0XR4vUH/view?usp=drivesdk)
- [SRWEX_v10.zip.002](https://drive.google.com/file/d/18AWOEb_u5Khs8rF_s02j3WXoftkuPJTG/view?usp=drivesdk)
- [SRWEX_v10.zip.003](https://drive.google.com/file/d/1N-Wc1-KzOVSoM4dXg-Jkr_-oP2xem2eO/view?usp=drivesdk)
- [SRWEX_v10.zip.004](https://drive.google.com/file/d/1kZTXIvmeq7IImniEzxe5gHsRM_kXgEmB/view?usp=drivesdk)

再起動してv10 CHDを起動し、ゲーム内セーブから確認すること。停止時のv9ステートには古い常駐コードとDMAエラーが残るため、そのまま再読込みしない。[原因・修正・試用条件](docs/DMA_PACKET_V10.md)、[配布記録と全file ID](docs/DISTRIBUTION.json)。source ZIPはソースcommit時点であり、この後続の配布リンク・受入記録追記は含まない。

## 保存方針

Gitには自作ソース、再現手順、要件、照合hash、集約検証結果を保存します。ROM／CHD／BIN／BOOT／BIOS／抽出素材／セーブ／raw RAM／ゲーム由来生成コード／認証情報は保存しません。元媒体・既存成果物は上書きしません。

成果物の保存先は既存の非公開Drive `Projects/romhack-srwex-rebuild/agent-work`。保存時には現行フォルダと権限を再確認し、本人の整理とowner-only共有を保持します。初回v1の `game-images`、旧v8/v9などの比較資料は移動・削除しません。日々の作業経緯はGit履歴へ委ねます。
