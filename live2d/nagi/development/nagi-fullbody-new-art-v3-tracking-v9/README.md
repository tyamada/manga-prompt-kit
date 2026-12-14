# 瀬尾凪 全身原画v3 表情・追従試作v9

[試作v8](../nagi-fullbody-new-art-v3-tracking-v8/)を保全し、[表情・顔向き原画v2](../nagi-fullbody-new-art-v3-expression-art-v2/)に合わせて顔の向きと表情を調整しました。

- [原画・v8・v9の5方向と原画への重ね合わせ](preview/five-angle-v8-v9-original-overlay.png)
- [正面の表情原画とv8・v9の拡大比較](preview/front-expressions-v8-v9-original.png)
- [5方向・4表情のv8とv9](preview/five-angle-expressions-v8-v9.png)
- [固定画角の比較動画](preview/v8-v9-face-comparison.mp4)
- [ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v9.model3.json) · [Cubism Coreの検証記録](preview/face-verification.json)

5方向の髪の外縁を補正し、左右端では前髪の毛先と奥側の目・眉に向きに応じた変形を加えました。鼻筋は斜めの描線に合わせて局所的に変形させ、口は斜めの幅と傾きを調整しました。正面の「静かに驚く」は上まぶたを持ち上げ、低い開口域で口を縦に丸くしました。微笑みの口角にも丸みを加えました。

原画との重ね合わせは5方向の顔向き原画、表情の直接比較は正面の原画を使用しています。動画は無音で、顔の往復、通常顔から驚きへの移行、まばたき・視線・開口を重ねた動きの順です。

## 確認結果

Cubism Coreの固定画角で、5方向すべてにおいて、鼻より上の3つの高さで測った髪の外縁の差が縮まりました。左右端を足した距離の全方向合計は111 pxから46 pxです。頬・顎脇の輪郭は引き継いだキーを基準にし、v8からの横差は計測点で最大約2.4 pxでした。−16°の画面右の頬にこの差が残っています。

正面の驚き表情では、口内の描画範囲が13×4 pxから8×10 pxになりました。5方向すべてで、半目から開眼すると白目と虹彩の描画が増え、閉眼で両方が消えることをレイヤー単独の描画で確認しました。

## 再生成

1. 試作v8の作業フォルダーには [v8の手順](../nagi-fullbody-new-art-v3-tracking-v8/README.md) で生成した入力一式を用意します。
2. `source/prepare_v9.py <v8作業先> <v9作業先>` で別の作業先にモデル入力を保存します。
3. `source/build.ps1 -BuildDirectory <v9作業先> -Javac <javac> -CubismApp <Cubismのapp>` で編集用CMO3とMOC3を書き出します。
4. `source/verify_v9.py <v9作業先> <Cubismのapp>` と `source/compare_presets_v9.py <v9作業先>` でランタイムと比較資料を生成します。

編集用CMO3はv9の作業フォルダーに保存しています。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)
