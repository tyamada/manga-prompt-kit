# 瀬尾凪 VRoid版 v01-alpha26 前髪と顔の調整

[VRM 1.0](nagi-vroid-v01-alpha26.vrm) · [Blender確認シーン](nagi-vroid-v01-alpha26-review.blend) · [4方向の修正前後](nagi-vroid-v01-alpha26-comparison.png) · [原画との比較](nagi-vroid-v01-alpha26-reference.png)

[alpha22](nagi-vroid-v01-alpha22.md)のVRMを基に、Live2D全身原画v3の[通常表情](../../live2d/nagi/development/nagi-fullbody-new-art-v3-expression-art-v2/art/neutral.png)と[顔向き差分](../../live2d/nagi/development/nagi-fullbody-new-art-v3-expression-art-v2/art/)を参照した。前髪は向かって右目に重なっていた束をこめかみへ流し、中央の毛先を両目の間にまとめた。下頬の横幅を局所的に絞り、顎先をわずかに上げた。虹彩の横幅を約11％狭めて青紫の色調に寄せ、眉を細くして緩い弧に整えた。顔の変形に合わせて表情の頂点差分を再計算した。

## Blenderでの確認

Blender 5.3.0とVRM Add-onで修正前後のVRMをそれぞれ読み込み、腕を下ろした通常表情を同じ照明・正投影で撮影した。正面、左右30°、横90°のカメラを保存した。正面と左右30°で左右の瞳の中心が見え、横からは額と毛先の間隔を確認できる。原画より前髪の分かれ目が広く、耳の見える範囲も小さい。眼球の質感と肌の陰影には3Dの描画による差がある。

保存したシーンを開き直し、顔のシェイプキー59個と4台のカメラを確認した。正面と左右30°の3方向で、左右の虹彩メッシュ各121頂点からカメラ方向にレイを飛ばし、髪のメッシュに当たった頂点は各方向とも0個だった。検証対象は通常表情の静止画。表情の組み合わせ、歩行・方向転換時の髪の揺れ、配信アプリでの表示は今回の確認範囲外。

## 再生成と出典

同じフォルダーにある [生成スクリプト](build_vroid_face_refinement.py) をBlenderで実行する。引数は `-- nagi-vroid-v01-alpha22.vrm nagi-vroid-v01-alpha26.vrm`。編集元は [alpha01 VROID](nagi-vroid-v01-alpha01.vroid)。今回の調整はVRM書き出し後に適用した。モデルの素体と素材はVRoid Studio付属品。[モデルの出典・利用条件](README.md)

比較図の原画は © 2026 こまいろ日和／校内くらし試作部。[Live2D制作資料](../../live2d/nagi/)より通常表情を比較用に拡大・トリミングして掲載。[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
