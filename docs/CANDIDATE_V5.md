# EX v5：戦闘スキップmetadata修正候補

2026-10-25。v4の本人ステートを根拠に修正。実ゲームでの修正成功は未確認。

## v2からの変更

- HP描画の参照先を、原処理が登録するdescriptor bank3として認証する。未登録bank0を要求していた誤りを修正。
- 自然な原処理の直後に、従来17行に加えてゼロ表示用4行を捕捉する。必要21行が連鎖終端であること、元pointer・bank登録・容量・世代を確認し、未対応状態は通常演出へ戻す。
- 表示時だけ必要metadataを借り、子task退役後に元の値を完全復元する。registry・画像・元計算・特殊技能・結果確定は変更しない。
- 既存v4の内部診断記録は維持。診断のために画面へ追加表示しない。

v2で確認済みのMAP兵器cut-in除外、プロローグ処理、元の低RAM消費先を維持する音楽rawcacheは保全する。新規のタイトル人物抑止・fade短縮・MAP開始索引再利用は今回は含めない。会話ウィンドウは変更しない。

## 検証と限界

元ステートのCOREと配布v4が一致し、同epoch/sequenceの自然処理前後・拒否時を比較した。原処理直後の必要21行は正常だが、拒否時は元表が再利用されていた。

合成MIPSでbank認証の拒否、21行の未対応連鎖拒否、zero行を含む保存・設置・復元、元のqueue/pool/global復元、ABIを確認。実ステートのPOST表を使った捕捉fixtureも838B一致を確認した。ただしGPU/SDK等はstubであり、実ゲームの描画成功や全技能対応を意味しない。

## 試用

4分割ZIP `.001`〜`.004`を同じフォルダへ置き、`.001`を開いてCHDを取り出す。
DuckStationのRAMを8 MiBに設定し、旧ステートから復帰せずCHDを新規起動する。通常のゲーム内セーブからの再開は可。
命中率などが出る開始確認画面で□を押して確認する。もし通常演出へ戻る場合、戦闘画面へ切り替わった後のDuckStationステートには最初の拒否記録が残る。今回の保存時点では実動未確認。

## 媒体照合

CHD `SRWEX_candidate_v5.chd`、347250391 bytes、SHA256 `1b1e8c153a0da5312a124368168ffeffc0bfde14606fc6fd952cdbda6b85225e`。chdman verify成功、再展開579259968Bの両track全byte一致、61sector逆復元原SHA一致、音声pregap150sector維持を確認。source commit `6018ff75f6dd8397aa7781304fb60c65fcbc375a`。

非公開Drive `Projects/romhack-srwex-rebuild/agent-work` に4parts＋説明・manifestを保存し、全6fileを再読込みしてbyte数とSHA256一致を確認した。v2／v3／v4比較媒体は保持。
