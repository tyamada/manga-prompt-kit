# 瀬尾凪 顔角度XYZ v33（右手のあいさつ・開発版）

[SDK 5.0試作ZIP](nagi-v33-vtube-studio-sdk50.zip) · [ランタイム入口](nagi-v33-gestures/nagi-v33-gestures.model3.json) · [編集用CMO3](nagi-angle-xyz-v33.cmo3) · [基準のv32](../nagi-angle-xyz-v32/)

[途中と上げ切った姿勢の全身立ち絵](wave-pose-art.md)を基準に、右腕の上腕・前腕・袖口を分け、肩と肘の曲がり方を調整しました。元の下ろした手から、上げ途中で手のひらを返し、肩の脇で手のひらを正面に向けます。手のひらの作画は2枚の立ち絵から取り込み、手首は独立して振れるようにしました。

ボタン1はあいさつ、2は説明、3はお礼です。v32と同じホットキー設定を引き継いでいます。あいさつは `ParamGestureArmR` 約0.52を上げ途中、0.96を上げ切った姿勢の目安にしています。`ParamGestureArmR` と新設の `ParamGestureWristR` は既定値0、範囲−1〜+1です。あいさつで使う手首の振りは約−0.54〜+0.58です。未接続だった `ParamHairBack` を外しています。

## 比較と確認

- [固定画角の全身比較](nagi-v32-v33-arm-full-comparison.mp4) · [肘・手首の拡大比較](nagi-v32-v33-arm-detail-comparison.mp4)（左v32、右v33。約13秒、VOICEVOX:波音リツ）
- Cubism Editor 5.3でモデルを開き、SDK 5.0互換で書き出しました。Cubism Coreで、上げ始めから戻しまでの右腕、袖口、手のひらの表示を、まばたき・視線・発話・待機の動きと重ねて確認しました。腕を上げたまま手首を振った際、袖の描画は同じ状態を保ちました。
- Windows版VTube Studio 1.35.10で、画面ボタン1からあいさつを再生しました。腕を下ろす途中と手を上げ切った姿勢の[実機と原画の比較・差分](vts-wave-pose-check.md)を掲載しています。実カメラ・実マイクによる追従は未検証です。

[モデルと作画の利用条件](../../LICENSE.md) · [VOICEVOX:波音リツ](https://voicevox.hiroshiba.jp/product/namine_ritsu/) · [波音リツの利用規約](https://www.canon-voice.com/terms/)
