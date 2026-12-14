# 瀬尾凪 全身原画v3 表情・追従試作v88

[v87](../nagi-fullbody-new-art-v3-tracking-v87/)を保全し、「あいさつ」1.77秒付近の指の間隔と前腕袖のしわを[1.77秒の原画](../nagi-fullbody-new-art-v3-tracking-v85/motion-art/art/wave-177.png)に近づけた。

- [1.77秒の原画・v87・v88と重ね合わせ](preview/wave-177-overlays.jpg)
- [腕の上げ始めから待機までの同じ画角の比較（左 v87・右 v88、無音）](preview/v87-v88-wave.mp4)
- [測定値と確認範囲](preview/verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v88.model3.json)

## 調整内容

人差し指から小指までの間と、親指の外側を原画の輪郭に近づけた。手のひらの手首側へ向けて補正を弱め、手首の位置を保ち、前後のコマは既存の輪郭を一枚のまま変形した。前腕袖の内側ではしわと陰影を原画に寄せ、袖口と腕の外形を保った。

## 確認結果

1.77秒の指間を含む測定範囲で、原画と肌色マスクが異なる画素は39 pxから28 pxに減った。指全体では55 pxから46 px、前腕袖の平均RGB差（255階調）は6.6834から5.2033に減った。指の縁と袖の細かなしわには差が残る。

Cubism Coreで腕の上げ始めから待機に戻るまで再生した。補正した1.63〜1.90秒の9コマで、手首の測定座標はv87と一致した。手の肌色領域の中央値のずれは最大0.5 px。拡大して指の輪郭の連続を確認し、靴の画素と開始・終了の待機姿勢はv87と一致した。モーション曲線はv87と同一。VTube Studio実機での再生は未確認。

## 再生成

1. [v86の手順](../nagi-fullbody-new-art-v3-tracking-v86/#再生成)で位置合わせ済み原画と描画データを用意する。[v87の手順](../nagi-fullbody-new-art-v3-tracking-v87/#再生成)でv87比較用の描画も用意する。
2. `python source/prepare_v88.py <v86作業先> <v88作業先>` で指と袖の補正をまとめて生成する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCMO3とSDK 5.0を書き出す。Javaヒープは `-Xmx8g`。
4. `python source/package_v88.py <v87のruntime> <v88作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_v88.py <v87作業先> <v88作業先> <描画クラスのフォルダー> <Cubismのapp>` で重ね合わせと動画を再生成する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)
