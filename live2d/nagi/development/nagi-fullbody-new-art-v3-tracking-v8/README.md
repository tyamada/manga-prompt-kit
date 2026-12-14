# 瀬尾凪 全身原画v3 表情・追従試作v8

[試作v7](../nagi-fullbody-new-art-v3-tracking-v7/)を保全し、「あいさつ」の1.20〜1.30秒を中心に、[原画02](../nagi-fullbody-new-art-v3/art/wave-02.png)から[原画03](../nagi-fullbody-new-art-v3/art/wave-03.png)へ手を返して指を開く途中を調整しました。

- [1.17〜1.37秒の手の返しを並べた比較画像](preview/wave-v7-v8-hand-turn-frames.png)
- [上げ始めから待機復帰までの同じ画角の比較動画](preview/wave-v7-v8-full-run.mp4)
- [5方向の表情一覧](preview/five-angle-expressions.png)
- [ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v8.model3.json)

手のひらが返る動きに少し遅れて、指が広がるようにしました。原画02と03の輪郭を手首で揃え、途中の輪郭を一つの形として補間しました。手首近くの幅と袖口の軌道は従来の設定です。

Cubism Coreで全82フレームを照合しました。0.97秒の手首と2.00秒の戻りの手は画素単位でv7と一致し、終端は開始時と同じ待機姿勢に戻ります。手首位置と向きを揃えた輪郭だけの比較では、隣り合うコマで変わる画素数の最大値が839から577に減りました。[検証記録](preview/wave-v8-verification.json)

`source/prepare_v8.py <v5中間出力> <v8作業先>` でv7の構成を再生成し、手の返しを調整します。`source/build.ps1` でCMO3とMOC3を書き出し、`source/verify_v8.py <v8作業先> <Cubismのapp>` で比較資料を生成します。比較動画は無音です。

## 顔向き・表情の原画比較

[5方向の輪郭と耳の重ね合わせ](preview/five-angle-original-overlay.png) · [表情原画と試作v8の5方向](preview/five-angle-expression-originals.png) · [計測値](preview/five-angle-original-measurements.json)

顔向き原画は頭頂・顎の高さとリボンの位置を基準に揃え、試作v8をCubism Coreの固定画角で描画しました。頬・顎脇の横差は計測点で最大3 px、顎先の横差は最大1 pxです。＋16°では原画で隠れる奥側の耳の肌色が試作にわずかに残り、左右端では前髪と目元の向きにも差があります。耳の面積は、耳周辺の範囲内で肌色を抽出した目安です。数値は640×960 pxの描画座標で、輪郭点は試作v5との顔部分の画素差がRGB各1以内であることを確認したうえで引き継ぎました。

表情原画は正面の決め形を使いました。正面同士では「静かに驚く」の丸い開口と目の見開き、「安心して笑う」の口角、「少し考える」の視線の上がり方が原画より控えめです。左右4方向は試作で同じ表情を適用したときの見え方を並べました。

`source/compare_expression_originals.py <描画作業先> <Cubismのapp>` で比較画像と計測値を生成できます。

### 部位別の比較

[顔と髪の輪郭](preview/face-hair-outline-originals.png) · [目・眉・鼻・口の拡大](preview/face-features-originals.png) · [髪の外縁の計測](preview/hair-outline-scanlines.json)

正面では輪郭が近く、±8°から髪の外縁に左右差が見えます。−16°では頭の画面右側、＋16°では左側の髪が原画より内側に入り、外縁の差は計測した高さでそれぞれ最大8 pxと9 pxでした。座標は640×960 pxの描画上で、紺紫の画素の左右端を用いた目安です。左右端では前髪のかかり方も異なり、横を向いた原画に比べて試作の奥側の目が丸く見えます。眉は前髪から見える弧、鼻は斜めで見える鼻筋と鼻先の描線、口は輪郭の厚みと口角に差があります。

正面の決め形では「少し考える」の左右のまぶたの差、「静かに驚く」の見開きと丸い開口、「安心して笑う」の目尻と口角が、原画より控えめです。5方向の直接比較には顔向き原画を、3表情の直接比較には正面原画を使用しました。

`source/compare_face_features.py <描画作業先> <Cubismのapp>` で再生成できます。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)
