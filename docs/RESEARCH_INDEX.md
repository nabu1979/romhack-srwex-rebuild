# EX研究索引

現完成基準は[v10受入済み](DMA_PACKET_V10.md)。まず[現行仕様](../requirements/CURRENT_SCOPE.md)と[研究結論](CURRENT_ANALYSIS.md)を読み、必要な原処理の証拠へ進む。

## 結果と証拠

| 調べたいこと | 結論・根拠 | 実装・検査入口 |
| --- | --- | --- |
| 原版識別、track、BOOT | [原版基準](ORIGINAL_BASELINE.md)、[入力hash](INPUTS.json) | [ISO検査](../tools/inspect_iso.py)、[分割ZIP検査](../tools/inspect_split_zip.py) |
| 起動・8 MiB・元命令認証 | [bootstrap](../implementation/loader/README.md)、[識別名の分離](DUCKSTATION_IDENTITY.md) | [loader](../implementation/loader/resident_loader.py)、[領域配置](../implementation/layout.py) |
| □受付、元計算、共有後処理、確定一回 | [戦闘制御](../analysis/battle-skip/README.md)、[BGM準備順序](F_STYLE_V9.md) | [battle bundle](../implementation/battle_bundle.py)、[原契約検査](../tools/verify_battle_contract.py)、[F flow検査](../tools/verify_f_battle_flow.py) |
| metadataとscriptの寿命 | [捕捉契約](../analysis/result-display/CAPTURE.md)、[実ステートの拒否証拠](SKIP_RUNTIME_FINDINGS.md) | [capture](../analysis/result-display/capture_component.py)、[HP script閉包](../analysis/result-display/hp_script_closure.py) |
| MISS、命中0、数字とゲージ | [F表示仕様・比較根拠](F_STYLE_V9.md)（GPU配置のみv10で変更） | [表示器](../analysis/result-display/native_display.py)、[原表示比較](../tools/verify_f_display_basis.py) |
| 敵ターン停止、GPU DMA窓 | [v10原因・修正・一次資料](DMA_PACKET_V10.md) | [GPU借用試験](../analysis/result-display/test_gpu_lease.py) |
| プロローグ、MAP兵器cut-in | [原演出調査](../analysis/presentation/README.md)、[v2分岐修正](CANDIDATE_V2.md) | [prologue](../analysis/presentation/prologue_plan.py)、[MAP cut-in](../analysis/presentation/map_cutin_plan.py) |
| タイトル表示と人物抑止 | [MAP上表示](../analysis/presentation/STAGE_TITLE.md)、[人物描画だけの除外](../analysis/presentation/TITLE_CHARACTER_CANDIDATE.md) | [presentation bundle](../implementation/presentation_bundle.py) |
| タイトルfadeと終了暗転 | [fade原処理](../analysis/presentation/TITLE_FADE_CANDIDATE.md)、[終了暗転除外](../analysis/presentation/TITLE_EXIT_NO_BLACKOUT.md) | [終了recipe](../analysis/presentation/title_exit_plan.py) |
| 音楽・MAP開始の読込み削減 | [音楽raw cache](../analysis/music-cache/README.md)、[不変索引24B](../analysis/map-start-index/README.md) | [music bridge](../analysis/music-cache/chunk_bridge.py)、[index cache](../analysis/map-start-index/native_cache.py) |
| 媒体生成と不変条件 | [再現手順](BUILD_AND_VERIFY.md)、[媒体writer](../implementation/media/README.md) | [core builder](../implementation/build_core.py)、[試験runner](../tools/run_tests.py) |

## 検証・配布を照合する

- [V10_VALIDATION.json](V10_VALIDATION.json)：30試験入口、部品差分、34 hook、媒体verify、全track一致、逆復元、本人受入の範囲。
- [DISTRIBUTION.json](DISTRIBUTION.json)：現v10の全file ID・hash・source commit・配布読戻しと受入。
- [旧版索引](HISTORY.md)：過去の失敗・修正・受入と各版の検証記録。旧版の「未確認」はその記録時点を指す。
- [診断抽出手順](SKIP_DIAGNOSTIC_EXTRACTION.md)と[診断ABI](../analysis/battle-skip/DIAGNOSTICS.md)：過去ステートを再解析する際の入口。現通常版では診断OFF。
- [SRW3参照原則](SRW3_PORTING_PLAN.md)：移植元の出典と、EXで独立確認する境界。

## 読み方

`analysis/` は部品単位の証拠・契約・有限試験、`implementation/` は統合と媒体化、`tools/` は原入力との照合。部品文書の初期候補・未組込みという表現を、現統合版の配布・受入状態と混同しない。原ゲーム/GPU/SDKのstubを含む試験、媒体の整合確認、本人の実動報告を分けて読む。
