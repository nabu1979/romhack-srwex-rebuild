# 戦闘スキップ診断の読取専用抽出

`tools/extract_skip_diagnostic.py` は、診断版で保存した DuckStation ステート、
または **正確に8MiBの生RAMダンプ**から、自作EXDG v1レコードだけをJSON表示する。
エミュレーターを起動せず、入力を変更せず、媒体・RAM・画像・セーブデータを出力しない。
ネットワーク送信、ライブラリ導入、ゲームコード実行はしない。

```sh
python tools/extract_skip_diagnostic.py /private/path/state.sav
python tools/extract_skip_diagnostic.py --raw-ram /private/path/ram.bin
```

スクリプト自身に出力保存機能はない。JSONを保存・共有する場合も、ステート本体や
RAM全体はリポジトリへ追加しない。ステートにはゲームデータや個人のプレイ状態が
含まれる。抽出結果も必要な診断範囲だけで扱う。

## 対応と限界

2026-10-25に一次ソースを確認した**ステート形式version92のみ**対応。
他versionは推測せず明示的に拒否する。None、zlib Deflate、Zstandard、XZの
データ部分を扱う。Zstandardは既に利用できるPython `zstandard` が必要。
なければ停止し、勝手に導入しない。生RAM入力はこの依存がない。

216バイトのヘッダーを検査し、入力64MiB、展開32MiB、Zstd窓32MiB、XZメモリ64MiB
を上限にする。宣言長不一致、切断、余分な圧縮ストリーム、不明方式を拒否する。
スクリーンショット、タイトル、媒体パスは解析・表示しない。

展開データ内の長さ付きBusマーカーから、8MiB RAMサイズと15個の32bitタイミング値を
確認してRAM範囲を求める。RAM直後の制御レジスタ、長さ付きTTY、bool、DMAマーカーで
境界を照合し、候補が一つでなければ拒否する。CPU等を含む**全ステートの完全検証ではない**。

RAM `0x21F000`（仮想アドレス`0x8021F000`）の256バイトについて、EXDG magic
`0x47445845`、version1、署名の一意性、予約領域ゼロを検証する。`snapshot_complete`
がfalseなら公開途中または未取得であり、各欄を完了した拒否証拠として解釈しない。
実装のcold-initは領域全体をゼロにするため、最初の受付前にはmagic自体がない。
magic不在だけから別の故障原因や未実装を断定しない（旧ビルド、未受付、異なる
保存時点などを区別できない）。status0はスキーマ上の値であって、初期化済み
magic付きレコードの存在を保証しない。1は最初の受付後、2は完了。stageの意味は診断エミッターの定義を
正本とし、抽出器は未知のstageを勝手に原因名へ変換しない。

## 根拠となる公式ソース

- [save_state_version.h](https://github.com/stenzek/duckstation/blob/master/src/core/save_state_version.h)：ヘッダー、version92、圧縮方式、上限。
- [system.cpp](https://github.com/stenzek/duckstation/blob/master/src/core/system.cpp)：Bus/DMA順序、データ読取・展開。
- [bus.cpp](https://github.com/stenzek/duckstation/blob/master/src/core/bus.cpp)：Bus状態のRAMと後続項目。
- [bus.h](https://github.com/stenzek/duckstation/blob/master/src/core/bus.h)、[types.h](https://github.com/stenzek/duckstation/blob/master/src/core/types.h)：5組の3要素配列、32bit TickCount。
- [state_wrapper.cpp](https://github.com/stenzek/duckstation/blob/master/src/util/state_wrapper.cpp)、[state_wrapper.h](https://github.com/stenzek/duckstation/blob/master/src/util/state_wrapper.h)：長さ付きマーカー、数値・boolの直列化。
- [compress_helpers.cpp](https://github.com/stenzek/duckstation/blob/master/src/util/compress_helpers.cpp)：Deflateはzlibラッパー付き。

ソースコードの転載ではなく、確認した形式に基づく独立した読み取り処理。
上流masterは変動するので、未知versionを許可する際は再確認が必要。

## 検証

`python tools/test_extract_skip_diagnostic.py` は自作の合成ヘッダー/Bus/RAMだけを使用。
4圧縮方式、上限、version、展開長、不正境界、重複マーカー・署名、予約領域を検査する。
**実際のDuckStation保存ファイルや本人のステートで動作確認したものではない。**

## ソース位置による寸法再確認

- `save_state_version.h` 12–49行：pack4、magic/version8B、title128B、serial32Bで168B。
  続く媒体3項目＋画像5項目は8×4B。従ってデータ圧縮種別は200、以後204/208/212、全長216B。
- `bus.cpp` 87–89行の配列は`u32 regs[MEMCTRL_REG_COUNT]`。
  `bus.h` 78–81行で個数9。`bus.cpp` 414–416行の直列化は9×4B＋RAM_SIZE.bits4B＝40B。
- `bus.cpp` 420–422行：TTY文字列、version68以降のboolの順。
  TTY上限は132行の512B（抽出器も512で拒否）。
  `state_wrapper.cpp` 60–71行はu32長＋その長さの文字データ、45–57行のboolは1B。
- `system.cpp` 2402–2406行：Bus直後はDMAマーカー。
  `state_wrapper.cpp` 73–84,96–105行によりマーカーはu32長＋文字列、終端NULなし。
  `DMA`は7Bであり、RAM末尾＋40＋4＋TTY長＋1の位置に照合する。

これらは合成テストから推測した寸法ではなく、確認時点の公式version92ソースの定義による。
