# 瀬尾凪 顔角度XYZ v24（横髪の継ぎ目調整）

[組み込み用 model3.json](runtime/nagi-angle-xyz-v24.model3.json) · [編集用CMO3](nagi-angle-xyz-v24.cmo3) · [横髪の拡大比較](nagi-v23-v24-hair-seam-detail.png) · [姿勢の比較画像](nagi-v23-v24-hair-seam-comparison.png) · [音声付き比較動画](nagi-v23-v24-hair-seam-comparison.mp4) · [顔角度XYZ v23](../nagi-angle-xyz-v23/)

耳を覆う補足毛束の色を周囲の横髪に合わせ、上下の端と既存の毛束に接する縁をなだらかにしました。元の横髪の切り口に含まれていた肌色は周囲の髪色になじませました。耳の位置と不透明度を固定したv23の動きを引き継いでいます。

Cubism Coreで角度X −30°〜＋30°を6°刻みで比較しました。横髪の明暗の段差は左右の中間角度で弱まり、左右端で耳を覆う範囲を保つことを確認しました。傾き、まばたき、視線、口パク、呼吸を重ねた2,376通りを照合し、耳の頂点・不透明度・描画順と、顔・首・目・口の変形はv23と一致しました。全モーションはv23とバイト単位で一致します。

比較は左がv23、右がv24です。動画は同じ画角・モーション・音声で、約2.7〜4.8秒と8.0〜10.8秒で左右の違いを確認できます。

音声クレジットは **VOICEVOX:波音リツ** です。[音声合成クエリ](narration-v2-accent-preview-3-query.json) · [VOICEVOX](https://voicevox.hiroshiba.jp/product/namine_ritsu/) · [波音リツの利用規約](https://www.canon-voice.com/terms/) · [モデル素材と動画の利用条件](../../LICENSE.md)
