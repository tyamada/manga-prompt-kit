# 瀬尾凪 顔角度XYZ v13

[ショート用 model3.json](runtime/nagi-angle-xyz-v13.model3.json) · [編集用CMO3](nagi-angle-xyz-v13.cmo3) · [顔角度XYZ v12](../nagi-angle-xyz-v12/)

v12で半目や閉眼にすると閉じ目パーツの肌色が前髪の毛先を覆う問題を修正しました。閉じ目の肌色をまぶたの線の周囲に絞り、顔側に肌の下地を補いました。前髪とこめかみの毛束を、閉じ目と虹彩より手前に配置しています。

左右独立の目の開閉に合わせて白目の開口を変形させ、虹彩を白目でクリッピングしています。閉眼ではその側の白目の面積をゼロにし、開眼用の目も非表示になります。

| 角度 X | v12とv13の比較 |
| --- | --- |
| 0 | [正面](blink-v12-v13-front.png) |
| −30 | [斜め −30](blink-v12-v13-angle-minus30.png) |
| ＋30 | [斜め ＋30](blink-v12-v13-angle-plus30.png) |

比較画像はCubism Coreで同じ角度・目の開きから描画しています。各画像に左右の目の開眼・半目・閉眼の9通りを並べました。Cubism Viewer 5.3.05でランタイムを開き、既存の `AngleNarration` を通し再生しました。大きく顔を振ったときのこめかみや耳の境界は、比較画像でも見られます。

紹介ショートに組み込む際は `runtime/` フォルダー一式を同じ相対配置で使い、`nagi-angle-xyz-v13.model3.json` を読み込んでください。音声を使う場合は、同梱の [合成クエリ](narration-v2-accent-preview-3-query.json) から **VOICEVOX:波音リツ** で合成してください。[波音リツの利用規約](https://www.canon-voice.com/terms/) · [モデル素材の利用条件](../../LICENSE.md)
