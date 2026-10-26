# EXの実装現在地

2026-10-26。v7を完成採用済みの比較基準として保全し、本人追加指示によるタイトル終了暗転除外だけを[v8](RELEASE_V8.md)として保存。独立原MIPS確認・媒体verify・全byte再展開/逆復元・非公開Drive全内容読戻しを完了。本人はv8について「想定通り動作した」と報告（`1792975736.163329`）。タイトル終了暗転除外を本人の試した範囲で確認済みとし、v7正式採用を引き継ぐ現完成基準をv8とする。全MAP・全技能の網羅確認には拡張しない。以下は各旧版の調査時点を区別した記録。

## 初回候補の本人確認

- message `1792911216.963449`：プロローグのナレーション除外とR1早送りを確認。
- message `1792911186.680579`：戦闘スキップとMAP兵器カットイン除外が機能しないと報告。
- R1確認によりcoreの全変更が未適用と決めつけない。実媒体のMAP_EFFは予定した2分岐＋33B追加を含み、静的script改修はresident hookと独立。入力・HP安全判定とMAP演出実行経路を分けて調べる。
- タイトル時キャラクターcut-inはv1未対応であり、MAP兵器除外とは別。音楽cache・全タイトル・全戦闘の成功を推測しない。

## 配布済みv1の内容と制限

- **プロローグ**：EXの3群だけの対象ナレーションredirectと、R1保持中の6内部更新上限。本文・BGM・通常入力・元の全文スキップを保持する。倍率は体感検証していない。
- **ステージタイトル**：3経路の専用背景をMAP上の表示へ変え、元タイトルspriteを維持。専用音声を抑止し、末尾の読取り待ちを延長する。
- **□の戦闘スキップ**：通常／移動後／敵側の元確認画面を認証し、release→単独押下、menu選択・元コマンド・全VM prefixを照合する。元計算→元の短絡分岐→共有資源/効果処理→限定的HP表示→元の結果確定一回という順序。独自のHP・報酬・技能状態書換えはしない。通常miss/hit/撃破、確認済みの防御/回避、結果が空の無反撃を限定判定し、未分類・代替対象・回復などは元演出へ戻す。
- **HP表示**：EXの元描画API・task pool・queue・metadataを限定的に借用し、退役・復元frame後に返す。原89/09を丸呼びしない。計算前のraw記録へ資源を巻き戻さず、共有後処理後の状態を保存復元する。
- **metadata捕捉**：元のStoreImage退避についてraw転送成功一件と元DrawSync成功を確認し、782Bだけ捕捉。現在のMAP_EFF全域CRCと重要script完全一致を要求する。候補RAM基底を全ゲーム共通の確定ロード先とは主張しない。MAP_EFF読込要求時に失効させる。同一scriptを保った別の画像資産遷移は実動未確認。
- **MAPカットイン（v1不具合）**：分岐表起点を0x36と誤認したため、対象経路を外し、隣接effect4Fの経路も変更していた。v1は対象演出の除外成功として扱わない。次回は原版から再構築し、この誤差分を残さない。
- **音楽rawキャッシュ**：成功した不変rawデータのみ追加RAMに保持し、ヒット時も元低RAM宛先・SDK/SPU処理へ返す。画像キャッシュは追加しない。

## v2修正内容と限定実動結果

- **MAP分岐表**：原native handlerと汎用分岐処理を照合し、起点0x32を確認。武器349/354→effect4D、368→4Eのfirst/repeat経路と共通カットイン前段を確認した。元準備を通した後の0xCB17を3 byteだけ変更して完全cleanup 0xCB3Cへ戻す。ファイル追加なし、53826 bytesのまま。原版から作り直し、v1が触った隣接effect4Fは原処理へ戻す。有限分岐/拒否テスト15件は通過。本人がMAP兵器カットイン除外を確認した。
- **HP捕捉の基点**：v1はMAP_EFF全体を固定0x801C0000で検査していたが、この場所は音楽の元読み込み先でもあり、実行中MAPの常駐先として証明できていなかった。0x801D0000へ単純置換しない。自然な81/1D/00呼出のVM operandから二つの既知相対offsetで候補を求め、低RAM範囲・alignment・完全CRC・重要命令の一致が成立した基点だけ保存する修正を実装。実行形式がrawと一致しなければ通常処理へ戻す。表示側の元root呼出と子task範囲判定も同じ認証基点に従う。
- **捕捉状態の寿命**：元81/1Dは保存00と復元01を共用する。v1はsubdirection判定より先に捕捉状態を消していた。元MAP開始処理の復元01でも捕捉が失効し得るため、00以外は状態を壊さず原処理へ通す。新たな保存00・MAPファイル再読込みでは失効させる。
- 生成MIPSの捕捉59件・非保存呼出6件・loader ABI7件、完全CRC/範囲/破損/失効、表示queueの3基点配置を有限検証。次版core 65536Bとwrapper 38912Bを私的生成し、61sector変更の読取専用媒体planを作成した。v2 CHDを生成し、verify・再展開全byte一致・61sector逆復元原SHA一致を確認した。非公開Drive agent-workへ4分割を保存し、全partと説明/manifestの全byte読戻し一致を確認。戦闘スキップは本人試用で未成立。
- この変更は特殊技能の適用範囲拡大ではない。元計算・共有後処理・結果確定の境界は維持する。新規タイトル演出・fade・索引再利用の追加は、既存機能の修正より優先しない。

## 次回用の識別修正

[DuckStation識別調査](DUCKSTATION_IDENTITY.md)に基づき、次回のISO rootとSYSTEM.CNFのみで内部BOOT名を `WRAP.EXE` → `SRWEXMOD.EXE` に分離するplannerを準備。ゲーム処理・wrapper/core bytes・元EX executable・LBAは不変。既配布v1は未更新で、SRW3ステートから再開しない。

## v7に収録した統合変更（以下は実装時点の確認）

- [タイトル人物描画](../analysis/presentation/TITLE_CHARACTER_CANDIDATE.md)：人物jobを消さず、描画enable C3をdisable C4へ2箇所変更。全13 job、共有palette係数、同期・完了処理を維持。
- [タイトルfade](../analysis/presentation/TITLE_FADE_CANDIDATE.md)：原caller連鎖を確認し、BOOT 2箇所とMAP 1箇所の明度operandだけ16→64。更新回数16→4、終点・同期は同一。
- [MAP開始索引](../analysis/map-start-index/README.md)：EFFECT.BINの不変索引24Bだけ保持。限定scope・generation・identityが一致する時にヘッダ2048Bの読込み3回を省く。画像payload・復号・描画は原処理のまま。rootでactive/valid失効。
- `implementation/presentation_bundle.py` は各recipeを原版入力から独立評価し、差分の衝突・preimage不一致を拒否する。全34 hook、12 code領域、root失効・cold init・plannerの合成を独立レビュー。原版から61sector変更の読取専用planまで確認。
- `--title-character --title-fade --map-index` は明示option。旧optionでv2の生成5成果物がbyte一致することを確認。新候補の実動は未確認で、戦闘スキップ不具合の解決を意味しない。

会話ウィンドウ変更と英語タイトル除外は対象外。本人指示により、試用待ちを進行条件にせず承認済み作業を継続する。

## 受付後の切分け

[診断候補](DIAGNOSTIC_CANDIDATE.md)はv2の変更内容を維持し、専用追加RAMに最初の受付後の拒否理由を残す。タイトル/fade/索引の新変更は含めない。rendererに診断表示を追加せず、ゲームguardを緩めない。診断OFFで5成果物がv2とbyte一致、ONのABI・記録固定・書込み範囲を独立確認した。

CHD verify・両track再展開全byte一致・61sector逆復元原SHA一致後、非公開agent-workへ保存し全partと説明/manifestの全byte読戻しを確認。本人のversion82ステートを公式旧形式に照合して取得・解析した。診断COREは全byte一致、最初の拒否はB8のmetadata条件。失敗後の現在RAMと凍結値は区別する。[実記録と設計不足](SKIP_RUNTIME_FINDINGS.md)を参照。読出し器は確認した82/92だけを扱い、未知versionは拒否する。スキップ修正成功は未確認。

追加診断v4は自然捕捉PRE/POSTと最初の拒否瞬間のregistry・bounded CPU metadata表を凍結する。世代・呼出番号・完了公開を検査し、必要なbank3記述子連鎖とpalette参照を読出し器で確認できるようにした。元ゲーム判定・表示処理を変更せず、タイトル/fade/索引も追加しない。媒体verify・再展開全byte一致・逆復元原SHA・非公開Drive全6ファイル読戻し一致まで完了。v4の本人ステートは未取得。

## 検証の範囲

原BOOTのSHAと各hook preimage、core内コード/状態/5MiB音楽領域の非重複、8MiB bootstrap、合成MIPSの分岐・load delay・ABI・取消・繰返し・正常/故障経路を確認した。rendererと結果確定glueを実際の生成コードで接続したモデルにより、復元frameから元commitが一度だけ実行されることを確認した。原ゲーム処理・GPU・CD/DMA・SPUの一部は明示したstubであり、エミュレーター試験の代わりではない。

媒体writerは新規出力専用。原Track1/2/CUEの全hash、生成物、変更sector閉集合、全出力読戻し、逆復元SHAを検証する。未変更sectorのparityを勝手に修復しない。公開・Drive保存は別途扱う。

## 媒体検証の現在地

比較基準は [v2試用候補](CANDIDATE_V2.md)。v3／v4は診断用であり、その実記録を根拠に[v5最小修正](CANDIDATE_V5.md)を実装し、独立レビュー・24試験入口・媒体verify／全byte再展開一致まで確認した。実ゲーム成功は未確認。元版と初回v1の検証記録は以下に区別して保持する。

- 改修候補CHD：347249065 bytes、SHA256 `6962e8439ddd98d9f236305c2e8690576b6567f5a4d9d9e0c81f77b1eb90e33c`。chdman raw/overall SHA1 verify成功。変更は63sectorで、BIN全出力再読戻し・逆復元原SHA・Track2/CUE不変を確認。CHD再抽出全byte一致と、再抽出結果から63sectorの変更を戻した原Track1 SHA一致も確認。整理後の非公開Drive `game-images` へ4分割ZIPを保存し、全partの再読込みSHA256と説明/manifest全文の一致を確認。
- 原版CHD：347240500 bytes、SHA256 `e816d05359f6aad5f2db4883c9ea71f357729bfb76d04ff9992062b512cb6655`。無改変BIN/CUEから変換し、verify成功、再抽出した両track全byte一致、音声pregap150sector維持を確認。本人依頼により非公開Driveへ4分割ZIPで保存し、全partをDriveから再読込みしてSHA256一致確認済み。
- いずれも実ゲーム起動確認ではない。原版CHDは改修機能を含まない。

## 再現入口

- `tools/verify_runtime_hooks.py`：元BOOTと16 hook wordの認証。
- `implementation/build_core.py --battle --map-cutin`：私的なcore/wrapper生成。原版BOOT/MAP_EFF入力を指定する。
- `implementation/layout.py`：固定された追加RAM領域。
- `analysis/battle-skip/`：入力・計算receipt・D0・commit/root連携。
- `analysis/result-display/`：元metadata捕捉と限定表示。
- `analysis/presentation/map_cutin_plan.py`：限定2演出のpure-copy recipe。
- `implementation/media/`：計画と新規媒体出力。

未知の特殊技能を通常flagだけで対応済みにしない。実機確認前に「完成」「全map/全技能対応」としない。

## 残項目との統合ソース

v5の修正後、タイトル人物抑止・fade・MAP開始索引を同時に組み合わせたCORE／wrapperと読取専用媒体計画を確認した。23 source hash・7部品再emit・34 hook・領域・認証CRC一致を独立レビュー。診断は索引と排他でOFF。新CHD／配布なし、実動未確認。[統合確認](INTEGRATED_SOURCE_CHECKPOINT.md)を参照。

## v6のscript寿命修正

v5追加ステートは同じB9拒否を保持し、元MAP一時領域は保存時に広範囲で別用途に使われていた。自然な読込み時に認証したCPU script全53826Bを追加RAM専用領域へ保全し、元source基点と描画用基点・世代を区別する。限定HP3rootの97命令・18相対edge・6子entryを原実装と照合し、全て同root内の命令境界に閉じることをbuilderでも要求する。global bank・画像・SDK宛先は変更しない。実動未確認。

### v6媒体保存

2026-10-25：CPU描画script寿命修正v6をCHD化。verify、両track再展開全byte一致、61sector逆復元原SHA、音声pregap保全、Drive全6file読戻し一致を確認。[v6候補](CANDIDATE_V6.md)。タイトル/fade/索引統合は含めない。本人のゲーム実動は未確認。

### v7残項目統合

本人v6正常報告を受け、title人物抑止・fade・索引を含む通常版v7を生成。診断OFF、索引との排他維持。34 hook/全領域/最終MAP認証/HP閉包と8テストを確認。CHD verify、両track再展開全byte一致、原版逆復元、音声pregap保全を確認。Drive保存は本人の明示承認後に成功し、全6fileの全内容読戻しSHA256一致・非公開ownerのみを確認。v7は本人の試した範囲で正常確認済み（`1792927186.774089`）。全MAP・全技能・各機能の網羅は未確認。
