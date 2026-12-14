# 瀬尾凪 全身原画v3 表情・追従試作v60

[v59](../nagi-fullbody-new-art-v3-tracking-v59/)を保全し、「お礼」の0.93〜1.87秒付近で耳の上に残っていた肌色の小片を整えた。

- [同じ画角の通し比較（左 v59、右 v60）](preview/v59-v60-bow.mp4)
- [1.233秒の原画「お礼03」との比較](preview/bow03-ear-comparison.jpg)
- [頭の下げ始めから起き上がりまでの耳の拡大](preview/ear-transitions.jpg)
- [測定値](preview/verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v60.model3.json)

## 修正内容

立ち絵に残っていた耳の上端と、目の位置に追従する耳パーツが異なる高さに描かれ、耳が二重に見えていた。立ち絵側の耳の色を周囲の髪色で補い、1.233秒で耳パーツが原画「お礼03」に近い高さと縦幅になるよう調整した。頭の下げ始めと起き上がりでは、耳の位置と縦幅を段階的に元の値へつないだ。

## 確認結果

Cubism Coreで0〜2.667秒の161点を比較した。1.233秒では原画どおり、左右それぞれで一つの耳が見える。640×960の比較画面では、耳の肌色の中心と原画との差は左右とも1 px未満だった。肌色の範囲は画面左で原画61 pxに対して83 px、画面右で原画53 pxに対して77 pxと、原画より少し広く残る。両肩の外縁と目元の描画はv59と全点で一致し、裾の高さと左右の靴底座標の差は0 px。モーションはv59と同一で、2.333秒に開始時と同じ待機姿勢に戻った。袖・後ろ髪および太ももの旧分割境界で横線の再発は見られなかった。

## 再生成

1. [v59の再生成手順](../nagi-fullbody-new-art-v3-tracking-v59/#再生成)でv59の作業先を用意する。
2. `python source/prepare_bow_ears.py <v59作業先> <v60作業先>` で立ち絵の小片を補い、耳の調整値を作る。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCMO3とSDK 5.0形式を書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v60.py <v59のruntime> <v60作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_bow_ears.py <比較作業先> <描画クラスのフォルダー> <Cubismのapp> preview` で通し比較、目元の拡大と測定値を作る。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)
