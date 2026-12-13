# 瀬尾凪 全身原画v3 表情・追従試作v26

[v25](../nagi-fullbody-new-art-v3-tracking-v25/)を保全し、「あいさつ04」に近づくよう、腕を戻し始める姿勢を調整した。v25では1.63秒が原画に最も近かったが、手は原画より約50 px高かった。1.53秒の上げ切りから手を急に落とさないよう、原画04との照合点を1.70秒に置き、1.57〜1.93秒の12コマで手と袖口を一緒に動かした。ひじに近づくほど移動を小さくし、胴に接する部分で変形を弱めた。

- [原画04・v25・v26の拡大比較](preview/wave-04-return.jpg) · [同じ画角の通し比較（無音）](preview/wave-v25-v26.mp4)
- [Cubism Coreの測定記録](preview/wave-return-verification.json) · [前腕の目印と角度](preview/return-reference-points.json) · [ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v26.model3.json)

| 1.70秒の比較 | 原画04 | v25 | v26 |
| --- | ---: | ---: | ---: |
| 手の中心の目安（X, Y） | (208, 270) px | (166, 236) px | (205, 271) px |
| 前腕の鉛直からの角度の目安 | 17.6° | 29.6° | 15.9° |
| 腕側の平均輪郭差 | — | 11.16 px | 4.90 px |
| 腕側の最大輪郭差 | — | 58.05 px | 24.41 px |

手の中心は手の肌色画素の中央値。前腕の角度は、同じ画角で袖のひじ側下端の中央を目視で取り、手首と結んだ線の見かけの角度。腕側の輪郭差は背景を揃えた同じRGB閾値で測定した。手と前腕の位置・傾きは原画に近づいたが、袖の折れ方、袖口側面、ひじ下の髪と手の指の輪郭に差が残り、輪郭の合格目安は未達。

Coreで全83コマを比較した。約0.27秒・0.97秒・1.53秒・2.00秒と待機復帰の描画、およびほかの3動作の全272コマがv25と一致した。VTube Studio実機、呼吸、音声付きの最終試写はこの工程の確認範囲外。

## 再生成

1. [v25の再生成手順](../nagi-fullbody-new-art-v3-tracking-v25/#再生成)でv25の作業先を準備する。
2. `python source/prepare_wave_return.py <v25作業先> <v26作業先>` で入力素材を作成する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でv26を書き出す。今回はJavaヒープに `-Xmx8g` を指定した。
4. [比較スクリプト](../nagi-fullbody-new-art-v3-tracking-v25/source/verify_wave_entry.py)に `<v26作業先> <Cubismのapp> --base <v25モデルのフォルダー> --target <v26モデルのフォルダー> --return-phase` を渡す。CMO3と確認用ZIPはv26の作業先に保存する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)
