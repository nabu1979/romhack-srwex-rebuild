# romhack-srwex-rebuild

PS1版『スーパーロボット大戦EX』のゲームシステムを維持し、SRW3で確立したCHD単体改修の方針・手順を適用する非公開プロジェクトです。

## 現在地

2026-11-03：[v10 GPU DMA範囲修正](docs/DMA_PACKET_V10.md)を本人が「直っている。受領するのでrepo更新してね」と報告し受入（Slack `1793691825.406799`）。本人の試した範囲で敵ターン停止の修正を確認済みとし、v10を現完成基準とする。30試験・CHD verify・全track再展開一致・原版逆復元の検証記録を保持する。本人の実動報告と静的・媒体検証を区別し、全MAP・全技能・全戦闘条件の網羅確認とはしない。旧v8/v9は比較用に保全する。

2026-11-03：[F方式統一v9試用候補](docs/F_STYLE_V9.md)を実装し、静的・媒体検証を完了。MISSと命中0、数字/ゲージの外観・同期をFに揃える。EXのBGM準備は既に最終確認前であり、順序は維持する。v8は受入済み完成基準として保持し、v9の実画面・本人受入は未確認。

2026-10-26：[v8追加改修](docs/RELEASE_V8.md)としてタイトル終了時の暗転だけを除く処理を実装。原MIPS・独立静的確認、CHD verify・全track再展開一致・逆復元を完了。非公開agent-workへ保存し全6file全内容読戻し一致・ownerのみを確認。本人はv8について「想定通り動作した」と報告（`1792975736.163329`）。タイトル終了暗転除外を本人の試した範囲で確認済みとし、v7正式採用内容を引き継ぐ当時v8を完成基準とした。v7比較媒体は保持し、全MAP・全技能の網羅確認とはしない。

**2026-10-25：本人はv6で戦闘スキップが正常に機能したと報告（`1792925345.349249`）。本人の試した範囲に限り確認済み。続く残項目実装指示に従い、v6を保全してタイトル人物抑止・fade短縮・MAP開始の不変索引再利用を統合したv7を生成。診断OFF／索引ONを独立確認し、CHD verify・両track全byte再展開一致・逆復元まで完了。v7は本人の明示承認後、非公開agent-workへ保存し、全6fileの全内容読戻しSHA256一致とownerのみの権限を確認。本人はv7について「正常に動作した。嬉しい」と報告（`1792927186.774089`）。本人の試した範囲で正常確認済みとして当時v7を基準とし、v6を比較資料として保全する。全MAP・全技能の網羅確認には拡張しない。続く本人発言「もうcandidateではないね」（`1792927259.681739`）に従いv7内容を正式採用。正式配布名整理は未実施で、実ファイル名は現行のまま。**

作業容量を確保し、Driveの4分割入力を取得した。外側ZIP内の原ZIPと、その中のBIN 2本・CUEについて全CRCとSHA256を確認。原版BOOTは `SLPS_025.29`、volume IDは `SLPS_02529`。Track 1はMODE2/2352、Track 2はAUDIOである。

[入力・検証一覧](docs/INPUTS.json)、[原版構造](docs/ORIGINAL_BASELINE.md)。改修CHD生成・verify・再抽出一致済み。全sector EDC/ECC正常の網羅確認は未実施。v7の実動は本人の試した範囲に限り正常報告あり。ファイル名だけで識別したものではないが、全地域・改訂版互換性は主張しない。

原版の無改変CHDは、両trackの再抽出全byte一致・音声pregap保全・verifyを確認し、本人指定の非公開Driveへ保存した。4分割ZIPをDriveから全内容再読込みし、全partのSHA256一致を確認済み。改修候補とは別物である。

## 改修方針

- PS1版EXの戦闘・育成・シナリオ・会話・保存形式を維持する。
- 8 MiB RAM設定の対応DuckStation向けCHD単体版を目標とする。CHDだけでエミュレーター設定が変わるとはしない。
- SRW3と同様、プロローグのテロップ演出、ステージタイトル表示、□による戦闘スキップ、追加RAMを利用した繰返し読込み削減をEXへ適用する。EX固有の実処理・対応箇所を確認してから組み込む。
- タイトル時のキャラクターcut-inを除外する（v7収録。日本語タイトルと完了処理を保全）。EXの英語タイトル除外は対象にしない。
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

現在の完成基準は[v10 GPU DMA範囲修正](docs/DMA_PACKET_V10.md)。旧完成基準は[v8追加改修](docs/RELEASE_V8.md)。引き継いだ統合内容は[v7正式採用内容](docs/CANDIDATE_V7.md)。配布済みの比較用正常基準は[v6試用候補](docs/CANDIDATE_V6.md)。[v5試用候補](docs/CANDIDATE_V5.md)は比較用に保全。診断経緯は[v3／v4診断候補](docs/DIAGNOSTIC_CANDIDATE.md)。比較基準の設定・修正は[v2試用候補](docs/CANDIDATE_V2.md)を参照。初回の内容と不具合は[v1記録](docs/INITIAL_CANDIDATE.md)として区別する。

[残項目との統合ソース確認](docs/INTEGRATED_SOURCE_CHECKPOINT.md)はv5配布と区別する。

## v10受入済み配布

[保存フォルダ](https://drive.google.com/drive/folders/1gSNzq11KGoivub3VIVqb4BhSs0QJ7zLv)（Drive ID `1gSNzq11KGoivub3VIVqb4BhSs0QJ7zLv`）。ソースcommit `bd68c2e887a5190558c38504b0b6601ac1a6515c`。9fileの全内容読戻しhash、4part結合ZIP CRC・CHD hash、source ZIP全114本文の一致を確認。2026-11-03に本人が敵ターン停止の修正を確認し受領（`1793691825.406799`）。本人の試した範囲に限る。旧v8/v9とowner-only共有を保持。

- [SRWEX_v10_source.zip](https://drive.google.com/file/d/1UyedPjPfM7wPBVQu_XzSJWmlIszCqIMn/view?usp=drivesdk)
- [SRWEX_v10.zip.001](https://drive.google.com/file/d/1NiDxxrCD9Lq3CmbGiu4goHDnk0XR4vUH/view?usp=drivesdk)
- [SRWEX_v10.zip.002](https://drive.google.com/file/d/18AWOEb_u5Khs8rF_s02j3WXoftkuPJTG/view?usp=drivesdk)
- [SRWEX_v10.zip.003](https://drive.google.com/file/d/1N-Wc1-KzOVSoM4dXg-Jkr_-oP2xem2eO/view?usp=drivesdk)
- [SRWEX_v10.zip.004](https://drive.google.com/file/d/1kZTXIvmeq7IImniEzxe5gHsRM_kXgEmB/view?usp=drivesdk)

再起動してv10 CHDを起動し、ゲーム内セーブから確認すること。停止時のv9ステートには古い常駐コードとDMAエラーが残るため、そのまま再読込みしない。[原因・修正・試用条件](docs/DMA_PACKET_V10.md)、[配布記録と全file ID](docs/DISTRIBUTION.json)。source ZIPはソースcommit時点であり、この後続の配布リンク・受入記録追記は含まない。

## v9試用配布

[保存フォルダ](https://drive.google.com/drive/folders/179OUUYtzI-E9FeqHU0LwejBtwShWEb-p)（Drive ID `179OUUYtzI-E9FeqHU0LwejBtwShWEb-p`）。ソース保存commit `9480871575a188d700321dbb4128054654ac0df6`。11file全内容の読戻しhash、source ZIP全本文、4part結合ZIP CRCとCHD hashを確認済み。本人受入は未確認。

- [SRWEX_v9.zip.001](https://drive.google.com/file/d/1yjwmfXrJRbQe6G5bvRkAxPvOV0aJ5ZtY/view?usp=drivesdk)
- [SRWEX_v9.zip.002](https://drive.google.com/file/d/1_e7WaJlpgiZYkH3vS_orK4XPd9a2X4ci/view?usp=drivesdk)
- [SRWEX_v9.zip.003](https://drive.google.com/file/d/1L_SPLHZ1BoaHGIiHslPjZwGsdddMBDUy/view?usp=drivesdk)
- [SRWEX_v9.zip.004](https://drive.google.com/file/d/16nrnLu7no9NzvEF-oCIEat_fPe_u8nyi/view?usp=drivesdk)
- [SRWEX_v9_source.zip](https://drive.google.com/file/d/1JGLZV-FUKh-h8swdBLAAFYbwpFpVLRYe/view?usp=drivesdk)

[v9配布記録と全file ID](docs/DISTRIBUTION_V9.json)。source ZIPは上記source commit時点で、後続の配布リンク追記は含まない。旧v8およびowner-only共有範囲を維持する。

## 保存方針

次回以降の生成成果物は、既存の非公開Drive `Projects/romhack-srwex-rebuild/agent-work` へ保存する。保存前に現行フォルダと権限を再取得し、本人の整理を保持する。今回保存済みの初回候補は `game-images` にあり、移動指示とは扱わない。

Gitには自作ソース、再現手順、要件、照合hash、集約検証結果を保存します。ROM／CHD／BIN／BOOT／BIOS／抽出素材／セーブ／raw RAM／ゲーム由来生成コード／認証情報は保存しません。元媒体・既存成果物は上書きしません。現在地を更新し、細かな経緯はGit履歴へ委ねます。
