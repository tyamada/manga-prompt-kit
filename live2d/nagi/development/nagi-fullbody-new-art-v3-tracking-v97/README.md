# 瀬尾凪 全身原画v3 表情・追従試作v97

[v96](../nagi-fullbody-new-art-v3-tracking-v96/)を保全し、「あいさつ」1.77秒付近で袖の下側からひじに向かう陰影を[1.77秒の原画](../nagi-fullbody-new-art-v3-tracking-v85/motion-art/art/wave-177.png)に近づけた。

- [1.77秒の袖の下側とひじの拡大重ね合わせ](preview/wave-177-cuff-detail.jpg)
- [1.77秒の手から袖までの重ね合わせ](preview/wave-177-overlays.jpg)
- [腕の上げ始めから待機に戻るまでの比較（左 v96・右 v97、無音）](preview/v96-v97-wave.mp4)
- [測定値と確認範囲](preview/verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v97.model3.json)

## 調整内容

前腕袖の下側からひじへ向かう丸みに沿って、明るい帯と影のつながりを調整した。外縁と髪の境目を避け、両方の描画で布地が見える範囲の色を補正した。前後のコマでは陰影だけを弱くなじませた。

## 確認結果

1.77秒の袖下側の陰影で、原画との平均RGB差（255階調）は8.1326から4.3252に減った。袖口の縫い目と外縁、指の間隔と指の色の測定値はv96と一致した。ひじの外縁と髪の重なりには原画との差が残っている。

Cubism Coreで腕の上げ始めから待機に戻るまで確認した。描画に差が出た1.73〜1.90秒の4コマで、手首の座標と手の肌色領域の中央値はv96と一致した。作画素材の透明度、靴の画素、開始・終了の待機姿勢、モーション曲線も一致した。VTube Studio実機での再生は未確認。

## 再生成

1. [v96の手順](../nagi-fullbody-new-art-v3-tracking-v96/#再生成)でv96の作業先、位置合わせ済み原画、比較用の描画を用意する。
2. `python source/prepare_v97.py <v96作業先> <v97作業先>` で補正した素材を生成する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCMO3とSDK 5.0を書き出す。Javaヒープは `-Xmx8g`。
4. `python source/package_v97.py <v96のruntime> <v97作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_v97.py <v96作業先> <v97作業先> <描画クラスのフォルダー> <Cubismのapp>` で重ね合わせと動画を再生成する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)
