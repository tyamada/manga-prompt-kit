# 瀬尾凪 顔角度XYZ v23（耳の位置を固定）

[組み込み用 model3.json](runtime/nagi-angle-xyz-v23.model3.json) · [編集用CMO3](nagi-angle-xyz-v23.cmo3) · [耳の拡大比較](nagi-v22-v23-ears-detail.png) · [姿勢の比較画像](nagi-v22-v23-ears-comparison.png) · [音声付き比較動画](nagi-v22-v23-ears-comparison.mp4) · [顔角度XYZ v22](../nagi-angle-xyz-v22/)

耳とその下地を頭に対して固定し、左右それぞれの横髪の縁が奥側の耳にかかるようにしました。横髪の根元の色を使った補足毛束を耳より前、既存の横髪より奥に置き、正面から横を向くにつれて覆う範囲が広がるよう、中間角度のキーを調整しています。左右端では耳の端が細く見える姿勢があります。

Cubism Coreで角度X −30°〜＋30°を6°刻みで描画し、耳を覆う毛束の表示・非表示を照合しました。傾き、まばたき、視線、口パク、呼吸を重ねた2,376通りで耳の頂点が固定位置の基準版v21と一致し、耳の不透明度が一定であることを確認しました。正面の比較フレームはv22と画素単位で一致します。顔の幅、頭頂側の髪、目・口の動きと全モーションを保持しています。

比較は左がv22、右がv23です。動画では同じ音声・モーション・画角を使い、約2.7〜4.8秒と8.0〜10.8秒で左右の違いを確認できます。

音声クレジットは **VOICEVOX:波音リツ** です。[音声合成クエリ](narration-v2-accent-preview-3-query.json) · [VOICEVOX](https://voicevox.hiroshiba.jp/product/namine_ritsu/) · [波音リツの利用規約](https://www.canon-voice.com/terms/) · [モデル素材と動画の利用条件](../../LICENSE.md)
