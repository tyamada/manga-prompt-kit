# 瀬尾凪 全身原画v3 表情・追従試作v87

[v86](../nagi-fullbody-new-art-v3-tracking-v86/)を保全し、「あいさつ」1.77秒の指先の開き方と袖のしわを[1.77秒の原画](../nagi-fullbody-new-art-v3-tracking-v85/motion-art/art/wave-177.png)に近づけた。

- [1.77秒の原画・v86・v87と重ね合わせ](preview/wave-177-overlays.jpg)
- [腕の上げ始めから待機復帰までの同じ画角の比較（左 v86・右 v87、無音）](preview/v86-v87-wave.mp4)
- [測定値と確認範囲](preview/verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v87.model3.json)

## 調整内容

v86で位置合わせした原画から指先の輪郭を取り込み、指の間が開いて見えるようにした。手首と手のひらの中央から離れた範囲に補正を限定した。袖口の輪郭を保ち、前腕側の布地の内側でしわと陰影を原画に近づけた。前後のコマでは既存の指の輪郭を一枚のまま変形し、指の位置と向きに沿って補正量を徐々に変えた。

## 確認結果

1.77秒に原画と照合した範囲で、指の肌色マスクの差は148 pxから55 px、袖の平均RGB差（255階調）は11.2512から6.6834に減った。指の先端や袖のしわには原画との差が残る。

Cubism Coreで腕の上げ始めから待機復帰まで再生し、補正した1.63〜1.90秒の9コマを拡大した。手首の測定座標は全9コマでv86と一致した。指の変形に伴う手の肌色領域の中央値の差は最大1 px。モーション曲線はv86と一致し、靴の画素と開始・終了の待機姿勢も一致した。VTube Studio実機での再生は未確認。

## 再生成

1. [v86の再生成手順](../nagi-fullbody-new-art-v3-tracking-v86/#再生成)に沿って、v86の作業フォルダーと原画の位置合わせ画像、比較用のCore描画を用意する。
2. `python source/prepare_v87.py <v86作業先> <v87作業先>` で補正した作画素材を作る。
3. [v14の手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCMO3とSDK 5.0を書き出す。Javaヒープは `-Xmx8g`。
4. `python source/package_v87.py <v86のruntime> <v87作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_v87.py <v86作業先> <v87作業先> <描画クラスのフォルダー> <Cubismのapp>` で比較を再生成する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)
