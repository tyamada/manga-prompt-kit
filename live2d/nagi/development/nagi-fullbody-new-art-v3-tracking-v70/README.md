# 瀬尾凪 全身原画v3 表情・追従試作v70

[v69](../nagi-fullbody-new-art-v3-tracking-v69/)を保全し、「左右の重心移動」の0.500秒付近で画面左の裾の縁に残る色差を[原画「重心移動01」](../nagi-fullbody-new-art-v3/art/shift-01.png)に近づけた。

- [同じ画角の通し比較（左 v69、右 v70）](preview/v69-v70-shift.mp4)
- [0.500秒の裾の拡大比較（原画、v69、v70）](preview/shift-01-hem.jpg)
- [測定値](preview/verification.json) · [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v70.model3.json)

## 修正内容

v69の描画と原画の拡大を比較し、裾の左端から最初のひだの縁に残る色差を絞った。描画時に補間される隣接テクスチャ画素に色差を分配し、布のRGBだけを調整した。補正範囲の元のアルファを保ち、前後のコマには裾の動きに沿って補正を弱めながら適用した。

## 確認結果

Cubism Coreで0〜3.400秒を60 fpsで205コマ比較した。0.500秒で裾の縁に沿う同一範囲を測ると、原画との平均RGB差は255階調で1.762 → 1.370に縮まった。

画素差は0.367〜0.650秒の18コマで画面左の裾だけに収まった。袖口・手・スカート脇のすき間は画素単位で一致し、靴底座標と裾全体・中央の高さは全区間で差が0 pxだった。0.933秒と「重心移動03〜04」の対応時刻も画素単位で一致した。3.067秒に開始時の待機画面へ戻り、モーションファイルはv69と同一。VTube Studioでの実機再生は今回の確認範囲外。

## 再生成

1. [v69の再生成手順](../nagi-fullbody-new-art-v3-tracking-v69/#再生成)を実行し、v69の作業先と比較出力の `shift-hem-69.rgb` を用意する。
2. `python source/prepare_shift_hem.py <v69作業先> <shift-hem-69.rgb> <v70作業先>` で色差を補正する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)で編集用CMO3とSDK 5.0形式を書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v70.py <v69のruntime> <v70作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_shift_hem.py <比較作業先> <描画クラスのフォルダー> <Cubismのapp> preview` で通し比較、拡大比較、測定値を作る。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)
