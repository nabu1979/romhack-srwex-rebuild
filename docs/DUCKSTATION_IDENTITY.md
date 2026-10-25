# DuckStationの初回候補serial衝突と次回修正

2026-10-25。本人から、EX起動時にSRW3と同じ再開ステートが提示されるとの報告。

## 確認した媒体と公式実装

配布済みEX候補から直接読んだSYSTEM.CNFは `BOOT=cdrom:\WRAP.EXE;1`。元volumeは `SLPS_02529`、保持したEX executableは `SLPS_025.29`。そのSHA256はタイトル変更候補 `621ccd8470635652d5fa355788aea17642ba85635c1129583011d0720edbb04b` に一致する。wrapperが読む対象もEXの `.29` で、SRW3の `.30` は含まれない。原EXの2trackから63sectorだけ変えた媒体であることも逆復元検証済み。SRW3のゲーム媒体へ取り違えた証拠ではない。

SRW3の媒体recipeも内部BOOT名に `WRAP.EXE` を使っている。DuckStation公式ソースの以下の処理では、SYSTEM.CNFの起動実行ファイル名から拡張子のドットを取り除き、大文字のゲームIDを得る。未知のゲームではそのIDをserialとして使用し、再開ステートのファイル名をserialから組み立てる。

- [GetGameDetailsFromImage／GetExecutableNameForImage](https://github.com/stenzek/duckstation/blob/cde17ace5a151369be0cca44f07d46a4d6456f4e/src/core/system.cpp#L686-L859)
- [未登録ゲームのserial選択](https://github.com/stenzek/duckstation/blob/cde17ace5a151369be0cca44f07d46a4d6456f4e/src/core/system.cpp#L4318-L4351)
- [SaveResumeState](https://github.com/stenzek/duckstation/blob/cde17ace5a151369be0cca44f07d46a4d6456f4e/src/core/system.cpp#L1664-L1673)
- [serialからのステートパス](https://github.com/stenzek/duckstation/blob/cde17ace5a151369be0cca44f07d46a4d6456f4e/src/core/system.cpp#L5928-L5934)

両媒体から得られるIDは `WRAPEXE`。内容hashが異なっても、この共通serialによる衝突経路がある。ユーザー端末の具体的DuckStation版や独自serial上書き設定は未確認だが、今回の報告と一致する明確な媒体側衝突である。外側CHD名だけの変更では解消しない。

## 次回生成に適用する変更

- ISO内部BOOT名を `SRWEXMOD.EXE`、SYSTEM.CNF参照も同名にする。派生IDは `SRWEXMODEXE`。
- ISO8.3でbasename8文字、識別子14 bytes、directory record48 bytes（偶数境界）。旧record44 bytesから4 bytes増、root使用1486/2048 bytes、残562 bytes。
- 原SYSTEM.CNFの唯一のBOOT対象を置換。root内SYSTEM.CNF長を両endianで更新し、変更sectorのEDC/ECCを再計算する。
- wrapper artifactはローカルでは `WRAP.EXE` のまま。wrapperが読む元EX executable、内部CRC/patch preimages、core、配置LBA、音声track、volume IDは変えない。
- 同じcoreに対する読取専用媒体planで、既配布v1との違いがroot sector22とSYSTEM.CNF sector230621だけであることを確認した。実媒体の再生成・Drive上書きはまだ行っていない。
- 外側CHD名は本人の最新指示に従い従来の `SRWEX_candidate_vN` 形式を維持する。

合成ISO record・sector独立ECC・writer拒否試験は成功。次回実際に生成した際にもCHD verifyと再抽出一致が必要。既存のSRW3／EXステートやDrive配布物は変更・削除していない。初回候補ではSRW3再開ステートを選ばず新規起動する。
