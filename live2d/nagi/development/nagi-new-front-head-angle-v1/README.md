# 瀬尾凪 新規正面モデルの顔角度 XYZ v1

[編集用CMO3](nagi-new-front-head-angle-v1.cmo3) · [重なりの補足作画PSD](nagi-head-angle-overlap-layers.psd) · [Viewer用モデル](runtime/nagi-new-front-head-angle-v1.model3.json) · [設定画 v2](../nagi-setting-art-v2/) · [目・眉リグ v2](../nagi-new-front-eye-brow-v2/)

設定画 v2 の左右斜めに合わせて、向いた先へ鼻・顎を寄せ、奥側の目と耳を狭めました。前髪、後ろ髪、両耳、顔と首を個別に変形させ、顎の下や髪の裏から見える部分に後ろ髪・首・襟の補足作画を入れています。肩と胴は固定です。

| パラメータ | 変形キー | 動き |
| --- | --- | --- |
| 角度 X | −30、−15、0、15、30 | 左右に顔を振る |
| 角度 Y・Z | 各 −30、0、30 の9組 | 顔の上下と傾き |

Cubism Viewer 5.3.05で、`HeadAngleCheck` と `Narration` の2本を再生しました。左右端と斜めで前髪・耳・首の重なり、片目閉じ、半開き、視線と眉、開閉と口幅を含む口パクを確認しました。Cubism Coreでも、XYZ 端点の8組で表情と口を同時に動かし、正面で口の開閉・横幅25通りが目・眉リグ v2 と一致することを確認しています。

左右の限界付近で傾きも重ねたときには、髪と襟の境目に細い線が残る箇所があります。

Viewerでモデルを開き、`motions` の `HeadAngleCheck` で左右端と表情の組み合わせ、`Narration` でナレーションの動きを確認できます。音声を合わせるときは、モーションの音声欄にアクセント試聴版3のWAVを指定します。

確認時の音声は **VOICEVOX:波音リツ** です。[波音リツの音声利用規約](https://voicevox.hiroshiba.jp/product/namine_ritsu/) · [モデル素材の利用条件](../../LICENSE.md)
