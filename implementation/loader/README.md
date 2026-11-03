# EX bootstrap（未媒体組込み）

部品単位の調査・契約・試験記録。初期の「candidate／未組込み／未確認」は当時または単体出力の範囲を指す。現統合版の仕様・配布・受入は[研究索引](../../docs/RESEARCH_INDEX.md)を参照。

SRW3完成commit `10b3cf948b99e16ca9bc5906ca429b4b3ecfc79a` の自作 `analysis/ps1-ui/resident-chunk-loader/media/resident_loader.py` と同テスト、`opening-telop/native-fastforward-review/mips_model.py` をEX専用に複製した。元SRW3ファイルは変更しない。

EX原版BOOTのSHA256・entry/load/size/stackに限定。元targetは `80010000..80134000`、bootstrap staging/codeは `801E0000..801E9000` で非重複。PS-X EXEの元stack `801FFFF0` をwrapperヘッダにも設定し、元の入口へ戻す。コードにはROM・素材を含めない。

元BOOT全CRC→4bankを保存復元する8MiB検査→最大32KiBずつ低RAM読込みとCRC→CPU高RAMコピー→全体CRC→全preimage照合→命令cache flush→初期化→一括hook公開を保持する。高RAMへBIOS readを直接実行しない。core不成立は元ゲーム、元BOOT不成立は停止。CRCは暗号学的認証ではない。

## 確認

`python -B implementation/loader/test_loader.py --support implementation/loader`

合成MIPSモデルで11故障/正常経路と2サイズ境界を確認。元値復元、2MiB時core未読込み、failure時hook未公開、低RAM読込み、レジスタ保存を確認。BIOSとCRC関数はstubであり、実BIOS・実音声・実ゲームの証明ではない。

EXのcoreとpreimage集合は別工程。まだCHDへ組み込まず、ユーザー実動確認済みとはしない。
