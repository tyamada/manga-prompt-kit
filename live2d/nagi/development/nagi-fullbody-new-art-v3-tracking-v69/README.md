# 瀬尾凪 全身原画v3 表情・追従試作v69

[v68](../nagi-fullbody-new-art-v3-tracking-v68/)を保全し、「左右の重心移動」の0.500秒前後で画面左の裾の縁に見える色差を[原画「重心移動01」](../nagi-fullbody-new-art-v3/art/shift-01.png)に近づけた。

- [同じ画角の通し比較（左 v68、右 v69）](preview/v68-v69-shift.mp4)
- [0.500秒の裾の拡大比較（原画、v68、v69）](preview/shift-01-hem.jpg)
- [測定値](preview/verification.json) · [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v69.model3.json)

## 修正内容

裾左端の下縁に沿う細い帯で原画と描画を照合し、布のRGBを補正した。補正した素材のアルファは変更せず、袖口、手、スカート脇のすき間からは範囲を離した。前後のコマでは裾の動きに補正範囲を追随させ、対象時刻から離れるにつれて補正を弱めた。

## 確認結果

Cubism Coreで0〜3.400秒を60 fpsで205コマ比較した。0.500秒の裾の細い帯で原画との差をRGB各チャンネルの平均絶対誤差で測ると、255階調に対して3.803 → 1.807に縮まった。

画素が変わったのは0.367〜0.650秒の18コマで、画面左の裾の範囲内。袖口、手とスカート脇のすき間、画面右は画素単位で一致した。両足の靴底座標、裾中央と全体の高さの差はともに0 px。「重心移動02〜04」の各対応時刻は全画面が一致し、3.067秒で開始と同じ待機画面に戻った。VTube Studio実機での再生は確認範囲外。

## 再生成

1. [v68の再生成手順](../nagi-fullbody-new-art-v3-tracking-v68/#再生成)を実行し、v68の作業先と比較出力の `shift-sleeve-hand-68.rgb` を用意する。
2. `python source/prepare_shift_hem.py <v68作業先> <shift-sleeve-hand-68.rgb> <v69作業先>` で色差を補正する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)で編集用CMO3とSDK 5.0形式を書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v69.py <v68のruntime> <v69作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_shift_hem.py <比較作業先> <描画クラスのフォルダー> <Cubismのapp> preview` で通し比較、拡大比較、測定値を作る。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)
