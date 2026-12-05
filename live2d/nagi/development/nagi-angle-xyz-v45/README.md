# 瀬尾凪 顔角度XYZ v45（「説明」の手のひら・開発版）

[VTube Studio用 SDK 5.0 ZIP](nagi-v45-vtube-studio-sdk50.zip) · [ランタイム入口](nagi-v45-gestures/nagi-v45-gestures.model3.json) · [編集用CMO3](nagi-angle-xyz-v45.cmo3)

[全身ポーズ資料の「説明」](../nagi-joint-pose-art-v1/nagi-joint-present.png)を基に、手のひらを返すときの見かけの幅と、指先の向きの変化を追加しました。差し出すときは手のひらが徐々に見え、戻すときは指先が内側を向いてから下がります。手の付け根付近は変形量を抑えています。追加した `ParamPresentPalmR` は既定値0、範囲−1〜1で、既存の `ParamGestureWristR` も「説明」の中で調整しました。v44は別版として保存しています。

- [波音リツの音声付き比較（約2.7秒）](nagi-v44-v45-present-palm-ritsu-comparison.mp4)は左がv44、右がv45です。約0.35秒で「説明」が始まり、約1.1秒で手のひら、約1.7秒で手を戻す途中を見比べられます。[手のひらの拡大比較](nagi-v44-v45-present-palm-detail.png)
- VTube Studioで開発版の画面ボタン2を再生し、差し出し始めから待機への戻りまで、手首と袖口のつながりを確認しました。[VTube Studioでの確認画像](nagi-v45-present-vts.jpg)
- Cubism Coreの通し確認では、画素差は「説明」の50フレームに限られました。拡大時に前腕の袖の下に見える細い線はv44とv45の両方に残ります。

動画音声は VOICEVOX:波音リツです。[利用条件・クレジット](../../LICENSE.md)
