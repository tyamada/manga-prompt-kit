# 瀬尾凪 全身原画v3 表情・追従試作v23

[v22](../nagi-fullbody-new-art-v3-tracking-v22/)で細い毛先の一部が内側へ寄ったため、原画「あいさつ03」に合わせて毛先の長さと毛束の隙間を整えた。腰から下のスカートの画面左側も原画に近づけ、裾に向けて補正を弱めた。手と袖口、ひじ直下の輪郭は前の調整を引き継いだ。描画が変わったのは1.43〜1.70秒の9コマ。

- [原画・v22・v23の拡大比較](preview/wave-sleeve-hair-detail.jpg)
- [同じ画角での通し比較（左v22・右v23、無音）](preview/wave-v22-v23.mp4)
- [Cubism Coreの測定記録](preview/wave-verification.json) · [ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v23.model3.json)

| 原画との差（1.53秒） | v22 | v23 |
| --- | ---: | ---: |
| 後ろ髪の画面左端の平均差（13行） | 3.15 px | 0.31 px |
| 毛先付近の平均輪郭差 | 1.47 px | 0.52 px |
| 腰から下のスカート外縁の平均差 | 4.50 px | 0.82 px |
| 腕側を含む領域の平均輪郭差 | 1.91 px | 1.28 px |
| 同領域の最大輪郭差 | 7.21 px | 8.00 px |

原画の毛先の根元には幅1〜2 pxの短い隙間があるが、書き出し画像では上端が細くつぶれ、原画の隙間の上端から描画した輪郭まで最大8 px離れた。毛束とスカートの平均値は改善し、最大差5 pxの目標は未達。手まで含む領域では、v22で確認した手の外縁の差も一部残る。

Cubism Coreで「あいさつ」の全83フレームを比較し、0.97秒、2.00秒、待機復帰の画像がv22と同じことを確認した。1.53秒の手の肌色領域の中央値は (210, 219) px のまま。「説明」「お礼」「左右の重心移動」の272フレームもv22と一致した。VTube Studio実機、呼吸、最終紹介動画はこの工程の確認範囲外。

## 再生成

1. [v22の再生成手順](../nagi-fullbody-new-art-v3-tracking-v22/#再生成)でv22の作業先を用意する。
2. `python source/prepare_wave_tips.py <v22作業先> <v23作業先>` を実行する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)をv23の作業先に適用する。今回の書き出しはJavaヒープに `-Xmx8g` を指定した。
4. [共通の比較スクリプト](../nagi-fullbody-new-art-v3-tracking-v21/source/verify_sleeve_hair.py)に `<v23作業先> <Cubismのapp> --base <v22モデルのフォルダー> --target <v23モデルのフォルダー> --tips` を渡す。CMO3と確認用ZIPはv23の作業先に保存する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)
