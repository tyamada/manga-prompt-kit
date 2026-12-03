# 瀬尾凪 顔角度XYZ v21（横向きの幅調整）

[組み込み用 model3.json](runtime/nagi-angle-xyz-v21.model3.json) · [編集用CMO3](nagi-angle-xyz-v21.cmo3) · [音声付き比較動画](nagi-v20-v21-width-comparison.mp4) · [姿勢の比較画像](nagi-v20-v21-width-comparison.png) · [顔と髪の拡大比較](nagi-v20-v21-width-detail.png) · [顔角度XYZ v20](../nagi-angle-xyz-v20/)

横を向いたときに顔全体と髪の幅を狭めていた変形を外し、元の向きに応じた左右差を使いました。顎から上の独立した回転、横滑りを抑える補正、襟元を安定させた小さな呼吸を引き継いでいます。

Cubism Coreで他の角度を0に固定し、角度X ±30°のArtMeshの水平幅を計測しました。顔はv20の169〜171pxからv21の181〜182pxに、頭頂側の髪は281pxから301pxに戻りました。v21の正面は顔179px・髪300pxです。顎付近の横移動はv21で最大5.62px、首の追従は最大3.58pxです。まばたき・視線・開口・呼吸・顔角度を重ねた1,080通りで描画順、マスク、ArtMeshの不透明度を照合しました。全モーションとテクスチャはv20とバイト単位で一致します。

比較は左がv20、右がv21です。動画は同じ音声・モーション・画角で、約2.7〜4.8秒と8.0〜10.8秒が左右端です。＋30°に強い傾きを重ねた一部の姿勢では、首脇の小さな段差が残ります。

音声クレジットは **VOICEVOX:波音リツ** です。[音声合成クエリ](narration-v2-accent-preview-3-query.json) · [VOICEVOX](https://voicevox.hiroshiba.jp/product/namine_ritsu/) · [波音リツの利用規約](https://www.canon-voice.com/terms/) · [モデル素材と動画の利用条件](../../LICENSE.md)
