# 瀬尾凪 全身原画v3 表情・追従試作v90

[v89](../nagi-fullbody-new-art-v3-tracking-v89/)を保全し、「あいさつ」1.77秒に残っていた親指の外縁、指先の描線と袖のしわを[1.77秒の原画](../nagi-fullbody-new-art-v3-tracking-v85/motion-art/art/wave-177.png)に近づけた。

- [1.77秒の原画・v89・v90と重ね合わせ](preview/wave-177-overlays.jpg)
- [腕の上げ始めから待機に戻るまで、同じ画角の比較（左 v89・右 v90、無音）](preview/v89-v90-wave.mp4)
- [測定値と確認範囲](preview/verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v90.model3.json)

## 調整内容

親指の外縁と指先の輪郭で、肌色と描線の境目を原画に近づけた。手の透明度と輪郭の位置を維持し、境目の色を局所的に補正した。差が残っていた前腕袖の折り目と陰影を調整し、補正を袖の内側に限定した。前後の4コマには袖の陰影の補正だけを弱く反映した。

## 確認結果

1.77秒で、原画に対する指の平均RGB差（255階調）は7.5964から6.3094、前腕袖では4.0143から2.9222に減った。肌色で判定した指全体のマスク差は49 pxから54 px、親指の測定範囲では33 pxから42 pxに増えた。作画素材の透明度は同一で、輪郭付近の色に差が残っている。

Cubism Coreで腕の上げ始めから待機に戻るまで確認した。補正した1.70〜1.83秒の5コマで、手首の測定座標はv89と一致した。手の肌色領域の中央値の差は最大1 px。開始・終了の待機姿勢と靴の画素、モーション曲線もv89と一致した。VTube Studio実機での再生は未確認。

## 再生成

1. [v89の手順](../nagi-fullbody-new-art-v3-tracking-v89/#再生成)でv89作業先、位置合わせ済み原画、比較用の描画を用意する。
2. `python source/prepare_v90.py <v89作業先> <v90作業先>` で指と袖の素材を生成する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCMO3とSDK 5.0を書き出す。Javaヒープは `-Xmx8g`。
4. `python source/package_v90.py <v89のruntime> <v90作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_v90.py <v89作業先> <v90作業先> <描画クラスのフォルダー> <Cubismのapp>` で重ね合わせと動画を再生成する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)
