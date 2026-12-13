# 瀬尾凪 全身原画v3 表情・追従試作v48

[v47](../nagi-fullbody-new-art-v3-tracking-v47/)を保全し、「説明」の1.20秒付近で、右ひじの下にある二つの後ろ髪の毛束の隙間を原画03に合わせた。

- [原画03とv47・v48の拡大と重ね合わせ](preview/explain-03-hair-overlay.png) · [原画01〜04の同一画角比較](preview/art/fixed.jpg)
- [Windows版VTube Studioの通し比較動画](preview/v47-v48-vts-explain.mp4) · [手を差し出した状態の比較](preview/v47-v48-vts-hold.png)
- [寸法・接地・再発の確認記録](preview/verification.json) · [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v48.model3.json)

## 原因と修正

640×960の固定画角で原画03の輪郭からv47の輪郭までの距離を測ると、最も差が大きい点は右ひじより下、画面座標 (245, 385) にあった。原画03には後ろ髪の束の間に外までつながる細い隙間がある。v47の1.20秒に使う素材にも隙間が描かれていたが、素材を描画したとき出口に不透明な画素が残り、外周の抽出では閉じた穴として埋まった。比較画像の黄色い丸がこの測定点を示す。

毛束の縁、特にスカート脇の出口で不透明度を下げた。前後の10枚の素材に効果を段階的に入れ、素材のRGBと動きのキーを引き継いだ。Core描画の変更は1.067〜1.850秒、X=242〜253・Y=384〜428の範囲内。

## 確認

| 原画03と比較した1.20秒の測定 | v47 | v48 |
| --- | ---: | ---: |
| 右腕側の輪郭差の最大値 | 13.00 px | 5.83 px |
| 毛束の隙間付近の輪郭差の最大値 | 13.00 px | 1.41 px |
| 元の最大差測定点から輪郭まで | 13.00 px | 1.00 px |

Windows版VTube Studio 1.35.10の画面ボタンで両版の「説明」を再生した。同じ倍率と位置で全身と右腕を収録し、比較動画は手と袖の動きを基準として収録フレームを同期した。両版とも差し出しから待機復帰まで、画面上の左右の靴底は計測上0 pxの移動だった。演技中にv47で修正した横線の再発は見られず、Coreでも分割境界付近の画素は全170点でv47と一致した。両版の共通待機には既存の横線が見える。

## 再生成

1. [v47の手順](../nagi-fullbody-new-art-v3-tracking-v47/#再生成)でv47の作業先を用意する。
2. `python source/prepare_explain_hair.py <v47作業先> <v48作業先>` で髪の素材を調整する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)で編集用CMO3とSDK 5.0形式を書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v48.py <v47のruntime> <v48作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. [固定画角の再描画手順](../nagi-fullbody-phase-2-5/explain-v46/#再生成)でv47とv48のCore描画を保存する。VTube Studioの同じ画角の各収録を `v47-desktop.mkv` と `v48-desktop.mkv` に保存し、`python source/verify_explain_hair.py <Core出力先> <収録先> preview` で比較する。再生ボタンは確認用にVTube Studio上で有効化した。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)
