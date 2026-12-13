# 瀬尾凪 全身原画v3 表情・追従試作v94

[v93](../nagi-fullbody-new-art-v3-tracking-v93/)を保全し、「あいさつ」1.77秒の袖口の外縁を[1.77秒の原画](../nagi-fullbody-new-art-v3-tracking-v85/motion-art/art/wave-177.png)に近づけた。

- [1.77秒の袖口の拡大重ね合わせ](preview/wave-177-cuff-detail.jpg)
- [1.77秒の手から袖までの重ね合わせ](preview/wave-177-overlays.jpg)
- [腕の上げ始めから待機に戻るまでの比較（左 v93・右 v94、無音）](preview/v93-v94-wave.mp4)
- [測定値と確認範囲](preview/verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v94.model3.json)

## 調整内容

1.77秒の外縁を高さごとに測り、袖口から前腕袖へつながる側面を原画に合わせて調整した。輪郭と隣接する影の移動量は縫い目と手首の付近で弱めた。補正したのはこの時刻の1コマ。

## 確認結果

正面1.77秒で、袖口から前腕袖につながる外縁と原画の横方向の平均差は0.545 pxから0.125 pxに減った。縫い目の平均RGB差（255階調）も9.3554から9.1381に減った。袖全体の陰影の平均RGB差は2.7414から2.7607になり、袖の陰影には差が残っている。

Cubism Coreで腕の上げ始めから待機に戻るまで再生した。1.77秒の手首の測定座標と、指の間隔・親指の輪郭・指の色の測定値はv93と一致した。前後の描画、開始・終了の待機姿勢、靴の画素、モーション曲線もv93と一致した。VTube Studio実機での再生は未確認。

## 再生成

1. [v93の手順](../nagi-fullbody-new-art-v3-tracking-v93/#再生成)でv93の作業先、位置合わせ済み原画、比較用の描画を用意する。
2. `python source/prepare_v94.py <v93作業先> <v94作業先>` で補正した素材を生成する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCMO3とSDK 5.0を書き出す。Javaヒープは `-Xmx8g`。
4. `python source/package_v94.py <v93のruntime> <v94作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_v94.py <v93作業先> <v94作業先> <描画クラスのフォルダー> <Cubismのapp>` で重ね合わせと動画を再生成する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)
