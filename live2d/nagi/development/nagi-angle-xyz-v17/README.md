# 瀬尾凪 顔角度XYZ v17

[組み込み用 model3.json](runtime/nagi-angle-xyz-v17.model3.json) · [編集用 CMO3](nagi-angle-xyz-v17.cmo3) · [同じ画角と音声での比較試写](nagi-v16-v17-short-comparison.mp4) · [基準の v16](../nagi-angle-xyz-v16/)

紹介ショートに使う「少し考える」「静かに驚く」「安心して笑う」を追加しました。眉の変形は前髪との境界を避け、首・肩・胸元の傾きは襟と袖につながるように弱めています。

| パラメータ | 既定値 | ショートでの推奨範囲 | キー範囲 |
| --- | --- | --- | --- |
| ParamBrowLY / ParamBrowRY | 0 | −0.4〜＋0.6 | −1〜＋1 |
| ParamEyeLSmile / ParamEyeRSmile | 0 | 0〜0.7 | 0〜1 |
| ParamMouthSmile | 0 | 0〜0.65 | 0〜1 |
| ParamBodyAngleZ | 0 | −5〜＋5 | −10〜＋10 |
| ParamHairFront | 0 | −0.35〜＋0.35 | −1〜＋1 |
| ParamHairSide | 0 | −0.6〜＋0.6 | −1〜＋1 |

ShortExpressions は v16 の顔角度、視線、まばたき、口形、呼吸のカーブに表情と傾きを重ねた約13秒のモーションです。髪の遅れはモーションのキーで付け、前髪は約0.10秒、横髪は約0.17秒遅らせています。AngleNarration、BreathLoop、TempleOverlapCheck は v16 と同じです。閉口の微笑みは ParamMouthSmile で調整でき、発話の開口とともに弱くなります。組み込む際は runtime フォルダーごと移してください。

Cubism Coreで顔角度Xが −8°・0°・＋8°、左右それぞれの開眼・半目・閉眼、視線左右、呼吸0・1、発話の開口0・0.62の216通りを確認しました。視線と顔角度を固定したときの虹彩・瞳孔の頂点、閉眼時に白目と虹彩を隠すマスク、まぶたと髪の描画順、v16からのこめかみ補足パーツ、発話用3メッシュの頂点と不透明度を照合しました。固定画角の比較試写では首と襟、肩と胸元、前髪の境界も確認しました。左右の最大可動端での全パラメータ組み合わせ、実際のショート編集プロジェクトへの差し替え、リアルタイムのトラッキングは未検証です。

比較試写は左が v16、右が v17 です。音声は両方で共通のナレーション v2・アクセント試聴版3です。音声クレジットは **VOICEVOX:波音リツ** です。[合成クエリ](narration-v2-accent-preview-3-query.json) · [VOICEVOX](https://voicevox.hiroshiba.jp/product/namine_ritsu/) · [波音リツの利用規約](https://www.canon-voice.com/terms/) · [モデル素材と動画の利用条件](../../LICENSE.md)
