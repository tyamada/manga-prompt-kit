# 瀬尾凪 全身原画v3 表情・追従試作v92

[v91](../nagi-fullbody-new-art-v3-tracking-v91/)を保全し、「あいさつ」1.77秒の袖の陰影を[1.77秒の原画](../nagi-fullbody-new-art-v3-tracking-v85/motion-art/art/wave-177.png)に近づけた。

- [1.77秒の原画・v91・v92と重ね合わせ](preview/wave-177-overlays.jpg)
- [腕の上げ始めから待機に戻るまでの比較（左 v91・右 v92、無音）](preview/v91-v92-wave.mp4)
- [測定値と確認範囲](preview/verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v92.model3.json)

## 調整内容

袖口の下の短いしわ、前腕中央の斜めじわ、袖の下側の丸みにある陰影を、Cubism Coreで描画したv91と原画の差に基づいて調整した。布地の内側の色だけを補正し、手・袖口・袖の輪郭を保った。前後の4コマでは袖の角度に合わせて補正を移し、入りと戻りの補正量を弱めた。

## 確認結果

1.77秒で、補正したしわ周辺の平均RGB差（255階調）は3.9599から2.8440に減った。前腕袖の比較範囲全体では2.8899から2.7792に減った。縫い目の細部には原画との差が残る。

Cubism Coreで腕の上げ始めから待機に戻るまで再生した。補正した5コマすべてで手首の測定座標と手の肌色領域の中央値はv91と一致し、1.77秒で指の間隔と親指の輪郭の測定値も一致した。作画素材の透明度、靴の画素、開始・終了の待機姿勢、モーション曲線はv91と一致した。VTube Studio実機での再生は未確認。

## 再生成

1. [v91の手順](../nagi-fullbody-new-art-v3-tracking-v91/#再生成)でv91の作業先、位置合わせ済み原画、比較用の描画を用意する。
2. `python source/prepare_v92.py <v91作業先> <v92作業先>` で補正した素材を生成する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCMO3とSDK 5.0を書き出す。Javaヒープは `-Xmx8g`。
4. `python source/package_v92.py <v91のruntime> <v92作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_v92.py <v91作業先> <v92作業先> <描画クラスのフォルダー> <Cubismのapp>` で重ね合わせと動画を再生成する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)
