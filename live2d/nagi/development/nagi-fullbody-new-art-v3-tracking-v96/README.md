# 瀬尾凪 全身原画v3 表情・追従試作v96

[v95](../nagi-fullbody-new-art-v3-tracking-v95/)を保全し、「あいさつ」1.77秒付近で袖口の下と前腕中央に残っていたしわを[1.77秒の原画](../nagi-fullbody-new-art-v3-tracking-v85/motion-art/art/wave-177.png)に近づけた。

- [1.77秒の袖口と前腕中央の拡大重ね合わせ](preview/wave-177-cuff-detail.jpg)
- [1.77秒の手から袖までの重ね合わせ](preview/wave-177-overlays.jpg)
- [腕の上げ始めから待機に戻るまでの比較（左 v95・右 v96、無音）](preview/v95-v96-wave.mp4)
- [測定値と確認範囲](preview/verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v96.model3.json)

## 調整内容

袖口の下の短いしわと前腕中央の斜めじわを別々に照合し、線の周辺だけの明暗を整えた。外縁と縫い目を補正範囲から外し、前後のコマにはしわの周囲の陰影だけを弱く反映した。

## 確認結果

1.77秒で、対象のしわ周辺と原画との平均RGB差（255階調）は1.4380から1.2262に減った。袖全体の比較範囲も2.7238から2.6838に減った。袖口の縫い目の測定値と外縁の平均位置差0.125 pxはv95と一致した。しわの太さと陰影には細かな差が残る。

Cubism Coreで腕の上げ始めから待機に戻るまで確認した。描画に差が出た1.77秒で、手首の座標と指の間隔の測定値はv95と一致した。作画素材の透明度、前後の描画、靴の画素、開始・終了姿勢、モーション曲線もv95と一致した。VTube Studioでの再生は未確認。

## 再生成

1. [v95の手順](../nagi-fullbody-new-art-v3-tracking-v95/#再生成)でv95の作業先、位置合わせ済み原画、比較用の描画を用意する。
2. `python source/prepare_v96.py <v95作業先> <v96作業先>` で補正した素材を生成する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCMO3とSDK 5.0を書き出す。Javaヒープは `-Xmx8g`。
4. `python source/package_v96.py <v95のruntime> <v96作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_v96.py <v95作業先> <v96作業先> <描画クラスのフォルダー> <Cubismのapp>` で重ね合わせと動画を再生成する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)
