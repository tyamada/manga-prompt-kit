# 瀬尾凪 VRoid版 v01-alpha29 耳の陰影と横髪

[VRM 1.0](nagi-vroid-v01-alpha29.vrm) · [Blender確認シーン](nagi-vroid-v01-alpha29-review.blend) · [4方向の比較](nagi-vroid-v01-alpha29-comparison.png) · [耳の拡大比較](nagi-vroid-v01-alpha29-ears.png) · [原画との比較](nagi-vroid-v01-alpha29-reference.png)

[alpha28](nagi-vroid-v01-alpha28.md)を基に、耳の内側に赤みのある陰影を加え、外縁に明るさを残した。胸元まで伸びる左右の毛束は耳の前を通るように整えた。前髪の根元・顔の形状・表情設定・揺れ物の設定は据え置いた。

## Blenderでの確認

Blender 5.3.0とVRM Add-onで読み込み、腕を下ろした通常表情を同じ照明・正投影で比較。上段はalpha28の保存済み画像、下段はalpha29。正面、左右30°、横90°を撮影し、保存シーンを開き直して4台のカメラと顔のシェイプキー59個を確認した。

左右30°でそれぞれ手前の耳の外側105頂点（耳のUV領域、中心から横に82 mm超）からカメラへ向けてレイを飛ばした。長い毛束に当たる点は左右とも52から0に減少。静止時の顔と長い毛束のメッシュ交差も0件。横90°では耳の内側に影が入り、外縁の明るさが残る。原画に比べ頬から肩への毛束は外側へ広がり、耳の外縁はやや角張っている。

正面・左右30°の左右の虹彩各121頂点からカメラ方向へ飛ばしたレイが髪に当たる点はすべて0。前髪の根元の確認範囲（900×920画像の左上原点、x=160～739、y=150～244）で肌色に近い画素（R>165かつR>B）は前後とも4方向すべて0。

検証は静止時のみ。まばたきや表情の組み合わせ、歩行・方向転換時の毛束と顔や衣装の接触、配信アプリでの表示は未確認。

## 再生成と出典

[生成スクリプト](build_vroid_ear_shading.py)は同じフォルダーの既存スクリプトとともにBlenderで実行する。引数は `-- nagi-vroid-v01-alpha28.vrm nagi-vroid-v01-alpha29.vrm`。編集元は[alpha01 VROID](nagi-vroid-v01-alpha01.vroid)。VRM書き出し後に変更したためVROIDは未更新。[VRoid Studio素材の出典・利用条件](README.md)

比較図の[Live2D全身原画v3の通常表情](../../live2d/nagi/development/nagi-fullbody-new-art-v3-expression-art-v2/art/neutral.png)は拡大・トリミングして掲載。© 2026 こまいろ日和／校内くらし試作部、[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。造形と色の参考に使用し、モデルに原画は貼り込んでいない。
