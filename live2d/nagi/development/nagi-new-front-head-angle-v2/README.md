# 瀬尾凪 新規正面モデルの顔角度 XYZ v2

[編集用CMO3](nagi-new-front-head-angle-v2.cmo3) · [重なりの補足作画PSD](nagi-head-angle-overlap-layers-v2.psd) · [Viewer用モデル](runtime/nagi-new-front-head-angle-v2.model3.json) · [顔角度 XYZ v1](../nagi-new-front-head-angle-v1/)

左右端に傾きを重ねたとき、髪と襟の間に見えていた明るい細線を修正しました。左右の毛束の奥まで襟と肩の色を描き足し、首元の隙間にも肌色の下地を追加しました。顔角度の変形キーと2本のモーションは v1 と共通です。

Cubism Viewer 5.3.05 で `HeadAngleCheck` と `Narration` を通し再生しました。左右端、傾き、片目閉じと半開き、視線、眉、口の開閉と横幅が重なる区間で髪と襟を目視確認しました。

深く傾けた一部の姿勢では、襟の付け根にごく薄い色差が残ります。

Viewer でモデルを開き、`motions` の `HeadAngleCheck` で左右端と傾き、`Narration` でナレーションの動きを確認できます。音声を合わせるときは、モーションの音声欄にアクセント試聴版3の WAV を指定します。

確認時の音声は **VOICEVOX:波音リツ** です。[波音リツの音声利用規約](https://voicevox.hiroshiba.jp/product/namine_ritsu/) · [モデル素材の利用条件](../../LICENSE.md)
