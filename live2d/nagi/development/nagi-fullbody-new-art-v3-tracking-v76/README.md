# 瀬尾凪 全身原画v3 表情・追従試作v76

[v75](../nagi-fullbody-new-art-v3-tracking-v75/)を保全し、「左右の重心移動」の0.500秒付近で画面左の裾と背景が接する縁を[原画「重心移動01」](../nagi-fullbody-new-art-v3/art/shift-01.png)に近づけた。

- [同じ画角の通し比較（左 v75、右 v76）](preview/v75-v76-shift.mp4)
- [0.500秒の裾の拡大比較（原画、v75、v76）](preview/shift-01-hem.jpg)
- [0.500秒の裾全幅の比較](preview/shift-01-full-hem.jpg)
- [測定値](preview/verification.json) · [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v76.model3.json)

## 修正内容

背景と接する縁と、左の裾の測定帯の両方で原画との差を比較しながら、各テクスチャ画素の色と透明度を調整した。固定画角にサンプリングした50%不透明度の輪郭は8ビット化後も補正した各コマで一致する。前後のコマでは裾の動きに沿って補正を弱めた。

## 確認結果

Cubism Coreで0〜3.400秒を60 fpsで205コマ比較した。0.500秒の原画との平均RGB差は、255階調で背景に接する縁が2.558 → 2.450、左の裾の測定帯が0.850 → 0.830。原画の布の下端に沿って裾全幅を測ると2.367 → 2.365で、全幅での変化はごく小さい。

画素差は0.367〜0.650秒の18コマで画面左の裾の局所だけに収まった。袖口・手の輪郭とスカート脇のすき間は画素単位で一致し、靴底座標と裾全体・中央の高さは全区間で差が0 pxだった。0.933秒と「重心移動03〜04」の対応時刻も画素単位で一致し、3.067秒で開始と同じ待機画面に戻った。VTube Studio実機での再生は今回の確認範囲外。

## 再生成

1. [v75の再生成手順](../nagi-fullbody-new-art-v3-tracking-v75/#再生成)を実行し、v75の作業先と比較出力の `shift-hem-75.rgb` を用意する。
2. `python source/prepare_shift_hem.py <v75作業先> <shift-hem-75.rgb> <v76作業先>` で色差を補正する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)で編集用CMO3とSDK 5.0形式を書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v76.py <v75のruntime> <v76作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_shift_hem.py <比較作業先> <描画クラスのフォルダー> <Cubismのapp> preview` で通し比較、拡大比較、測定値を作る。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)
