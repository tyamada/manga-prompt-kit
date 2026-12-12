# 瀬尾凪 全身原画v3 表情・追従試作v12

[試作v11](../nagi-fullbody-new-art-v3-tracking-v11/)を保全し、[顔向き・表情原画v2](../nagi-fullbody-new-art-v3-expression-art-v2/)を基に、襟とリボンを基準にした5方向の作画資料と開閉用リグを作りました。

- [原画とv11・v12の重ね合わせ](preview/v12-five-directions-overlay.png) · [5方向・4表情の原画とv12](preview/v12-expression-references.png) · [4表情の重ね合わせ](preview/v12-expression-overlays.png)
- [目と口の開閉用パーツ一覧](preview/v12-blink-mouth-parts.png) · [透過PNG](parts/)
- [同じ画角・波音リツ音声での比較動画](preview/v11-v12-expression-turn.mp4) · [中間4方向での表情・開閉・視線](preview/v12-midpoint-checks.png) · [Cubism Core検証結果](preview/v12-verification.json)
- [ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v12.model3.json) · [再利用できる制作依頼プロンプト](source/production-prompt.md)

[作画資料20枚](art/)は5方向の原画をリボンの結び目と襟のV字で位置合わせし、正面の表情を各方向の目・眉・口へ移したものです。衣装と髪の外周は同じ方向の通常顔に揃えています。[原画の登録座標](art/registration.json)

上・下まぶた、閉じ線、白目、虹彩を分け、既存の虹彩の大きさを保ちながら白目でクリップします。口内・舌・上下唇は共通の開口形状で変形し、舌は口内でクリップします。少し考える表情は視線と左右の眉、静かに驚く表情は上まぶたの見開き、安心して笑う表情は口角を原画に近づけました。向きの中間4箇所では、登録した原画の対応値から目・眉・鼻・口の位置と形を補間しています。頭・首・衣装のリグはv11を引き継ぎました。

検証動画は同じ固定画角で、通常顔の左右往復、まばたき・視線・発話の組み合わせ、3表情の入りと戻りを並べました。発話区間には同一の波音リツ音声と発音時刻を使用しています。Cubism Coreで9方向すべての左右独立閉眼、開口の4段階、舌の独立した表示を確認しました。実カメラ・実マイクの入力は未確認です。

## 4表情・5方向の部位別比較

[目・鼻・口の拡大比較](preview/v12-expression-face-details.png) · [首・襟・肩・胸元の比較と重ね合わせ](preview/v12-neck-collar-shoulders-comparison.png) · [計測値](preview/v12-art-anatomy-measurements.json)

通常顔は正面の虹彩の位置が近く、左右端で奥側の目の位置と前髪の重なりに差が残ります。「少し考える」では、原画ほど上へ視線が移りません。「静かに驚く」では見開きが控えめで、口は丸い形を保ちつつ、口内の濃い部分が小さく見えます。左右端の鼻筋の線は原画より淡く、「安心して笑う」の閉じ口は原画より浅い弧です。

首の中央は原画との差が5方向すべてで2 px以内です。＋16°では同じ高さで見える首幅が約39 pxに対して約55 pxあり、顎から襟へ下がる線にも差が残ります。肩の高さ付近の衣装幅は差が0〜3 px、胸元側の衣装幅は原画より約5〜12 px狭く見えます。＋16°でのリボンの見える幅は原画71 px、v12は66 pxでした。数値は640×960 pxの比較画面上の目安です。4表情間で顎下の比較範囲の画素が同じことを確認しました。横向きの原画が写る胸元までを比較しています。

`source/compare_expression_anatomy.py <v12作業先> <Cubismのapp>` で比較画像と計測値を再生成できます。

## 髪型の部位別比較

[髪の外周の重ね合わせ](preview/v12-hair-outer-outline.png) · [前髪・顔脇の毛束・後ろ髪の拡大](preview/v12-bangs-side-back-hair.png) · [外周の測定値](preview/v12-hair-comparison.json)

外周の左右端を頭頂付近から肩の上まで同じ高さで測ると、正面の差は最大4 px、左中間で8 px、右中間で4 pxでした。−16°は画面右の頭頂寄りが狭く、画面左の頬の高さでは外に広がります。＋16°は画面左の頭頂寄りが狭く、画面右の顎の高さでは外に広がります。計測した外縁の差は左右端でそれぞれ最大12 pxと14 pxです。

前髪は正面の分け目が近く、斜めでは原画の細い毛先の流れに対してv12の中央の束が太く見えます。顔脇では、原画でこめかみから頬へ回り込む毛先と、v12で耳や頬にかかる髪の位置に差があります。後ろ髪は原画の首から肩への流れに対して、v12は深く向いたときに首の高さで曲がりが目立ちます。後ろ髪の比較は原画に写る胸元までです。

`source/compare_hair_to_art.py <v12作業先> <Cubismのapp>` で比較資料を再生成できます。

## 再生成

1. [試作v11](../nagi-fullbody-new-art-v3-tracking-v11/)の作業用入力を準備します。
2. `source/register_expression_art.py` で原画・表情の位置合わせを出力します。
3. `source/prepare_v12.py <v11作業先> <v12作業先>` で開閉素材とモデル生成用Javaを保存します。
4. `source/build.ps1 -BuildDirectory <v12作業先> -Javac <javac> -CubismApp <Cubismのapp>` で編集用CMO3とMOC3を書き出します。
5. `source/verify_v12.py <v12作業先> <Cubismのapp> --voice <紹介音声の作業先>` で比較画像・動画とランタイムを出力します。音声フォルダーは既存の `face.wav` と `narration.json` を使います。音声フォルダーを省略すると合成開口の無音比較になります。

編集用CMO3はv12の作業フォルダーに保存しています。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

確認動画の音声　VOICEVOX:波音リツ
