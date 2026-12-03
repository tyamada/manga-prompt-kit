# 瀬尾凪 顔角度XYZ v28（画面左の髪の外縁）

[組み込み用 model3.json](runtime/nagi-angle-xyz-v28.model3.json) · [編集用 CMO3](nagi-angle-xyz-v28.cmo3) · [音声付き通し比較](nagi-v27-v28-left-hair-contour-comparison.mp4) · [左髪の拡大比較](nagi-v27-v28-left-hair-contour-detail.png) · [顔角度XYZ v27](../nagi-angle-xyz-v27/)

紹介ショート用モーションの冒頭約2秒で、画面左の後ろ髪の上端が目の高さで頭側の髪より外に張り出していました。顔角度Xに応じて後ろ髪の上端を頭側の輪郭に合わせ、下に向かって補正量を滑らかに弱めました。

Cubism Coreで角度XとZの左右端、まばたき、視線、口パク、呼吸を組み合わせた2,376通りを照合しました。後ろ髪を含むArtMeshの該当範囲で頂点を調整しました。首・目・口・肩の補足ArtMeshの変形と、全ArtMeshの不透明度や描画順はv27と一致します。テクスチャと全モーションもv27と同一です。

比較は左がv27、右がv28です。同じ画角・音声と既存の紹介ショート用モーション `ShortExpressions` で約13秒の動画を作りました。冒頭2秒を60fpsで確認し、目の高さにある外縁の隣接画素行の最大段差は3pxから1pxに減りました。拡大画像は左上から0、0.30、0.60、0.95、1.40、1.90秒です。

音声クレジットは **VOICEVOX:波音リツ** です。[音声合成クエリ](narration-v2-accent-preview-3-query.json) · [VOICEVOX](https://voicevox.hiroshiba.jp/product/namine_ritsu/) · [波音リツの利用規約](https://www.canon-voice.com/terms/) · [モデル素材と動画の利用条件](../../LICENSE.md)
