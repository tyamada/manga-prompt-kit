# 瀬尾凪 全身原画v3 表情・追従試作v89

[v88](../nagi-fullbody-new-art-v3-tracking-v88/)を保全し、「あいさつ」1.77秒の指の間に残る肌色の縁と、前腕袖中央のしわを[1.77秒の原画](../nagi-fullbody-new-art-v3-tracking-v85/motion-art/art/wave-177.png)に近づけた。

- [1.77秒の原画・v88・v89と重ね合わせ](preview/wave-177-overlays.jpg)
- [腕の上げ始めから待機に戻るまで、同じ画角の比較（左 v88・右 v89、無音）](preview/v88-v89-wave.mp4)
- [測定値と確認範囲](preview/verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v89.model3.json)

## 調整内容

Cubism Coreで描画したv88と位置合わせ済みの原画を照合し、指の間と親指の外縁だけを部分補正した。前腕中央の斜めじわと袖口脇は、布地の内側で明暗を調整した。前後の4コマには袖の色だけを弱く反映し、既存の手の輪郭と動きを保った。

## 確認結果

1.77秒で、指間の照合範囲の肌色マスク差は28 pxから18 px、袖の平均RGB差（255階調）は5.2033から4.0143に減った。指全体の平均RGB差も9.1071から7.5964に減った。指全体の肌色マスク差は46 pxから49 pxで、指間以外の輪郭には差が残っている。

Cubism Coreで腕の上げ始めから待機復帰まで再生した。調整した1.70〜1.83秒の5コマで、手首と手の肌色領域の中央値はv88と一致した。開始・終了の待機姿勢と靴の画素、モーション曲線もv88と一致した。VTube Studio実機での再生は未確認。

## 再生成

1. [v88の手順](../nagi-fullbody-new-art-v3-tracking-v88/#再生成)でv88作業先と位置合わせ済み原画、比較用の描画を用意する。
2. `python source/prepare_v89.py <v88作業先> <v89作業先>` で指と袖の素材を生成する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCMO3とSDK 5.0を書き出す。Javaヒープは `-Xmx8g`。
4. `python source/package_v89.py <v88のruntime> <v89作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_v89.py <v88作業先> <v89作業先> <描画クラスのフォルダー> <Cubismのapp>` で重ね合わせと動画を再生成する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)
