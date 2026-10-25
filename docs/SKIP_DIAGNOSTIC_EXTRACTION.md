# 戦闘スキップ診断の読取専用抽出

`tools/extract_skip_diagnostic.py` は、診断版で保存した DuckStation ステート、
または **正確に8MiBの生RAMダンプ**から、自作EXDG v1/v2レコードだけをJSON表示する。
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

2026-10-25に一次ソースを確認した**ステート形式version82と92のみ**対応。
他versionは推測せず明示的に拒否する。version92はNone、zlib Deflate、Zstandard、XZの
データ部分を扱う。version82はXZ未導入なのでNone/Deflate/Zstandardに限定する。Zstandardは既に利用できるPython `zstandard` が必要。
なければ停止し、勝手に導入しない。生RAM入力はこの依存がない。

216バイトのヘッダーを検査し、入力64MiB、展開32MiB、Zstd窓32MiB、XZメモリ64MiB
を上限にする。宣言長不一致、切断、余分な圧縮ストリーム、不明方式を拒否する。
スクリーンショット、タイトル、媒体パスは解析・表示しない。

展開データ内の長さ付きBusマーカーから、8MiB RAMサイズと15個の32bitタイミング値を
確認してRAM範囲を求める。RAM直後の制御レジスタ、長さ付きTTY、bool、DMAマーカーで
境界を照合し、候補が一つでなければ拒否する。CPU等を含む**全ステートの完全検証ではない**。

RAM `0x21F000`（仮想アドレス`0x8021F000`）の256バイトについて、EXDG magic
`0x47445845`、対応するversion1/2、署名の一意性、版ごとの予約領域ゼロを検証する。
版は自動判別し、`--version 1` / `--version 2` を指定した場合は一致も必須とする。`snapshot_complete`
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
その後、本人から提供されたversion82のZstandardステート1件について、内部serialの対象一致、
Bus/RAM境界、EXDG署名と公開完了を確認して抽出できた。全versionや全保存条件の保証ではない。
本人のファイル名・媒体パス・ステート本体・RAM全体はこの文書やrepoへ保存しない。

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

## version82追加の一次確認

公式の履歴commit [`589b8f51399f9f17e9c884234c77937a7fa845e6`](https://github.com/stenzek/duckstation/tree/589b8f51399f9f17e9c884234c77937a7fa845e6) に固定して確認した。
[save_state_version.h](https://github.com/stenzek/duckstation/blob/589b8f51399f9f17e9c884234c77937a7fa845e6/src/core/save_state_version.h)
はversion82、216Bヘッダー、圧縮0/1/2を定義している。
同commitの[bus.cpp](https://github.com/stenzek/duckstation/blob/589b8f51399f9f17e9c884234c77937a7fa845e6/src/core/bus.cpp)、
[bus.h](https://github.com/stenzek/duckstation/blob/589b8f51399f9f17e9c884234c77937a7fa845e6/src/core/bus.h)、
[state_wrapper.cpp](https://github.com/stenzek/duckstation/blob/589b8f51399f9f17e9c884234c77937a7fa845e6/src/util/state_wrapper.cpp)、
[system.cpp](https://github.com/stenzek/duckstation/blob/589b8f51399f9f17e9c884234c77937a7fa845e6/src/core/system.cpp)
でRAM前後の順序、配列数、文字列・bool・マーカー、展開方式を再確認した。
この版のTTYには512B上限がなかったため、version82だけ抽出器自身の安全上限64KiBを適用する。
他の未確認versionを82〜92の範囲として一括許可してはいない。

## EXDG v2のB8拒否時スナップショット

v1の既存24フィールドと16ワードprefix（0〜159バイト）は変更しない。
v2のみ160〜203バイトに次の11個のlittle-endian u32を追加する。
`desc_table`, `palette_table`, `desc_bank0_start`, `palette_bank3_start`,
`desc_bank0_count`, `desc_total`, `desc_capacity`, `palette_bank3_count`,
`palette_total`, `palette_capacity`, `shared_image_base` の順。
これらはエミッターが最初の拒否時に取得する値であり、保存時点の可変RAM値とは区別する。
公開完了フラグが立つまでは完全な拒否証拠として扱わない。

v1では160〜255バイト全て、v2では204〜255バイト全てがゼロでなければ拒否する。
v1から追加フィールドを推測・補完しない。v2のレコード試験は合成データによるもの。
既存の本人提供v1レコードは引き続き抽出できる。

## EXMD v1の限定メタデータ診断

`tools/skip_metadata.py` はRAM `0x220000` のEXMF v1公開完了後のみ、
凍結されたPRE・POST・失敗時CURRENTの3スロットを読む。各スロットは0x6000バイト、
EXMD v1の公開magic、phase、世代、自然呼出sequence、ポインター、容量、実コピー長、
無効フラグを検証する。グローバルsequenceは+8、スロットsequenceは+60。
予約ゼロ領域はそれぞれ+12..255、+64..255。未公開PRE/POSTは「未取得」として残す。
世代・sequence不一致を明示し、3記録が存在するだけで同じ呼出とみなさない。

記述子は最大1024行×14バイト、CPUパレットは最大4096語×2バイト。
元ポインターは2バイト整列かつ標準2MiB RAM内、無効フラグ付きはコピー長ゼロを必須とする。
生テーブル、画像、ゲームデータはJSONへ出さない。総数が容量を超える等のレンダラー状態は
安全な範囲外を参照せず、不整合として報告する。

bank3記述子のlocal1〜4、181〜197と、その+12 unsigned相対差で結ばれる現在行からの
chainを調べる。ゼロ終端、16bit加算超過、循環、捕捉範囲外を区別する。
chainの行番号と必要CLUTスロットだけを報告し、記述子+2のCLUT値をCPUパレット索引と
混同しない。CPUパレットはbank3開始位置にlocal210/215/226/256〜271を加えた
必要索引の範囲を照合する。開始位置96等を決め打ちしない。

この追加は原EXレンダラー・スクリプト呼出の静的解析に基づく。
EXMDを含まない以前の本人提供ステートは「metadata未公開」のまま既存EXDGを読める。
診断版を再実行して得る新しい実記録の有効性や修正成功を、合成テストだけで主張しない。
