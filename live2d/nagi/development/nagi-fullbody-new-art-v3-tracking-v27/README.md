# 瀬尾凪 全身原画v3 表情・追従試作v27

[v26](../nagi-fullbody-new-art-v3-tracking-v26/)を保全し、「あいさつ04」に対応する1.70秒を中心に、袖口の側面、前腕袖の折れ、ひじ下の毛先を調整した。原画04の袖を手首に合わせ、ひじに向かって位置合わせの量を減らした。毛先は原画の外縁に寄せた。補正の強さは1.60〜1.83秒の8コマで徐々に増減させた。モーションキーを保ち、1.70秒の手の中心と手首の位置がv26と一致することを確認した。

- [原画04・v26・v27の拡大比較](preview/wave-04-return.jpg) · [同じ画角の通し比較（無音）](preview/wave-v26-v27.mp4)
- [袖・毛先の測定値](preview/wave-04-sleeve-hair.json) · [全コマの検証記録](preview/wave-return-verification.json) · [ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v27.model3.json)

| 1.70秒の原画04との差 | v26 | v27 |
| --- | ---: | ---: |
| ひじ下の髪の外縁の平均差 | 10.80 px | 1.60 px |
| 前腕下部と髪の外形の平均差 | 5.75 px | 2.36 px |
| 腕側全体の外形の平均差 | 4.90 px | 4.11 px |
| 腕側全体の外形の最大差 | 24.41 px | 23.26 px |

外形は固定画角のRGBマスクで測り、ひじ下の髪は15行で外縁を照合した。袖口と前腕袖の比較範囲では原画との色差が減った。指先の形と袖口の折れには差が残り、1.77秒付近の袖のしわにも切り替わりが見える。戻りの袖・髪の領域で、連続コマ間の平均RGB差の最大は17.58から19.10に上がった。腕側全体の輪郭はフェーズ2.5の合格目安に未達。

Cubism Coreで「あいさつ」の全83コマを描画した。開始、0.27秒・0.97秒・1.53秒・2.00秒と待機復帰、および「説明」「お礼」「左右の重心移動」の全272コマをv26と比較した。各確認点と3動作の最大RGB差は1階調以下。VTube Studio実機、呼吸、音声付きの最終試写は未確認。

## 再生成

1. [v26の再生成手順](../nagi-fullbody-new-art-v3-tracking-v26/#再生成)でv26の作業先を準備する。
2. `python source/prepare_return_sleeve.py <v26作業先> <v27作業先>` で入力を作る。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でv27を書き出す。Javaヒープに `-Xmx8g` を指定した。
4. [比較スクリプト](../nagi-fullbody-new-art-v3-tracking-v25/source/verify_wave_entry.py)に `<v27作業先> <Cubismのapp> --base <v26モデルのフォルダー> --target <v27モデルのフォルダー> --return-phase` を渡す。CMO3とVTube Studio確認用ZIPはv27の作業先に保存する。
5. `python source/measure_return_sleeve.py <v27作業先>` で袖口と毛先の測定値を再生成する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)
