# 瀬尾凪 原画v3「説明」モーション試作 v2

[試作v1](../nagi-fullbody-new-art-v3-explain-rig-v1/)を残し、[原画v3の「説明02〜03」](../nagi-fullbody-new-art-v3/art/)の間にある10コマ（0.87〜1.17秒）を修正しました。親指、各指の先端、指の間、手首を原画同士で対応づけ、手を返す途中も一つの輪郭になるように形を補間しました。手の外周は一本に整え、掌のしわも対応位置を合わせてから補間しています。袖は、ひじの折れと袖口の位置を基準に陰影の位置を揃えました。

- [差し出しから待機に戻るまでの修正前後動画](preview/explain-before-after.mp4)
- [手のひらを返す区間の拡大比較](preview/palm-turn-comparison.png)
- [編集用CMO3](nagi-fullbody-new-art-v3-explain-rig-v2.cmo3) · [再生用CAN3](nagi-fullbody-new-art-v3-explain-rig-v2.can3)

Cubism Coreで2.80秒の全区間を描画し、60 fps相当の169点で、手と袖口を含む腕のコマが常に1枚だけ表示されることを確認しました。キー姿勢の説明02・03を含む残り75コマはv1と同じ描画結果です。手を返す中間では、指先の重なりや袖の細いしわに補間による形の差が残っています。[Coreの確認記録](preview/core-verification.json)

再生成は、[v1の手順](../nagi-fullbody-new-art-v3-explain-rig-v1/README.md)と同じ環境で `source/build.ps1` を実行してください。比較動画の再生成には、v1とv2の書き出し作業フォルダーを `source/preview_explain.py` に渡します。

キャラクター・素材は こまいろ日和 / Komairo Hiyori。[利用条件](../../LICENSE.md)
