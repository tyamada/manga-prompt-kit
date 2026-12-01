# 瀬尾凪 顔角度XYZ v14

[紹介ショート用 model3.json](runtime/nagi-angle-xyz-v14.model3.json) · [編集用CMO3](nagi-angle-xyz-v14.cmo3) · [v13との比較画像](temple-v13-v14-comparison.png) · [顔角度XYZ v13](../nagi-angle-xyz-v13/)

紹介ショート v02 の約8.13秒で見えていた画面右の横髪と耳の上の境目を調整しました。補足の毛束を元の横髪の後ろに回し、角度Xの＋5、＋11、＋18で端の変形と不透明度を設定しました。画面右の耳の下地は、髪の切り替わりから見えていた上端だけをぼかして絞りました。

Cubism Viewer 5.3.05 で `TempleOverlapCheck` を通し再生し、角度X 0、＋5、＋11、−30、＋30と正面に戻る動きを確認しました。角度X ＋10.7、Y ＋3、Z ＋4は約8.13秒を参考に設定した確認用の姿勢です。その姿勢で開眼・半目・閉眼を確認しました。最大角度では、v13にもあった横髪全体の段差が一部残ります。

紹介ショートで使う際は `runtime/` を一式で移してください。既存の `AngleNarration` を同梱しています。音声が必要な場合は[合成クエリ](narration-v2-accent-preview-3-query.json)をVOICEVOX:波音リツで合成してください。[波音リツの利用規約](https://www.canon-voice.com/terms/) · [モデル素材の利用条件](../../LICENSE.md)
