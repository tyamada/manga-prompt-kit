# 瀬尾凪 全身原画v3 表情・追従試作v104

[v103](../nagi-fullbody-new-art-v3-tracking-v103/)を保全し、「あいさつ」の戻り1.80〜1.87秒で、ひじの下に見える奥の毛束の輪郭を整えた。

- [1.80・1.83・1.87秒の拡大比較](preview/wave-return-hair.jpg)
- [腕の上げ始めから待機に戻るまでの比較（左 v103・右 v104、無音）](preview/v103-v104-wave.mp4)
- [1.77秒の原画との重ね合わせ](preview/wave-177-overlays.jpg)
- [コマごとの比較結果](preview/verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v104.model3.json)

## 調整内容

1.80秒から1.83秒にかけて、奥の毛束の縁が中ほどで急に内側へ移っていた。1.80秒と1.83秒の縁を高さごとに調整し、1.87秒へ続く輪郭を整えた。手前の毛束の位置、中ほどの毛先の長さ、ひじ下で開く隙間を保った。

## 確認結果

Cubism Coreで、腕の上げ始めから待機に戻るまで前後の待機を含む106コマを、同じ画角で比較した。差分は1.80秒と1.83秒の後ろ髪付近に収まった。1.77秒と1.87秒の描画は全画素で一致し、手首の測定座標、手の肌色領域の中央値、モーション曲線、靴の画素、開始と終了の待機姿勢も一致した。VTube Studioでの再生は未確認。

1.80・1.83・1.87秒で、奥側の輪郭の横方向のコマ間移動は、640 × 960画像の y=400〜415 で最大6 pxから3 px、平均2.94 pxから1.09 pxになった。中ほどの毛先の測定位置は上端から402・399・394 px、y=389での毛束の隙間は3・8・9 pxで、それぞれv103と一致した。下側の毛先付近では、拡大すると輪郭の動きが見える。

## 再生成

1. [v103の手順](../nagi-fullbody-new-art-v3-tracking-v103/#再生成)で、v103の作業先と `v103-wave.rgb` を用意する。
2. `python source/prepare_v104.py <v103作業先> <v104作業先>` を実行する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCMO3とSDK 5.0を書き出す。Javaヒープは `-Xmx8g`。
4. `python source/package_v104.py <v103のruntime> <v104作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_v104.py <v103作業先> <v104作業先> <描画クラスのフォルダー> <Cubismのapp>` で重ね合わせと比較動画を再生成する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)
