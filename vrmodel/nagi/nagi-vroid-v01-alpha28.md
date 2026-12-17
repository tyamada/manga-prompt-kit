# 瀬尾凪 VRoid版 v01-alpha28 前髪の根元と耳

[VRM 1.0](nagi-vroid-v01-alpha28.vrm) · [Blender確認シーン](nagi-vroid-v01-alpha28-review.blend) · [4方向比較](nagi-vroid-v01-alpha28-comparison.png) · [正面原画との比較](nagi-vroid-v01-alpha28-reference.png)

[alpha27](nagi-vroid-v01-alpha27.md)を基に、目に近い毛先は残し、前髪の根元で隣り合う毛束を重ねた。耳の下側を短くし、耳の外縁を内側へ寄せて耳まわりの髪との間隔を調整。耳の変形に合わせて顔の表情差分も再計算した。

## Blenderでの確認

Blender 5.3.0とVRM Add-onを使用。上段はalpha27の保存済み画像、下段は同じ照明・正投影・腕を下ろした通常表情で撮影したalpha28。正面、左右30°、横90°の4方向で比較した。

根元の隙間を目視し、900×920の元画像で左上原点のx=160～739、y=150～244にある肌色に近い画素（R>165かつR>B）を集計した。比較図の左から順に323、545、2、0画素だったものが、修正後は4方向とも0画素になった。

正面の耳の外側（x=170～228、671～729、y=370～555）で同じ条件の画素がある上下端の幅は、画面左130、右129画素から左右とも68画素に縮まった。これは髪の間から見える範囲の目安で、耳自体の実寸ではない。原画より正面の耳内部の陰影が淡く、斜めでは耳の一部に長い毛束が重なる。

保存したシーンを開き直し、カメラ4台と顔のシェイプキー59個を確認。左右の虹彩各121頂点から正面と左右30°のカメラ方向へレイを飛ばした。髪に当たった頂点は各方向とも左右0個。横顔は目視比較。表情の組み合わせ、髪の揺れや歩行時の干渉、配信アプリでの表示は未確認。

## 再生成と出典

[生成スクリプト](build_vroid_roots_pinna.py)は同じフォルダーの既存スクリプトとともにBlenderで実行する。引数は `-- nagi-vroid-v01-alpha27.vrm nagi-vroid-v01-alpha28.vrm`。編集元は[alpha01 VROID](nagi-vroid-v01-alpha01.vroid)。VRM書き出し後の変更で、VROIDは未更新。[VRoid Studio素材の出典・利用条件](README.md)

正面の比較図は[Live2D全身原画v3の通常表情](../../live2d/nagi/development/nagi-fullbody-new-art-v3-expression-art-v2/art/neutral.png)を拡大・トリミングして掲載。© 2026 こまいろ日和／校内くらし試作部、[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。原画は造形の参照と比較のみに使用。
