# 瀬尾凪 全身原画v3 表情・追従試作v71

[v70](../nagi-fullbody-new-art-v3-tracking-v70/)を保全し、「左右の重心移動」の0.500秒付近で、画面左の裾に残る色差を[原画「重心移動01」](../nagi-fullbody-new-art-v3/art/shift-01.png)に近づけた。

- [同じ画角の通し比較（左 v70、右 v71）](preview/v70-v71-shift.mp4)
- [0.500秒の裾の拡大比較（原画、v70、v71）](preview/shift-01-hem.jpg)
- [測定値](preview/verification.json) · [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v71.model3.json)

## 修正内容

裾のひだの縁と布から脚へ切り替わる境界に残る色差を調整した。布の下端と、そのすぐ隣で布と肌の色が混ざる画素にも補正を配分した。素材のアルファを保ち、対象時刻の前後では裾の動きに沿って色の補正を弱めた。

## 確認結果

Cubism Coreで0〜3.400秒を60 fpsで205コマ比較した。0.500秒における裾の縁の原画との平均RGB差は、v70と同一の測定範囲で、255階調に対して1.370 → 0.944に縮まった。

画素差は0.367〜0.650秒の18コマで画面左の裾の局所だけに収まった。袖口・手の輪郭とスカート脇のすき間は画素単位で一致し、靴底座標と裾全体・中央の高さは全区間で差が0 pxだった。0.933秒と「重心移動03〜04」の対応時刻も画素単位で一致し、3.067秒で開始と同じ待機画面に戻った。VTube Studio実機での再生は今回の確認範囲外。

## 再生成

1. [v70の再生成手順](../nagi-fullbody-new-art-v3-tracking-v70/#再生成)を実行し、v70の作業先と比較出力の `shift-hem-70.rgb` を用意する。
2. `python source/prepare_shift_hem.py <v70作業先> <shift-hem-70.rgb> <v71作業先>` で色差を補正する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)で編集用CMO3とSDK 5.0形式を書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v71.py <v70のruntime> <v71作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_shift_hem.py <比較作業先> <描画クラスのフォルダー> <Cubismのapp> preview` で通し比較、拡大比較、測定値を作る。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)
