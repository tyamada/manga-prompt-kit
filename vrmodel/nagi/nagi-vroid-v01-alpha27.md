# 瀬尾凪 VRoid版 v01-alpha27 分け目と耳まわり

[VRM 1.0](nagi-vroid-v01-alpha27.vrm) · [Blender確認シーン](nagi-vroid-v01-alpha27-review.blend) · [4方向の修正前後](nagi-vroid-v01-alpha27-comparison.png) · [原画との比較](nagi-vroid-v01-alpha27-reference.png)

[alpha26](nagi-vroid-v01-alpha26.md)のVRMを基に、眉の上で中央の毛束を広げ、左右の前髪を内側に寄せた。耳の前には頬に沿う毛束を残し、外側の髪を後方へ流した。耳や顔の形状は変更していない。

## Blenderでの確認

Blender 5.3.0とVRM Add-onで読み込み、通常表情、腕を下ろした姿勢、正投影、同じ照明で比較した。上段はalpha26の保存済みレンダー、下段は今回の撮影。正面、左右30°、横90°のカメラを保存した。

正面画像（900×920）の額中央（左上原点、x=300～599、y=290～329）で肌色に近い画素（R>165かつR>B）は6,704から3,956へ約41％減少。これは額の露出の目安であり、分け目の実寸ではない。正面で両耳の外縁が見え、斜めと横で耳の上部まで見える。原画に比べ正面の耳はやや細長く、分け目の根元に小さい隙間が残る。

保存したシーンを開き直し、4台のカメラと顔のシェイプキー59個を確認。正面と左右30°で左右の虹彩各121頂点からカメラ方向へレイを飛ばし、髪に当たった頂点は全方向とも左右各0個。横90°は目視のみ。

表情合成、歩行中の揺れ、衣装との動的な干渉、配信アプリでの表示は今回未確認。

## 再生成と出典

[生成スクリプト](build_vroid_fringe_ears.py)を同じフォルダーの既存スクリプトとともにBlenderで実行する。引数は `-- nagi-vroid-v01-alpha26.vrm nagi-vroid-v01-alpha27.vrm`。編集元は[alpha01 VROID](nagi-vroid-v01-alpha01.vroid)。VRM書き出し後に髪のみを調整した。[VRoid Studio素材の出典・利用条件](README.md)

比較図には[Live2D全身原画v3の通常表情](../../live2d/nagi/development/nagi-fullbody-new-art-v3-expression-art-v2/art/neutral.png)を拡大・トリミングして掲載。© 2026 こまいろ日和／校内くらし試作部、[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。原画は比較用で、モデルのテクスチャには使用していない。
