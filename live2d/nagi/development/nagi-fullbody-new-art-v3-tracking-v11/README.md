# 瀬尾凪 全身原画v3 表情・追従試作v11

[試作v10](../nagi-fullbody-new-art-v3-tracking-v10/)を保全し、[表情・顔向き原画v2](../nagi-fullbody-new-art-v3-expression-art-v2/)の5方向に合わせて、首・襟・肩・リボンと目・鼻・口を調整しました。

- [原画v2・試作v10・v11の5方向と重ね合わせ](preview/v10-v11-face-uniform-five-angles.png)
- [目・鼻・口と首・衣装の拡大比較](preview/v10-v11-face-uniform-details.png)
- [固定画角での比較動画](preview/v10-v11-uniform-comparison.mp4)
- [ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v11.model3.json)

横向きの変形を顎から首の途中までで徐々に弱め、襟とリボンを胸元に留めました。首の幅と衣装の外縁、襟のV字、リボンの結び目と左右の輪を分けて補正しました。

目の位置を原画の高さに近づけ、左右端では奥側の上まぶたの開きを補いました。鼻と閉口線の位置を個別に調整し、閉口線を少し濃くしました。虹彩のパーツ寸法と既存の目の開閉・視線・発話の入力を引き継いでいます。

## 確認結果

Cubism Coreの静止画比較で、左右端の首の中心と原画との差は、−16°で20.5 pxから1 px、＋16°で25 pxから1 pxに縮まりました。肩を含む衣装の外縁間は、5方向すべてで原画との差が2 px以内です。＋16°のリボンの幅は56 pxから66 pxに広がり、原画の70 pxとの差は4 pxです。数値は640×960 pxの比較画面で測りました。

通常顔と、微笑み・まばたき・視線・口の開閉を重ねた動きを固定画角で比較しました。9方向で閉眼時の白目・虹彩の非表示を確認し、待機上半身のメッシュは−16°から＋16°まで2°刻みで三角形の反転がありませんでした。

[位置・幅の測定値](preview/v11-measurements.json) · [目の開閉の検証記録](preview/v11-eye-masking.json)

## 再生成

1. [試作v10](../nagi-fullbody-new-art-v3-tracking-v10/)の作業用入力を用意します。
2. `source/prepare_v11.py <v10作業先> <v11作業先>` で原画比較の計測を基に作業用データとモデル生成用Javaを保存します。
3. `source/build.ps1 -BuildDirectory <v11作業先> -Javac <javac> -CubismApp <Cubismのapp>` で編集用CMO3とMOC3を書き出します。
4. `source/verify_v11.py <v11作業先> <Cubismのapp>` でランタイム、比較画像・動画、検証記録を生成します。

編集用CMO3はv11の作業フォルダーに保存しています。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)
