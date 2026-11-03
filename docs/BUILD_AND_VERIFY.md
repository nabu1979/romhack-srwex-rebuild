# 再現・ビルド・検証

現配布v10のソースsnapshotは `bd68c2e887a5190558c38504b0b6601ac1a6515c`。後続の配布・受入・文書変更を含むmainとは区別する。実装入口は[研究索引](RESEARCH_INDEX.md)、記録値は[V10_VALIDATION.json](V10_VALIDATION.json)。この手順は生成を案内するもので、新たな実行成功の報告ではない。

## 必要なもの

- Python 3、既存の承認済みchdman、分割ZIPを扱える展開環境。
- 本人の原版Track 1/Track 2/CUEと、そこから取り出した `SLPS_025.29`・`EX/MAP_EFF.BIN`。原媒体はGitに含まない。
- [INPUTS.json](INPUTS.json)の全part・内部ZIP・全member・BOOT hashと一致する入力。[原版構造](ORIGINAL_BASELINE.md)と照合する。
- 原版と出力を分けた私的作業領域。出力先は未作成の新規ディレクトリにする。

4partの原入力は外側ZIPの中に原ZIPを格納している。単に外側の名前だけで媒体を同定しない。`tools/inspect_split_zip.py` と `tools/inspect_iso.py` の引数は各 `--help` で確認する。未知版へのhash定数の書換えやoverrideは再現手順に含まない。

以下はrepo rootから実行する。`BOOT`、`MAP_EFF`、`TRACK1`、`TRACK2`、`CUE` は確認済み原入力の絶対パス、`WORK` は私的作業ディレクトリを表す。原CUEとtrackのファイル名対応を保つ。

## 1. 自作試験

```sh
python -B tools/run_tests.py \
  --boot "$BOOT" --map-eff "$MAP_EFF" --out "$WORK/tests.json"
```

runnerは各 `test*.py` を別processで実行し、原BOOTが必要な試験へ入力を渡す。v10の既存記録は30試験入口・失敗0。個々のassert数を30と数えない。入力なしで走る合成試験だけを実行した場合は、原入力試験や全体の合格とはしない。

## 2. 現行coreを生成する

```sh
python -B implementation/build_core.py \
  --boot "$BOOT" --map-eff "$MAP_EFF" --out "$WORK/core-v10" \
  --battle --map-cutin --title-character --title-fade --map-index --title-exit
```

`--diagnostics` は付けない。通常版は索引ON・診断OFFであり、両者の併用は拒否される。生成する `BUILD.json`、CORE、wrapper、タイトル/最終MAPを照合する。MAP引数がタイトル統合を有効にする。ナレーション分岐は次の媒体工程で指定する。

既存記録のcore SHA256は `0c4d58fdfcac6d0319627d769ba129329b4c99bb29b7649a0c88b22c55332f50`。不一致を単なる文書差分と決めつけず、source・入力・flagsを確認する。

## 3. 読取専用planを作成し、確認後に新規媒体へ適用する

```sh
BUILD_SHA=$(sha256sum "$WORK/core-v10/BUILD.json" | cut -d ' ' -f 1)
python -B implementation/media/plan_media.py \
  --track1 "$TRACK1" --track2 "$TRACK2" --cue "$CUE" \
  --core-dir "$WORK/core-v10" --expected-build-sha256 "$BUILD_SHA" \
  --narration --stage-title --map-cutin --title-character --title-fade --title-exit \
  > "$WORK/PLAN-v10.json"
```

plan全文、変更sector集合と前後hash、原入力hash、最終BOOT/MAP、34hookと領域非重複を確認する。媒体plannerには `--map-index` はなく、索引はcoreの機能。確認したplanそのもののhashを固定してwriterへ渡す。

```sh
PLAN_SHA=$(sha256sum "$WORK/PLAN-v10.json" | cut -d ' ' -f 1)
python -B implementation/media/apply_media.py \
  --track1 "$TRACK1" --track2 "$TRACK2" --cue "$CUE" \
  --core-dir "$WORK/core-v10" --plan "$WORK/PLAN-v10.json" \
  --expected-build-sha256 "$BUILD_SHA" --expected-plan-sha256 "$PLAN_SHA" \
  --output "$WORK/media-v10" \
  --narration --stage-title --map-cutin --title-character --title-fade --title-exit
```

writerはplan再生成一致、変更閉集合、全出力読戻し、原版逆復元、入力不変を検査する。既存出力・symlinkを拒否する。失敗した出力を自動削除・上書きして再利用しない。詳細は[媒体writer契約](../implementation/media/README.md)。

## 4. CHD化と独立照合

新規媒体のCUEを入力に、既存chdmanの `createcd` で別名CHDを生成し、`verify` と `extractcd` を実行する。利用する工具versionと引数を記録し、既存成果物を上書きしない。配布CHDのbyte hash再現には同じ工具・圧縮条件も必要で、展開trackの一致とCHD containerの一致を区別する。

必須の確認：

1. 再展開した両track全byteがwriterの生成物と一致すること（既存v10記録は計579259968B）。
2. 変更sectorを原内容へ戻した全Track 1 SHA256が[原入力hash](INPUTS.json)と一致すること。
3. Track 2、CUE、音声pregap150sector、未変更sectorと最終parity例外を保全したこと。
4. 原入力・core・plan・manifestが変化していないこと。
5. 配布する場合は全file読戻しhash、結合ZIP CRC、CHD hash、source ZIP全本文を照合すること。

既存v10 CHDは347251002 bytes、SHA256 `2291985a0651b3555d85339c626f5d3d8656ab094cd66950876d9c6e5ad0d69a`。[配布記録](DISTRIBUTION.json)のID/hashを使い、古い版の同名記録と混同しない。この文書はDriveへの再保存や権限変更を指示するものではない。

## 5. 実動確認を分けて記録する

RAM 8 MiB設定の対応DuckStationを再起動し、v10 CHDをcold bootする。ゲーム内セーブは可。停止時のv9ステートには旧コードとDMAエラーが残るため使わない。

通常/移動後攻撃、敵側反撃・防御・回避、命中/MISS/0/撃破、両側結果、通常→skip→通常、取消・再選択・連続戦闘、次の敵ターンへの継続を確認対象にする。これは検査対象の一覧であって全件通過記録ではない。未分類結果で元演出へ戻る動作と、停止・誤確定は区別する。

元ゲーム/GPU/SDKのstubを含む合成試験、媒体整合、本人の実動報告は別の証拠。v10は本人の試した範囲で敵ターン停止修正確認・受入済みであり、全MAP/全技能/全戦闘条件を保証しない。
