# 瀬尾凪 顔角度XYZ v26（横髪と肩の重なり）

[組み込み用 model3.json](runtime/nagi-angle-xyz-v26.model3.json) · [編集用 CMO3](nagi-angle-xyz-v26.cmo3) · [音声付き通し比較](nagi-v25-v26-hair-shoulder-comparison.mp4) · [髪と肩の拡大比較](nagi-v25-v26-hair-shoulder-detail.png) · [顔角度XYZ v25](../nagi-angle-xyz-v25/)

頭を傾けたとき、目より下の外側の髪と顔の両脇に下ろした毛束で、追随量が異なり肩との境目が動いて見えました。後ろ髪の上端を頭の傾きに連動させ、両脇の毛束と下地は目の横から肩にかけて滑らかに追随量を弱めました。肩より下の横髪揺れも抑えています。

Cubism Coreで角度X ±30°、角度Z ±30°と、まばたき・視線・口パク・呼吸を重ねた2,376通りを照合しました。顔・耳・首・襟元の独立パーツの頂点と、全ArtMeshの透明度・描画順はv25と一致します。ほかのパラメータを固定し角度Zを±24°にすると、肩付近の両脇の毛束の平均移動量は約7pxから約1pxになりました。全モーションはv25と同一です。

比較は左がv25、右がv26です。動画は既存の紹介ショート用モーション `ShortExpressions`、同じ画角・音声での約13秒の通し試写です。拡大画像は上から0.60、2.10、9.45、9.65、10.35秒です。強く傾けた姿勢では肩付近に細い境界が見える箇所があります。

音声クレジットは **VOICEVOX:波音リツ** です。[音声合成クエリ](narration-v2-accent-preview-3-query.json) · [VOICEVOX](https://voicevox.hiroshiba.jp/product/namine_ritsu/) · [波音リツの利用規約](https://www.canon-voice.com/terms/) · [モデル素材と動画の利用条件](../../LICENSE.md)
