# EX原版の確認基準

原入力確認日：2026-10-25。本書は原版の識別基準。後続の改修・媒体検証・受入は[研究索引](RESEARCH_INDEX.md)、無改変CHDは[旧版索引](HISTORY.md)を参照。

## 入力

Driveの4分割は、原ZIPを格納した外側ZIPの分割だった。結合コピーを作らず4本を順に読む自作readerで外側ZIP全CRCを確認し、内部の原ZIPを私的領域へ取り出して、全3メンバーのCRC・SHA256を確認した。hash・サイズは[入力一覧](INPUTS.json)。

- Track 1：MODE2/2352、232,634 sectors。
- Track 2：AUDIO、13,650 sectors。INDEX 00 = 00:00:00、INDEX 01 = 00:02:00。
- ISO volume：246,284 sectors。これはTrack 1の長さと同一ではない。音声trackのNULL.DAを含む範囲であり、差を空きデータ領域と解釈しない。
- volume ID：`SLPS_02529`。
- SYSTEM.CNFのBOOT：`SLPS_025.29`。PS-X EXEヘッダ、load `0x80010000`、load size `0x124000`、entry `0x8004d518`を確認。
- BOOT SHA256：`9cdc5cd2a63540d62a8f9c2edaa837eea6e06fb30580777a989f393f1e106f7b`。

## 原処理調査の入口

ISOディレクトリは25項目（EXディレクトリを含む）。`EX/MAP_EFF.BIN` は53,826 bytes、`F_BGM.BIN` は15,893,336 bytes。SRW3と類似する命名構成はあるが、関数位置・VM仕様・heap配置・原ゲーム計算の一致を意味しない。

EX固有の入力・VM・結果確定・MAP表示・音楽読込みの調査結果は[研究結論](CURRENT_ANALYSIS.md)へ集約。SRW3との命名の類似だけでアドレスや契約を流用しない。

## 確認の限界

- ZIP CRCは全メンバーを読み切った結果。ISO識別はディレクトリとBOOTの構造確認。
- この原入力確認時点ではCHD生成/verify/再抽出一致・エミュレーター実動は未実施。後続の媒体確認は別記録。全sector EDC/ECC正常の網羅確認は主張しない。
- 原版の起動・音声・各主人公ルート・セーブ互換性を確認済みとはしない。
- 元媒体と抽出BOOTは私的作業領域だけに置き、Gitには含めない。
