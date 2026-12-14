# 瀬尾凪 全身原画v3 表情・追従試作v68

[v67](../nagi-fullbody-new-art-v3-tracking-v67/)を保全し、「左右の重心移動」の0.500秒で画面左の袖口、手の外縁・指先とスカート脇のすき間を[「重心移動01」](../nagi-fullbody-new-art-v3/art/shift-01.png)に合わせた。

- [同じ画角の通し比較（左 v67、右 v68）](preview/v67-v68-shift.mp4)
- [0.500秒の原画との重ね合わせ](preview/shift-01-overlay.jpg)
- [0.933秒の画面右の比較](preview/shift-02-preserved.jpg)
- [測定値](preview/verification.json) · [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v68.model3.json)

## 修正内容

固定画角で表示したときの画素の補間を考慮し、原画とv67を比較しながら元の袖と手の色・アルファを局所的に補正した。袖口の上下端と手の縁を含めて補正し、境界は袖の上側と隣接コマで徐々に弱めた。画面右、裾および脚のテクスチャには補正を入れていない。

## 確認結果

Cubism Coreで0〜3.400秒を60 fpsで205コマ比較した。0.500秒の袖口・手の平均輪郭差は0.21 → 0.06 px、スカート脇のすき間の平均幅誤差は0.206 → 0.094 px。対象領域のRGB差の平均値は1.987 → 0.949だった。

0.933秒は全画面がv67と画素単位で一致した。画面右は全区間で一致し、両足の靴底座標と裾の高さの差は0 px。裾のそばに隣接する2画素で最大1階調の差があり、裾の測定範囲の残りと脚の画素は一致した。3.067秒に同じ待機画像へ戻る。モーションデータはv67と同一で、VTube Studioでの実機再生は今回の確認範囲外。

## 再生成

1. [v67の再生成手順](../nagi-fullbody-new-art-v3-tracking-v67/#再生成)を実行し、作業先と比較出力の `shift-gap-67.rgb` を用意する。
2. `python source/prepare_shift_sleeve_hand.py <v67作業先> <shift-gap-67.rgb> <v68作業先>` で補正する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)で編集用CMO3とSDK 5.0形式を書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v68.py <v67のruntime> <v68作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_shift_sleeve_hand.py <比較作業先> <描画クラスのフォルダー> <Cubismのapp> preview` で通し比較、重ね合わせ、測定値を作る。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)
