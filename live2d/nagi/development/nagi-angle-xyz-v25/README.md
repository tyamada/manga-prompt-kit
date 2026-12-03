# 瀬尾凪 顔角度XYZ v25（首の横ずれ修正）

[組み込み用 model3.json](runtime/nagi-angle-xyz-v25.model3.json) · [編集用CMO3](nagi-angle-xyz-v25.cmo3) · [顎と首の拡大比較](nagi-v24-v25-neck-detail.png) · [姿勢の比較画像](nagi-v24-v25-neck-comparison.png) · [音声付き比較動画](nagi-v24-v25-neck-comparison.mp4) · [顔角度XYZ v24](../nagi-angle-xyz-v24/)

顎の向きに合わせて横へ動いていた首の下地を、襟と同じ胴体側に固定しました。顎に付いて動いていた下地の影を薄くし、襟側の首の影でつなぎました。首の下地と影は、胴体を傾けたときに襟と一緒に動きます。

Cubism Coreで正面から左右±30°まで確認しました。胴体を同じ位置に保ったとき、顔を振っても首の下地と影の横移動はゼロでした。傾き、まばたき、視線、口パク、呼吸を重ねた2,376通りを照合し、首の下地以外の既存ArtMeshの頂点、不透明度、描画順がv24と一致することを確認しました。全モーションはv24と同一です。

比較は左がv24、右がv25です。動画は同じ画角・モーション・音声を使っています。約2.7〜4.8秒と8.0〜10.8秒で、顔を振ったときの顎の下から襟にかけてのつながりを確認できます。動画はCubism Coreで書き出しました。

## 紹介ショート用モーションの通し試写

[波音リツの音声付き通し試写](nagi-v25-short-expressions-preview.mp4)は、v25の `ShortExpressions` をCubism Coreで60fpsの固定画角に描画した約13秒の動画です。約0.6秒と2.1秒の左右端、約9.65〜10.35秒の強い傾きで、顎と首から襟までのつながりを確認しました。

音声クレジットは **VOICEVOX:波音リツ** です。[音声合成クエリ](narration-v2-accent-preview-3-query.json) · [VOICEVOX](https://voicevox.hiroshiba.jp/product/namine_ritsu/) · [波音リツの利用規約](https://www.canon-voice.com/terms/) · [モデル素材と動画の利用条件](../../LICENSE.md)
