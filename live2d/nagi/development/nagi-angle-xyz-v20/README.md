# 瀬尾凪 顔角度XYZ v20（頭の独立回転の試作）

[組み込み用 model3.json](runtime/nagi-angle-xyz-v20.model3.json) · [編集用 CMO3](nagi-angle-xyz-v20.cmo3) · [音声付き比較動画](nagi-v19-v20-head-comparison.mp4) · [姿勢の比較画像](nagi-v19-v20-head-comparison.png) · [顎と首の拡大比較](nagi-v19-v20-head-detail.png) · [顔角度XYZ v19](../nagi-angle-xyz-v19/)

首の付け根を基準に、顎・頬・前髪を含む頭が胴体から独立して動くように調整しました。左右を向くときは顎の平行移動を抑え、左右の顔の幅に差を付けて回り込みを表現しました。傾きは襟より上を支点とし、角度Zの入力±30°で頭全体が約±5°回ります。

同じ画角で顔角度Xを0°から±30°に変えたとき、顎付近の同一頂点の横移動は最大17.32pxから4.82pxに減りました。首の上端の追従は最大3.58pxで、襟元は顔角度Xに追従しません。呼吸は胸元で最大3.32px、リボンで最大2.93px残しています。Cubism Coreで顔角度・傾き・まばたき・視線・開口・呼吸を重ねた1,080通りで、描画順、マスク、ArtMeshの不透明度を照合しました。既存のモーションとテクスチャはv19とバイト単位で一致します。

比較は左がv19、右がv20です。動画は同じ音声・モーション・画角で、約2.7〜4.8秒と8.0〜10.8秒が左右端です。＋30°に傾きを重ねた一部の姿勢で、顎の下と後ろ髪が接する首の脇に小さな段差が残ります。

音声クレジットは **VOICEVOX:波音リツ** です。[音声合成クエリ](narration-v2-accent-preview-3-query.json) · [VOICEVOX](https://voicevox.hiroshiba.jp/product/namine_ritsu/) · [波音リツの利用規約](https://www.canon-voice.com/terms/) · [モデル素材と動画の利用条件](../../LICENSE.md)
