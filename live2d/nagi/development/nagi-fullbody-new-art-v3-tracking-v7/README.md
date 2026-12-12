# 瀬尾凪 全身原画v3 表情・追従試作v7

[試作v6](../nagi-fullbody-new-art-v3-tracking-v6/)を保全し、「あいさつ」で腕を上げ切る途中の前腕袖と指先の描線を、[原画02](../nagi-fullbody-new-art-v3/art/wave-02.png)と[原画03](../nagi-fullbody-new-art-v3/art/wave-03.png)に合わせて調整しました。

- [原画02〜03と、前腕袖・指先の拡大比較](preview/wave-02-03-sleeve-and-fingers.png)
- [上げ始めから待機復帰までの同じ画角の比較動画](preview/wave-v6-v7-full-run.mp4)
- [ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v7.model3.json)

前腕袖の輪郭と袖口の位置を引き継ぎ、ひじから袖口へ向かう軸に沿って原画02〜03のしわを配置しました。手の向きが変わるところでは、手首の接点を揃え、指が一時薄く見える中間の形を作りました。指先は、その時点で見える側の線を一組に揃えました。

Cubism Coreで全82フレームを照合しました。0.97秒の原画02に合わせた手首と、2.00秒の手の輪郭は画素単位でv6と一致します。最後の待機姿勢も開始時と一致します。[検証記録](preview/wave-v7-verification.json)

`source/prepare_v7.py <v5中間出力> <v7作業先>` でv6の作画を再生成し、中間コマを差し替えます。`source/build.ps1` でCMO3とMOC3を書き出し、`source/verify_v7.py <v7作業先> <Cubismのapp>` で比較資料を生成します。編集用CMO3は作業先に保存しています。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)
