# 瀬尾凪 顔角度XYZ v18

[組み込み用 model3.json](runtime/nagi-angle-xyz-v18.model3.json) · [編集用 CMO3](nagi-angle-xyz-v18.cmo3) · [比較画像](nagi-v17-v18-endpoint-comparison.png) · [音声付き比較動画](nagi-v17-v18-endpoint-comparison.mp4) · [顔角度XYZ v17](../nagi-angle-xyz-v17/)

顔角度Xの左右端で、頭側と胴体側の髪をつなぎ直し、外縁の重なりをなじませました。首の上端は顎に追従させ、襟に近づくほど変形を弱めています。顎脇に残っていた肌色の縁は、胴体の描画順と、左右端で効く顎下地で調整しました。

Cubism Coreで角度X −30°・−18°・−8°・0°・＋8°・＋18°・＋30°に、左右それぞれの開眼・半目・閉眼、左右の視線、呼吸の山と谷、口の開閉を重ねた504通りを照合しました。口パク、虹彩の位置とクリッピング、前髪とまぶたの描画順、胸元とリボンの呼吸の応答を確認しました。＋30°の強い傾きで拡大すると、顎の脇には細い肌色の縁が一部残ります。

比較画像は各組の左が v17、右が v18 です。上2行が角度X −30°、下2行が＋30°です。比較動画は左が v17、右が v18 で、約2.7〜4.8秒と8.0〜10.8秒が左右端です。画角、目・口・呼吸のモーション、音声は同じです。

ランタイムには既存モーションに加え、比較動画と同じ左右端確認用の EndpointCheck を収録しました。組み込む際は runtime フォルダー一式を移してください。

音声クレジットは **VOICEVOX:波音リツ** です。[音声合成クエリ](narration-v2-accent-preview-3-query.json) · [VOICEVOX](https://voicevox.hiroshiba.jp/product/namine_ritsu/) · [波音リツの利用規約](https://www.canon-voice.com/terms/) · [モデル素材と動画の利用条件](../../LICENSE.md)
