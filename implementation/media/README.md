# EX媒体への組込み計画と新規出力専用writer

`plan_media.py` は原Track1/2/CUEの全SHA256、レビュー対象BUILD.jsonのhash、原BOOT、core/wrapperを照合し、変更sectorのhash一覧を計算する。CLIは読取専用。`apply_media.py` は同じ内部sector生成処理を使い、明示的に指定した**新規ディレクトリだけ**へBIN/CUEを作る。CHD生成、エミュレータ実行、Drive操作は含まない。

## 現在の対象

現行plannerの内部BOOT名は `SRWEXMOD.EXE`（ローカルbuild artifact名は `WRAP.EXE` のまま）。既配布v1は旧内部名 `WRAP.EXE` であり、このsource変更だけで更新済みとは扱わない。外側CHD名は従来形式を維持する。

新領域はSRWEXMOD.EXE `232484..232502`、SKIP.BIN `232503..232534`。元の最終data sector `232633` はparity例外があるため、そのまま保持する。既存ファイルのLBA、Track2音声、CUEとその他raw sectorは保全する。

- root新2項目、SYSTEMのBOOT名、wrapper/core。
- 任意のプロローグ・ナレーション分岐変更（`--narration`）。既存dry planは57sector。
- 任意のEX専用タイトル変更（`--stage-title`）。ナレーション込みの既存dry planは60sector。タイトル付きwrapperのBOOT hashと`TITLE_BOOT.bin`、`TITLE_MAP_EFF.bin`を再照合する。元BOOT不変との旧説明はこのオプションには当てはまらない。
- 任意の限定MAP兵器演出分岐変更（`--map-cutin`）。原本→任意タイトル変更→cut-in recipeの順で再生成し、BUILDのrecipe/最終hashと`TARGET_MAP_EFF.bin`を照合する。`TITLE_MAP_EFF.bin`は従来どおりタイトル変更だけの中間物。現行cut-in recipeは元準備・cleanupを保持した3byte変更で、MAP_EFFは53826 bytesのまま。v1の33byte追加とは区別する。writerは同一割当内appendも検査できるが、現行recipeが拡張を必要とする意味ではない。変化sectorは実際の差分から算出し、固定数を仮定しない。
- root空き566 bytes。原媒体dry planは限定されたディレクトリ・対象ファイル・新領域を確認したもので、全data sectorのparity正常を主張しない。

現在の統合coreには限定判定による戦闘スキップとHP表示を組み込んだ。MAP兵器cut-inは下記の限定recipeを選択できるが、writerの対応だけで媒体への組込み済みとは扱わない。このwriterの追加だけで実装・実機確認済みとはしない。EXタイトルの静的範囲・未確認事項は`../../analysis/presentation/STAGE_TITLE.md`を参照。

## 新規出力の必須照合

`apply_media.py`には元Track1/2/CUE、coreディレクトリ、保存済みplan JSON、**そのplanとBUILDの期待SHA256**、新規出力先を明示する。

1. planそのもののhashを照合し、共有generatorが再生成するplan全文と一致させる。
2. sector集合・各変更前後hashを照合する。入力はreadonly/no-followの通常ファイル。入力・artifactのhashとinode/size/mtime/ctimeを記録する。
3. 既存出力先やsymlinkを拒否。各出力ファイルはexclusive/no-follow作成のみ。元入力への上書き経路なし。
4. Track1を順次コピーし、レビュー済みsectorだけ置換。全原本hash・全出力hash・逆復元hashを計算する。
5. 出力全体を再読込して変更sector集合完全一致と、変更を戻した全Track1のSHAが原本SHAに一致することを検証。最終parity例外sectorをbyte-identicalで保持する。
6. Track2とCUEは無変更コピーして再読込hash照合。CUEが実際の2入力track名を参照することを確認する。
7. 全入力・artifactの不変を再検証し、`PLAN.json`と`MANIFEST.json`を保存・再読込する。

失敗した新規ディレクトリは調査用に残り、自動削除・再利用しない。manifest成功だけが媒体候補であり、ゲームのruntime成功やCHD検証の意味ではない。CHD化を行う場合は別工程でverifyと再抽出一致を確認する。

## 検証（合成fixtureのみ）

- `test_plan.py`：独立ECC計算と9合成sectorの比較、root元record保全、重複拒否、EXディレクトリの長さ欄のみ更新、危険な更新5例拒否、同一割当内appendと非zero padding拒否。
- `test_apply.py`：小さな合成BIN/CUEの出力→全再読込→逆復元、音声/CUE保全、意図的な最終parity例外保全。
- 負例9件：既存出力、plan hash不一致、symlink出力/入力/親、原本不一致、sector hash不一致・余分sector、書込み後の改変。
- 合成end-to-end試験ではplannerと原本identity定数をfixture用にmockする。production CLIにidentity overrideはない。実ゲーム媒体は開かない。

現行のflagsと再現順序は[再現・検証](../../docs/BUILD_AND_VERIFY.md)、実媒体の記録は[研究索引](../../docs/RESEARCH_INDEX.md)を参照。新ソフト導入は行わず、既存の承認済みchdmanを媒体変換に使用する。
