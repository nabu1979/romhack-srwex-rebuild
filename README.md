# romhack-srwex-rebuild

PS1版『スーパーロボット大戦EX』のゲームシステムを維持し、SRW3で確立したCHD単体改修の方針・手順を適用する非公開プロジェクトです。

## 現在地

**2026-10-25：v2で本人がMAP兵器カットイン除外を確認。戦闘スキップは通常・移動後・反撃で□決定後も通常演出になる。v4実ステートで最初の拒否原因を特定：元のdescriptor bank3をbank0として検査していた。別途、zero表示4行の捕捉不足も確認。元registryを変えず、同epochの21行を認証して表示中だけ貸出・完全復元する最小修正を実装・独立レビューし、CHD verify・再展開全byte一致・agent-work保存・全6file読戻し一致まで確認。本人のv5試用でもスキップできず、未解決（message `1792923346.211029`）。追加ステートでB9のscript寿命不足を確認。認証したCPU描画scriptを専用領域へ保全するv6修正を実装し、限定VM閉包・世代・コピー完全性・原処理との後段整合を独立検証。v6 CHDのverify・両track全byte再展開一致・逆復元を確認し、agent-workへ保存、全6fileを全内容読戻し一致まで確認。実動成功は未確認。タイトル人物抑止・fade・索引再利用との統合ソースも独立検証済み。v6配布物には統合せず、統合CHDは未生成。**

作業容量を確保し、Driveの4分割入力を取得した。外側ZIP内の原ZIPと、その中のBIN 2本・CUEについて全CRCとSHA256を確認。原版BOOTは `SLPS_025.29`、volume IDは `SLPS_02529`。Track 1はMODE2/2352、Track 2はAUDIOである。

[入力・検証一覧](docs/INPUTS.json)、[原版構造](docs/ORIGINAL_BASELINE.md)。改修CHD生成・verify・再抽出一致済み。全sector EDC/ECC正常やエミュレーター実動は未確認。ファイル名だけで識別したものではないが、全地域・改訂版互換性は主張しない。

原版の無改変CHDは、両trackの再抽出全byte一致・音声pregap保全・verifyを確認し、本人指定の非公開Driveへ保存した。4分割ZIPをDriveから全内容再読込みし、全partのSHA256一致を確認済み。改修候補とは別物である。

## 改修方針

- PS1版EXの戦闘・育成・シナリオ・会話・保存形式を維持する。
- 8 MiB RAM設定の対応DuckStation向けCHD単体版を目標とする。CHDだけでエミュレーター設定が変わるとはしない。
- SRW3と同様、プロローグのテロップ演出、ステージタイトル表示、□による戦闘スキップ、追加RAMを利用した繰返し読込み削減をEXへ適用する。EX固有の実処理・対応箇所を確認してから組み込む。
- タイトル時のキャラクターcut-inを除外する（次回候補用。日本語タイトルと完了処理を保全）。EXの英語タイトル除外は対象にしない。
- 一部MAP兵器のキャラクターcut-inだけを除外する。対象演出を特定し、MAP攻撃の範囲・効果・消費・結果確定は保持する。
- SRW3のカイ・シデン固有の精神コマンド変更や廃止済みSFC仕様移植はEXへ持ち込まない。
- 会話ウィンドウ変更はEXへ取り込まず、元の表示を保持する。
- APK／PortMasterは開発対象にせず、SRW3側の既存研究を参照する。

## 読む順序

1. [現行範囲・停止条件](requirements/CURRENT_SCOPE.md)
2. [SRW3からの適用手順と未確認事項](docs/SRW3_PORTING_PLAN.md)
3. [Drive入力一覧](docs/INPUTS.json)
4. [原処理調査・部品実装の現在地](docs/CURRENT_ANALYSIS.md)

SRW3の完成基準は `10b3cf948b99e16ca9bc5906ca429b4b3ecfc79a`。現行要件は最新main `10b012316b654532070ddff5b3f4336ddf877293` を再取得して照合した。本人が試した範囲で正常動作と戦闘スキップを確認した版を参照する。画像は元処理に戻し、音楽の不変raw読込み結果だけをキャッシュして元の低RAM宛先・SDK処理へ返す構成であり、画像常駐版や高RAM音声pointerの直接利用を採用基準にしない。EXの動作成功を意味しない。

最新の修正内容は[v6試用候補](docs/CANDIDATE_V6.md)。[v5試用候補](docs/CANDIDATE_V5.md)は比較用に保全。診断経緯は[v3／v4診断候補](docs/DIAGNOSTIC_CANDIDATE.md)。比較基準の設定・修正は[v2試用候補](docs/CANDIDATE_V2.md)を参照。初回の内容と不具合は[v1記録](docs/INITIAL_CANDIDATE.md)として区別する。

[残項目との統合ソース確認](docs/INTEGRATED_SOURCE_CHECKPOINT.md)はv5配布と区別する。

## 保存方針

次回以降の生成成果物は、既存の非公開Drive `Projects/romhack-srwex-rebuild/agent-work` へ保存する。保存前に現行フォルダと権限を再取得し、本人の整理を保持する。今回保存済みの初回候補は `game-images` にあり、移動指示とは扱わない。

Gitには自作ソース、再現手順、要件、照合hash、集約検証結果を保存します。ROM／CHD／BIN／BOOT／BIOS／抽出素材／セーブ／raw RAM／ゲーム由来生成コード／認証情報は保存しません。元媒体・既存成果物は上書きしません。現在地を更新し、細かな経緯はGit履歴へ委ねます。
