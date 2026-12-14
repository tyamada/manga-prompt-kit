# 瀬尾凪 全身原画v3 表情・追従試作v10

[試作v9](../nagi-fullbody-new-art-v3-tracking-v9/)を保全し、[表情・顔向き原画v2](../nagi-fullbody-new-art-v3-expression-art-v2/)の5方向を基準に、顔のパーツ分けと変形キーを組み直しました。全身と4つのモーションは既存の原画v3系統です。

- [前髪・左右の目と眉・鼻・口の切り出し一覧](preview/separated-original-parts.png) · [透過PNG原本](parts/)
- [5方向の原画と中間4方向の確認画像](preview/angle-keys-and-inbetweens.png)
- [正面の表情原画と試作v9・v10](preview/expressions-original-v9-v10.png) · [同じ画角の比較動画](preview/v9-v10-angle-sweep.mp4)
- [ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v10.model3.json) · [Cubism Coreの検証記録](preview/verification.json)

顔向きXの−16°、−8°、0°、＋8°、＋16°を原画の基準とし、その間の−12°、−4°、＋4°、＋12°にパーツの位置・幅・開きのキーを設けました。前髪は切り出しを形の参照にして既存メッシュの変形を補い、目と眉は原画由来の描線を方向ごとの形に合わせます。鼻は下地に残っていた描線を整理し、顔向き別の透過素材を隣り合う角度の間で合成します。「静かに驚く」の丸口は原画の切り出しを使い、大きく開く入力では通常の発話口へ戻します。

Cubism Coreで中間4方向の個別描画を確認し、9方向で閉眼時に白目・虹彩が消えることをレイヤー単独で確認しました。動画は無音で、顔の往復と、微笑み・まばたき・視線・口の開閉を重ねた動きを収録しています。表情別の直接比較には正面原画を使っています。

## 顔・首・衣装の位置比較

[5方向の重ね合わせ](preview/face-uniform-five-angle-overlay.png) · [目・鼻・口とリボンの拡大](preview/face-uniform-five-angle-details.png) · [座標の計測値](preview/face-uniform-position-measurements.json)

同じ画角で比べると、虹彩の中心はv10が約2〜4 px低く、鼻先と閉口線には最大5 pxと4 pxの横差があります。左右端の差は首と衣装に集中します。首の中央は−16°で約21 px左、＋16°で約25 px右に寄り、襟のV字と結び目も同じ方向へ移動しています。＋16°では結び目が約23 px右、約5 px上にあり、見えるリボン幅は約70 pxから56 pxになります。肩を含む上半身の外縁間は、同じ高さで原画より約9〜17 px狭く見えます。数値は640×960 pxの比較座標の目安で、肩の幅は衣装の外縁間を測りました。

`source/compare_face_and_uniform.py <v10作業先> <Cubismのapp>` で比較資料を生成できます。

## 再生成

1. [試作v8](../nagi-fullbody-new-art-v3-tracking-v8/)の生成手順で、全身とモーションの作業用入力を用意します。
2. `source/prepare_v10.py <v8作業先> <v10作業先>` で透過素材、作業用の変形キー、モデル生成用Javaを保存します。
3. `source/build.ps1 -BuildDirectory <v10作業先> -Javac <javac> -CubismApp <Cubismのapp>` で編集用CMO3とMOC3を書き出します。
4. `source/verify_v10.py <v10作業先> <Cubismのapp>` でランタイム、比較資料、検証記録を生成します。

編集用CMO3はv10の作業フォルダーに保存しています。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)
