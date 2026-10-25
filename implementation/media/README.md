# EX媒体への組込み計画（読取専用）

`plan_media.py` は原Track1/2/CUEの全SHA256、承認したBUILD.jsonのhash、原BOOT、core/wrapperを照合し、変更sectorのhash一覧を計算する。apply・CHD生成・元媒体への書込み機能はない。

原ISOの所有範囲を照合した候補領域：WRAP.EXE `232484..232502`、SKIP.BIN `232503..232534`。元の最終data sector `232633` にはparity例外があるため不変で保持する。元BOOT・Track2音声・既存ファイルLBAは変更しない。rootの新2項目とSYSTEMのBOOT名、任意のナレーション分岐だけが追加core以外の変更対象。

2026-10-25の原媒体でdry planを実行した。ナレーションredirect込み57sector、root空き566 bytes、全入力不変。全data sectorの検証ではなく、ディレクトリ・BOOT・対象scenario・新割当候補sectorの確認である。

`sector_math.py` はSRW3自作sector数学をEX側へ独立複製したもの。`test_plan.py` は別のECC計算との9個の合成sector比較、root元record保全と重複拒否を確認する。実CHD・実ゲーム確認ではない。

将来applyを実装する場合も、新しい出力だけを作り、変更sector集合一致、逆復元hash、元ファイル保持、CHD verifyと再抽出一致を確認してから配布候補にする。戦闘スキップ・タイトル・MAP兵器cut-inはこの計画に含まれていない。
