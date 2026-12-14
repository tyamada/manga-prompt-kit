# 瀬尾凪 全身原画v3 表情・追従試作v95

[v94](../nagi-fullbody-new-art-v3-tracking-v94/)を保全し、「あいさつ」1.77秒の前腕袖の内側に残っていた陰影を[1.77秒の原画](../nagi-fullbody-new-art-v3-tracking-v85/motion-art/art/wave-177.png)に近づけた。

- [1.77秒の袖口と袖の陰影の拡大重ね合わせ](preview/wave-177-cuff-detail.jpg)
- [1.77秒の手から袖までの重ね合わせ](preview/wave-177-overlays.jpg)
- [腕の上げ始めから待機に戻るまでの比較（左 v94・右 v95、無音）](preview/v94-v95-wave.mp4)
- [測定値と確認範囲](preview/verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v95.model3.json)

## 調整内容

v94で合わせた外縁のすぐ内側に残っていた影を照合し、前腕袖の曲面に沿う明暗を整えた。縫い目と袖口の外縁から離れた布地の色を調整した。陰影の補正は前後の作画に弱く反映した。

## 確認結果

1.77秒の袖内側の対象範囲で、原画との平均RGB差（255階調）は1.9249から1.6804に減った。袖全体の比較範囲でも2.7607から2.7238に減った。袖口の外縁の平均位置差は0.125 pxのまま。縫い目の測定結果もv94と一致した。

Cubism Coreで腕の上げ始めから待機に戻るまで再生し、1.77秒の手首の座標と手の肌色領域の中央値、指間の測定値がv94と一致することを確認した。描画に差が出たのは1.77秒の1コマ。靴の画素と開始・終了の待機姿勢、モーション曲線もv94と一致した。VTube Studio実機での再生は未確認。

## 再生成

1. [v94の手順](../nagi-fullbody-new-art-v3-tracking-v94/#再生成)でv94の作業先と位置合わせ済み原画、比較用の描画を用意する。
2. `python source/prepare_v95.py <v94作業先> <v95作業先>` で補正した素材を生成する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCMO3とSDK 5.0を書き出す。Javaヒープは `-Xmx8g`。
4. `python source/package_v95.py <v94のruntime> <v95作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_v95.py <v94作業先> <v95作業先> <描画クラスのフォルダー> <Cubismのapp>` で重ね合わせと動画を再生成する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)
