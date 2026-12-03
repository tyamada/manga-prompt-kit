# 瀬尾凪 顔角度XYZ v27（髪と肩の境目）

[組み込み用 model3.json](runtime/nagi-angle-xyz-v27.model3.json) · [編集用 CMO3](nagi-angle-xyz-v27.cmo3) · [音声付き通し比較](nagi-v26-v27-shoulder-seam-comparison.mp4) · [髪と肩の拡大比較](nagi-v26-v27-shoulder-seam-detail.png) · [顔角度XYZ v26](../nagi-angle-xyz-v26/)

深く傾けたとき、肩の絵の切れ目から裏側の絵が見え、髪と肩の境界に細い線が出ていました。左右の肩の絵を手前の毛束の下まで延ばし、肩の輪郭と後ろ髪がつながるように整えました。補足パーツは胴体側の変形に合わせています。

Cubism Coreで角度XとZの左右端、まばたき、視線、口パク、呼吸を組み合わせた2,376通りを照合しました。既存ArtMeshの位置・不透明度・描画順・クリッピングはv26と一致します。全モーションもv26と同一です。

比較は左がv26、右がv27です。既存の紹介ショート用モーション `ShortExpressions` を、v26の試写と同じ画角・音声で約13秒再生しました。拡大画像は上から0、0.60、2.10、9.45、9.65、10.35秒です。

## 紹介ショート用モーションの通し試写

[波音リツの音声付き通し試写](nagi-v27-short-expressions-preview.mp4)は、v27の `ShortExpressions` をCubism Coreで60fpsの固定画角に描画した約13秒の動画です。比較動画のv27側と同じ固定画角・音声です。約0.6秒と2.1秒の左右端と、約9.65〜10.35秒の強い傾きで、顎と首、髪と肩のつながりを確認できます。

音声クレジットは **VOICEVOX:波音リツ** です。[音声合成クエリ](narration-v2-accent-preview-3-query.json) · [VOICEVOX](https://voicevox.hiroshiba.jp/product/namine_ritsu/) · [波音リツの利用規約](https://www.canon-voice.com/terms/) · [モデル素材と動画の利用条件](../../LICENSE.md)
