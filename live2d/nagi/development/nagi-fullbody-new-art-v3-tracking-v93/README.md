# 瀬尾凪 全身原画v3 表情・追従試作v93

[v92](../nagi-fullbody-new-art-v3-tracking-v92/)を保全し、「あいさつ」1.77秒の袖口の縫い目と前腕袖の陰影を[1.77秒の原画](../nagi-fullbody-new-art-v3-tracking-v85/motion-art/art/wave-177.png)に近づけた。

- [1.77秒の袖口と袖の拡大重ね合わせ](preview/wave-177-cuff-detail.jpg)
- [1.77秒の手から袖までの重ね合わせ](preview/wave-177-overlays.jpg)
- [腕の上げ始めから待機に戻るまでの比較（左 v92・右 v93、無音）](preview/v92-v93-wave.mp4)
- [測定値と確認範囲](preview/verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v93.model3.json)

## 調整内容

縫い目の曲線に沿って描線の濃さと両端を整え、袖口の下と前腕袖の陰影を原画に近づけた。布地の内側の色を調整し、手や袖の輪郭、腕の位置は維持した。前後のコマでは、袖の陰影を弱くなじませた。

## 確認結果

1.77秒で、袖口の縫い目に沿う範囲の平均RGB差（255階調）は11.0129から9.3554に減った。袖の陰影を測った範囲でも2.7884から2.7482に減った。袖口の外側では、原画と輪郭の細かな差が残る。

Cubism Coreで腕の上げ始めから待機に戻るまで再生した。描画に差が出た1.70〜1.80秒の4コマで、手首の測定座標と手の肌色領域の中央値はv92と一致した。1.77秒の指間、親指の輪郭、指の色の測定値もv92と一致した。作画素材の透明度、モーション曲線、待機姿勢を保持した。VTube Studio実機での再生は未確認。

## 再生成

1. [v92の手順](../nagi-fullbody-new-art-v3-tracking-v92/#再生成)でv92の作業先、位置合わせ済み原画、比較用の描画を用意する。
2. `python source/prepare_v93.py <v92作業先> <v93作業先>` で補正した素材を生成する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCMO3とSDK 5.0を書き出す。Javaヒープは `-Xmx8g`。
4. `python source/package_v93.py <v92のruntime> <v93作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_v93.py <v92作業先> <v93作業先> <描画クラスのフォルダー> <Cubismのapp>` で重ね合わせと動画を再生成する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)
