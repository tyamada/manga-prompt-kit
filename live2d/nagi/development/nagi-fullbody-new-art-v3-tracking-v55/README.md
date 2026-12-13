# 瀬尾凪 全身原画v3 表情・追従試作v55

[v54](../nagi-fullbody-new-art-v3-tracking-v54/)を保全し、「お礼」の1.033秒と1.733秒付近で、襟・肩・前髪の描線や陰影が重なって見える箇所を調整した。

- [全身と上半身を同じ画角で並べた通し比較（左 v54、右 v55）](preview/v54-v55-bow.mp4)
- [原画「お礼02〜04」との拡大比較](preview/original-comparison.jpg)
- [測定結果](preview/verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v55.model3.json)

## 修正内容

下げる途中は「お礼02〜03」、起き上がる途中は「お礼03〜04」の襟、肩の縫い目、前髪の束を照合した。各区間で一つの決め姿勢の描線を使い、前髪は目の位置、襟はあごとリボンの結び目の位置に合わせた。前髪の目より手前に出る部分にも同じ位置合わせを使った。肩の外形を保つため、素材の輪郭の透明度と外縁の狭い範囲を保持した。前後の姿勢で補正が自然に入り、抜けるようにした。

## 確認結果

Cubism Coreで0〜2.667秒を毎秒60点、計161点で比較した。v54で修正した0.433秒と0.800秒の画面は、v55でも画素単位で一致した。旧分割境界を含むY=331以降は全点でv54と一致し、袖・胴・後ろ髪と太ももの横線の再発は見られなかった。裾の高さと左右の靴底座標は全点で同じで、2.333秒に開始時と同じ待機に戻った。今回の再生確認はCubism Coreで実施した。

## 再生成

1. [v54の再生成手順](../nagi-fullbody-new-art-v3-tracking-v54/#再生成)でv54の作業先を用意する。
2. `python source/prepare_bow_lines.py <v54作業先> <v55作業先>` で描線を調整する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCMO3とSDK 5.0形式を書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v55.py <v54のruntime> <v55作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_bow_lines.py <比較作業先> <描画クラスのフォルダー> <Cubismのapp> preview` で比較動画、原画比較と測定値を作る。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)
