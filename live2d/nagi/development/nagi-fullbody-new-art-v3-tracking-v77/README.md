# 瀬尾凪 全身原画v3 表情・追従試作v77

[v76](../nagi-fullbody-new-art-v3-tracking-v76/)を保全し、「左右の重心移動」の0.500秒付近で画面左の裾と背景の境目と、中央から画面右までの裾の色を[原画「重心移動01」](../nagi-fullbody-new-art-v3/art/shift-01.png)に近づけた。

- [同じ画角の通し比較（左 v76、右 v77）](preview/v76-v77-shift.mp4)
- [0.500秒の裾全幅の比較（原画、v76、v77）](preview/shift-01-full-hem.jpg)
- [0.500秒の画面左の拡大比較](preview/shift-01-hem.jpg)
- [測定値](preview/verification.json) · [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v77.model3.json)

## 修正内容

原画の布の下端を全幅でたどり、各ひだの端と、そのすぐ下の接する色を調整する範囲を作った。裾全幅と画面左の背景側の縁を別々に評価し、両方の原画との差を縮めながら補正した。量子化したテクスチャから固定画角にサンプリングした50%不透明度の輪郭は、補正した各コマで一致した。

## 確認結果

Cubism Coreで0〜3.400秒を60 fpsで205コマ比較した。0.500秒の原画との平均RGB差は、255階調で、背景に接する画面左の縁が2.450 → 2.415、左の測定帯が0.830 → 0.824、裾全幅が2.365 → 1.294。全幅の補正は中央から画面右で主に効き、画面左の縁の改善は小幅だった。

画素差は0.367〜0.650秒の18コマの裾付近に収まった。袖口・手の輪郭とスカート脇のすき間はv76と一致し、靴底座標と裾全体・中央の高さは全区間で差が0 px。0.933秒と「重心移動03〜04」の対応時刻は画素単位で一致し、3.067秒で開始と同じ待機画面に戻った。VTube Studio実機での再生は今回の確認範囲外。

## 再生成

1. [v76の再生成手順](../nagi-fullbody-new-art-v3-tracking-v76/#再生成)を実行し、v76の作業先と比較出力の `shift-hem-76.rgb` を用意する。
2. `python source/prepare_shift_hem.py <v76作業先> <shift-hem-76.rgb> <v77作業先>` で色差を補正する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)で編集用CMO3とSDK 5.0形式を書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v77.py <v76のruntime> <v77作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_shift_hem.py <比較作業先> <描画クラスのフォルダー> <Cubismのapp> preview` で通し比較、拡大比較、測定値を作る。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)
