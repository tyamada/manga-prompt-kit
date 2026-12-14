# 瀬尾凪 全身原画v3 表情・追従試作v4

[試作v3](../nagi-fullbody-new-art-v3-tracking-v3/)を保全し、[表情・顔向き原画v2](../nagi-fullbody-new-art-v3-expression-art-v2/)に合わせて、左右端の頬から顎先にかけての輪郭を修正しました。主な対象は＋16°で原画より中央に残っていた顎先です。

- [原画とv3・v4の5方向の重ね合わせ](preview/five-angle-v3-v4-overlay.png)
- [同じ画角・波音リツ音声の比較動画](preview/tracking-v3-v4-ritsu.mp4)
- [ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v4.model3.json)

## 修正と確認

角度Xの絶対値が8°を超えてから、頬・顎だけに補正が徐々にかかります。耳と横髪のクリッピングはv3のデータを引き継ぎました。正面と±8°の描画を揃え、耳のArtMeshとマスクだけを描画した9方向でv3との一致を確認しました。

＋16°では原画に対する顎先の横差が約5 pxから約1 pxに縮まりました。同じ高さで測った頬の最大横差は4 pxから2 pxです。顎脇の一部には約5 pxの差が残っています。

[5方向の計測値](preview/five-angle-measurements.json)・[耳の描画比較](preview/ear-reveal-check.json)・[Cubism Coreの検証記録](preview/core-verification.json)

比較動画では、既存の「あいさつ」「説明」「お礼」「左右の重心移動」に、表情・まばたき・視線・口パクを重ねています。実カメラ・マイクでの追従は未確認です。

## 再生成

1. 試作v3の中間出力を用意し、`source/prepare_v4.py <v3中間出力> <v4作業先>` を実行します。
2. `source/build.ps1 -BuildDirectory <v4作業先> -Javac <javac> -CubismApp <Cubismのapp>` でCMO3とMOC3を書き出します。
3. `source/verify_v4.py <v4作業先> <Cubismのapp> --voice <試写音声の作業先>` でランタイムと比較資料を生成します。

編集用CMO3は作業先に保存しています。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

確認動画の音声 VOICEVOX: 波音リツ
