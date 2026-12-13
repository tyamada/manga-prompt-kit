# 瀬尾凪 全身原画v3 表情・追従試作v91

[v90](../nagi-fullbody-new-art-v3-tracking-v90/)を保全し、「あいさつ」1.77秒の親指の外縁と指の間隔を[1.77秒の原画](../nagi-fullbody-new-art-v3-tracking-v85/motion-art/art/wave-177.png)に近づけた。

- [1.77秒の原画・v90・v91と重ね合わせ](preview/wave-177-overlays.jpg)
- [腕の上げ始めから待機に戻るまでの同じ画角の比較（左 v90・右 v91、無音）](preview/v90-v91-wave.mp4)
- [測定値と確認範囲](preview/verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v91.model3.json)

## 調整内容

Cubism Coreで描画したv90と位置合わせ済み原画を使い、親指の外縁を高さごとに照合した。先端や手のひらに向かうにつれて補正量を弱め、手首の位置を保った。ほかの指は間隔に差がある細い範囲を補正した。袖の斜めじわは布地の内側だけ陰影を調整した。変更は1.77秒の作画に限定した。

## 確認結果

正面1.77秒の肌色マスクを原画と照合したところ、親指では42 pxから21 px、指間の範囲では22 pxから11 px、指全体では54 pxから28 pxに差が減った。前腕袖の平均RGB差（255階調）は2.9222から2.8899に減った。袖の陰影には原画との差が残る。

Cubism Coreで腕の上げ始めから待機復帰まで通し再生した。1.77秒の手首の測定座標はv90と一致し、手の肌色領域の中央値の差は1 pxだった。前後の描画、靴の画素、開始・終了の待機姿勢、モーション曲線はv90と一致した。VTube Studio実機での再生は未確認。

## 再生成

1. [v90の手順](../nagi-fullbody-new-art-v3-tracking-v90/#再生成)でv90の作業先、位置合わせ済み原画、比較用の描画を用意する。
2. `python source/prepare_v91.py <v90作業先> <v91作業先>` で補正した素材を生成する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCMO3とSDK 5.0を書き出す。Javaヒープは `-Xmx8g`。
4. `python source/package_v91.py <v90のruntime> <v91作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_v91.py <v90作業先> <v91作業先> <描画クラスのフォルダー> <Cubismのapp>` で重ね合わせと動画を再生成する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)
