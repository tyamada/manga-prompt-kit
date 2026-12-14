# 瀬尾凪 全身原画v3 表情・追従試作v105

[v104](../nagi-fullbody-new-art-v3-tracking-v104/)を保全し、「あいさつ」の戻り1.80〜1.87秒で、奥の後ろ髪の下側に残っていた輪郭の切り替わりを整えた。

- [1.80・1.83・1.87秒の拡大比較](preview/wave-return-hair.jpg)
- [奥の毛束の下端に寄った拡大比較](preview/wave-return-lower-edge.jpg)
- [腕の上げ始めから待機に戻るまでの比較（左 v104・右 v105、無音）](preview/v104-v105-wave.mp4)
- [1.77秒の原画との重ね合わせ](preview/wave-177-overlays.jpg)
- [コマごとの比較結果](preview/verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v105.model3.json)

## 調整内容

1.80秒から1.83秒にかけて、奥の毛束の下側で縁の出っ張りと切れ込みが切り替わっていた。1.87秒の下側の輪郭を参考に、1.80秒と1.83秒の毛先の位置を揃え、既存の陰影に接するところで補正を弱めた。中ほどの毛先の長さと、ひじ下で開く毛束の隙間を保った。

## 確認結果

Cubism Coreで、腕の上げ始めから待機に戻るまで前後の待機を含む106コマを、同じ画角で比較した。差分は1.80秒と1.83秒の奥の後ろ髪の下側に収まった。1.77秒と1.87秒の描画は全画素で一致し、手首の測定座標、手の肌色領域の中央値、モーション曲線、靴の画素、開始と終了の待機姿勢も一致した。VTube Studioでの再生は未確認。

640 × 960画像の y=416〜433 で背景との明度差から輪郭を測ったところ、1.80・1.83・1.87秒の間の横移動は最大6 pxから1 px、平均1.56 pxから0.42 pxになった。中ほどの毛先の測定位置は上端から402・399・394 px、y=389での毛束の隙間は3・8・9 pxで、それぞれv104と一致した。拡大画像では、輪郭の内側のハイライトにコマごとの違いが残る。

## 再生成

1. [v104の手順](../nagi-fullbody-new-art-v3-tracking-v104/#再生成)で、v104の作業先と `v104-wave.rgb` を用意する。
2. `python source/prepare_v105.py <v104作業先> <v105作業先>` を実行する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCMO3とSDK 5.0を書き出す。Javaヒープは `-Xmx8g`。
4. `python source/package_v105.py <v104のruntime> <v105作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_v105.py <v104作業先> <v105作業先> <描画クラスのフォルダー> <Cubismのapp>` で重ね合わせと比較動画を再生成する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)
