# 瀬尾凪 全身原画v3 表情・追従試作v106

[v105](../nagi-fullbody-new-art-v3-tracking-v105/)を保全し、「あいさつ」の戻り1.80〜1.87秒で、奥の後ろ髪の内側にあるハイライトの明暗をつないだ。

- [1.80・1.83・1.87秒のハイライト拡大比較](preview/wave-return-highlight.jpg)
- [ひじの下と毛束の拡大比較](preview/wave-return-hair.jpg)
- [腕の上げ始めから待機に戻るまでの比較（左 v105・右 v106、無音）](preview/v105-v106-wave.mp4)
- [1.77秒の原画との重ね合わせ](preview/wave-177-overlays.jpg)
- [コマごとの比較結果](preview/verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v106.model3.json)

## 調整内容

v105では、奥の毛束の内側の細いハイライトが1.80秒で暗くなり、1.83秒で再び明るくなっていた。1.87秒の描画色を参考に、1.80秒と1.83秒の毛束の内側の色だけを調整した。毛束の不透明度と輪郭、隣の毛先と隙間を保った。

## 確認結果

Cubism Coreで、腕の上げ始めから待機に戻るまで前後の待機を含む106コマを、同じ画角で比較した。差分は1.80秒と1.83秒の奥の後ろ髪に収まった。1.77秒と1.87秒の描画は全画素で一致し、手首の測定座標、手の肌色領域の中央値、モーション曲線、靴の画素、開始と終了の待機姿勢も一致した。VTube Studioでの再生は未確認。

ハイライトを含む測定範囲の平均RGB値は、1.77〜1.87秒のコマ間で最大49.0階調から8.2階調の変化に収まった。奥側の輪郭の測定位置、中ほどの毛先の長さ、毛束の隙間の測定値はv105と一致した。拡大では1.80秒のハイライトが後続のコマよりわずかに淡く見える。

## 再生成

1. [v105の手順](../nagi-fullbody-new-art-v3-tracking-v105/#再生成)で、v105の作業先と `v105-wave.rgb` を用意する。
2. `python source/prepare_v106.py <v105作業先> <v106作業先>` を実行する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCMO3とSDK 5.0を書き出す。Javaヒープは `-Xmx8g`。
4. `python source/package_v106.py <v105のruntime> <v106作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_v106.py <v105作業先> <v106作業先> <描画クラスのフォルダー> <Cubismのapp>` で重ね合わせと比較動画を再生成する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)
