# EXの実装現在地

2026-10-25。入力原本不変。private core生成と部品／接続モデル、63sector変更の新規BIN/CUE全読戻し、CHD生成・verify・再抽出全byte一致まで実施。本人確認ではプロローグのナレーション除外とR1早送りが動作。戦闘スキップとMAP兵器カットイン除外は動作しないとの報告があり、機能別に調査中。

## 初回候補の本人確認

- message `1792911216.963449`：プロローグのナレーション除外とR1早送りを確認。
- message `1792911186.680579`：戦闘スキップとMAP兵器カットイン除外が機能しないと報告。
- R1確認によりcoreの全変更が未適用と決めつけない。実媒体のMAP_EFFは予定した2分岐＋33B追加を含み、静的script改修はresident hookと独立。入力・HP安全判定とMAP演出実行経路を分けて調べる。
- タイトル時キャラクターcut-inはv1未対応であり、MAP兵器除外とは別。音楽cache・全タイトル・全戦闘の成功を推測しない。

## 統合した候補

- **プロローグ**：EXの3群だけの対象ナレーションredirectと、R1保持中の6内部更新上限。本文・BGM・通常入力・元の全文スキップを保持する。倍率は体感検証していない。
- **ステージタイトル**：3経路の専用背景をMAP上の表示へ変え、元タイトルspriteを維持。専用音声を抑止し、末尾の読取り待ちを延長する。
- **□の戦闘スキップ**：通常／移動後／敵側の元確認画面を認証し、release→単独押下、menu選択・元コマンド・全VM prefixを照合する。元計算→元の短絡分岐→共有資源/効果処理→限定的HP表示→元の結果確定一回という順序。独自のHP・報酬・技能状態書換えはしない。通常miss/hit/撃破、確認済みの防御/回避、結果が空の無反撃を限定判定し、未分類・代替対象・回復などは元演出へ戻す。
- **HP表示**：EXの元描画API・task pool・queue・metadataを限定的に借用し、退役・復元frame後に返す。原89/09を丸呼びしない。計算前のraw記録へ資源を巻き戻さず、共有後処理後の状態を保存復元する。
- **metadata捕捉**：元のStoreImage退避についてraw転送成功一件と元DrawSync成功を確認し、782Bだけ捕捉。現在のMAP_EFF全域CRCと重要script完全一致を要求する。候補RAM基底を全ゲーム共通の確定ロード先とは主張しない。MAP_EFF読込要求時に失効させる。同一scriptを保った別の画像資産遷移は実動未確認。
- **MAPカットイン**：確認したサイフラッシュ（武器ID349/354）とサイコブラスター（368）について、準備・音声停止・描画後処理を保ち、人物表示・付随音声/台詞・演出待ちを省略する。共用する別演出を直接変更しない。33B追加しても元のfile割当sector内に収まる。全MAP兵器対応とはしない。
- **音楽rawキャッシュ**：成功した不変rawデータのみ追加RAMに保持し、ヒット時も元低RAM宛先・SDK/SPU処理へ返す。画像キャッシュは追加しない。

## 次回用の識別修正

[DuckStation識別調査](DUCKSTATION_IDENTITY.md)に基づき、次回のISO rootとSYSTEM.CNFのみで内部BOOT名を `WRAP.EXE` → `SRWEXMOD.EXE` に分離するplannerを準備。ゲーム処理・wrapper/core bytes・元EX executable・LBAは不変。既配布v1は未更新で、SRW3ステートから再開しない。

## 未適用・対象外

会話ウィンドウ変更は本人の明示指示により対象外であり、元EX表示を保持する。EXに英語タイトルはないとの本人確認により、英語除外は対象から削除した。現在のタイトル候補は元spriteを使い、タイトル時のキャラクターカットイン除外と前後fade短縮は未実装。MAP開始索引再利用は未適用。wrapperのCRCは既に16要素nibble table方式で、原BOOT全body・core全体の照合を維持する。SRW3最新要件との対応は[現行範囲](../requirements/CURRENT_SCOPE.md)に分けて記載する。

追加差分の有限調査は別管理する。
- [タイトルfade候補](../analysis/presentation/TITLE_FADE_CANDIDATE.md)：明度operandの16→64変更候補。native coefficient更新16→4を確認したが、全title呼出連鎖は未確定のため未統合。英語除外は対象ではない。
- [MAP開始索引候補](../analysis/map-start-index/README.md)：EFFECT.BIN索引179～181の原データ対応と限定scopeを確認し、所有権contractを作成。native hook・root失効連携は未実装、初回媒体へは含めない。

索引・fadeのnative追加は初回候補の本人確認後に扱う。別途明示依頼されたタイトル時キャラクターカットインは次回候補用に原処理を確認する。既存媒体の内容を未検証の追加案と混同しない。

## 検証の範囲

原BOOTのSHAと各hook preimage、core内コード/状態/5MiB音楽領域の非重複、8MiB bootstrap、合成MIPSの分岐・load delay・ABI・取消・繰返し・正常/故障経路を確認した。rendererと結果確定glueを実際の生成コードで接続したモデルにより、復元frameから元commitが一度だけ実行されることを確認した。原ゲーム処理・GPU・CD/DMA・SPUの一部は明示したstubであり、エミュレーター試験の代わりではない。

媒体writerは新規出力専用。原Track1/2/CUEの全hash、生成物、変更sector閉集合、全出力読戻し、逆復元SHAを検証する。未変更sectorのparityを勝手に修復しない。公開・Drive保存は別途扱う。

## 媒体検証の現在地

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
