# 瀬尾凪 全身原画v3 表情・追従試作v98

[v97](../nagi-fullbody-new-art-v3-tracking-v97/)を保全し、「あいさつ」の1.77秒付近で、ひじの外縁と後ろ髪の重なりを[1.77秒の原画](../nagi-fullbody-new-art-v3-tracking-v85/motion-art/art/wave-177.png)に近づけた。

- [1.77秒のひじと後ろ髪の拡大重ね合わせ](preview/wave-177-elbow-hair.jpg)
- [1.77秒の手から袖までの重ね合わせ](preview/wave-177-overlays.jpg)
- [腕の上げ始めから待機に戻るまでの比較（左 v97・右 v98、無音）](preview/v97-v98-wave.mp4)
- [測定値と確認範囲](preview/verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v98.model3.json)

## 調整内容

ひじの脇で袖に重なっていた濃い毛束を細く収め、ひじの下に見える後ろ髪を原画の輪郭に沿って整えた。毛先まで補正をつなげた。前後のコマはそれぞれのひじと毛束の位置に合わせて補正を移し、入りと戻りで補正量を弱めた。袖口と手を調整範囲から外した。

## 確認結果

1.77秒のひじと後ろ髪の測定範囲で、原画との平均RGB差（255階調）は32.3914から8.2755に減った。濃い髪として判定したマスクの差は550 pxから92 pxに減った。戻りの1.83秒付近では細い毛先の色差がわずかに残る。

Cubism Coreで腕の上げ始めから待機に戻るまで通し再生した。補正した1.67〜1.87秒の7コマで、手首の測定座標と手の肌色領域の中央値がv97と一致した。1.77秒の指の間隔と袖口の外縁の測定値、モーション曲線、靴の画素、開始・終了の待機姿勢もv97と一致した。VTube Studioでの再生は未確認。

## 再生成

1. [v97の手順](../nagi-fullbody-new-art-v3-tracking-v97/#再生成)でv97の作業先、位置合わせ済み原画、比較用の描画を用意する。
2. `python source/prepare_v98.py <v97作業先> <v98作業先>` で補正した素材を生成する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCMO3とSDK 5.0を書き出す。Javaヒープは `-Xmx8g`。
4. `python source/package_v98.py <v97のruntime> <v98作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_v98.py <v97作業先> <v98作業先> <描画クラスのフォルダー> <Cubismのapp>` で重ね合わせと動画を再生成する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)
