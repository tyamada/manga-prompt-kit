# 瀬尾凪 全身原画v3 表情・追従試作v8

[試作v7](../nagi-fullbody-new-art-v3-tracking-v7/)を保全し、「あいさつ」の1.20〜1.30秒を中心に、[原画02](../nagi-fullbody-new-art-v3/art/wave-02.png)から[原画03](../nagi-fullbody-new-art-v3/art/wave-03.png)へ手を返して指を開く途中を調整しました。

- [1.17〜1.37秒の手の返しを並べた比較画像](preview/wave-v7-v8-hand-turn-frames.png)
- [上げ始めから待機復帰までの同じ画角の比較動画](preview/wave-v7-v8-full-run.mp4)
- [5方向の表情一覧](preview/five-angle-expressions.png)
- [ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v8.model3.json)

手のひらが返る動きに少し遅れて、指が広がるようにしました。原画02と03の輪郭を手首で揃え、途中の輪郭を一つの形として補間しました。手首近くの幅と袖口の軌道は従来の設定です。

Cubism Coreで全82フレームを照合しました。0.97秒の手首と2.00秒の戻りの手は画素単位でv7と一致し、終端は開始時と同じ待機姿勢に戻ります。手首位置と向きを揃えた輪郭だけの比較では、隣り合うコマで変わる画素数の最大値が839から577に減りました。[検証記録](preview/wave-v8-verification.json)

`source/prepare_v8.py <v5中間出力> <v8作業先>` でv7の構成を再生成し、手の返しを調整します。`source/build.ps1` でCMO3とMOC3を書き出し、`source/verify_v8.py <v8作業先> <Cubismのapp>` で比較資料を生成します。比較動画は無音です。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)
