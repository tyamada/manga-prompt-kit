# 瀬尾凪 全身立ち絵のパーツ切り出し v1

凪の[全身立ち絵](../nagi-angle-xyz-v56/)を使った、新しいリグの作画素材です。元絵の位置を維持し、1024×1536 pxの透明キャンバスで切り出しました。右・左はキャラクターから見た向きです。

| 元絵 | 編集用PSD | 切り出した箇所 |
| --- | --- | --- |
| 待機姿勢（あいさつ 0.00秒） | [全身の22レイヤー](nagi-neutral-cutouts-v1.psd) | 頭と前髪、首、前に垂れる左右の髪、シャツ、リボン、スカート、後ろ髪と残りの作画、左右それぞれの上腕袖・前腕袖・袖口・手・太もも・すねと靴下・靴 |
| あいさつ 0.50秒 | [腕を上げる途中](nagi-wave-mid-cutouts-v1.psd) | 右上腕袖・前腕袖・袖口・手 |
| あいさつ 0.80秒 | [腕を上げた姿勢](nagi-wave-high-cutouts-v1.psd) | 右上腕袖・前腕袖・袖口・手 |
| 説明 0.90秒 | [手のひらを上に向けた姿勢](nagi-present-palm-up-cutouts-v1.psd) | 右上腕袖・前腕袖・袖口・手。親指側の輪郭と袖口を同じ絵から採取 |

[各レイヤーの透明PNG一式](nagi-fullbody-cutouts-v1-png.zip) · [切り出し比較画像](nagi-fullbody-cutouts-preview.jpg) · [出典・回転軸の候補座標](source-and-pivots.json)

上腕袖と前腕袖には、ひじ付近で重なる範囲を取りました。袖口と手は別レイヤーです。切り出しの断面や各姿勢の重なりを確認しました。袖や髪の縁には取り切れていない細い線があり、元絵で隠れていた肩の内側、ひじの奥、袖口の下の手首、髪の下の胴体は描き足しが必要です。後ろ髪のレイヤーには、切り出し対象の外に残った元絵の画素も含まれます。

次の工程では下地を描き足した上で、胴体から肩、ひじ、手首の順に回転デフォーマをつなぎます。ひじの曲げに合わせた袖のワープ、手のひらを返す中間の絵、動き出しと戻りのキーもこの工程で設定します。v1は素材段階で、Cubism Editorへの読み込みとVTube Studioでの動作は未確認です。[Live2D公式の素材分け](https://docs.live2d.com/cubism-editor-manual/divide-the-material/) · [親子関係](https://docs.live2d.com/cubism-editor-manual/combintion-of-parent-child-relation/) · [体の動き付け](https://docs.live2d.com/cubism-editor-tutorials/deformer/) · [グラフエディタ](https://docs.live2d.com/cubism-editor-manual/grapheditor/)

瀬尾凪／こまいろ日和。既存設定を参照した生成イラストの切り出しと背景の除去を行いました。[利用条件](../../LICENSE.md)
