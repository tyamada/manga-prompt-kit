# 瀬尾凪 顔角度XYZ v34（右手のあいさつ・開発版）

[SDK 5.0試作ZIP](nagi-v34-vtube-studio-sdk50.zip) · [ランタイム入口](nagi-v34-gestures/nagi-v34-gestures.model3.json) · [編集用CMO3](nagi-angle-xyz-v34.cmo3) · [基準のv33](../nagi-angle-xyz-v33/)

[v33の全身立ち絵](../nagi-angle-xyz-v33/wave-pose-art.md)に合わせ、途中姿勢の肘と手首を体側へ寄せて高くし、前腕の角度と手のひらの大きさを調整しました。横髪を袖の作画から分けて腕の後ろに配置し、手を上げ切ったときの肘の外縁を整えました。

あいさつ・説明・お礼の割り当てとモーションはv33から引き継いでいます。あいさつはキー1または画面ボタン1で呼び出せます。

## 比較と確認

- [原画・v33・v34の姿勢比較](nagi-v34-wave-pose-comparison.png)は同じパラメータ値でのランタイム描画です。
- [固定画角・音声付きの全身比較](nagi-v33-v34-arm-full-comparison.mp4) · [右腕の拡大比較](nagi-v33-v34-arm-detail-comparison.mp4)。左がv33、右がv34です。音声はVOICEVOX:波音リツです。
- Windows版VTube Studioで画面ボタン1から再生し、[腕を戻す途中](vts-v34-wave-mid.jpg)と[手を上げ切った姿勢](vts-v34-wave-raised.jpg)を撮影しました。袖を横切っていた暗い毛束は解消しました。肘の脇には細い髪の輪郭が見える箇所があります。
- Cubism Editor 5.3でSDK 5.0向けに書き出し、Cubism Coreで右腕をまばたき・視線・発話・待機の動きと重ねて確認しました。実カメラと実マイクからの追従は未検証です。

[モデルと作画の利用条件](../../LICENSE.md) · [VOICEVOX:波音リツ](https://voicevox.hiroshiba.jp/product/namine_ritsu/) · [波音リツの利用規約](https://www.canon-voice.com/terms/)
