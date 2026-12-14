# 瀬尾凪 原画v3「説明」モーション試作 v5

[試作v4](../nagi-fullbody-new-art-v3-explain-rig-v4/)を残し、[原画v3「説明03〜04」](../nagi-fullbody-new-art-v3/art/)の間の12コマ（1.70〜2.07秒）を修正しました。1.87秒前後では、原画04の指の輪郭を手首に合わせて回しながら下ろし、袖口は前腕に合わせて別に形を補間しました。袖口の内側の線を整え、手と合わせて右腕の一枚のコマにしています。

ひじ下の細い隙間には、原画03・04の後ろ髪から取った色と毛束で下地を補いました。袖のすぐ下で毛束の根元をつなぎ、下方の毛束の間隔を残しています。1.83〜1.90秒の3コマでは、ひじ下の計測範囲で明るい隙間に相当する画素が43〜99から各0に減りました。[ひじ下の隙間の計測記録](preview/return-verification.json)

- [v4・v5の同じ画角の通し比較動画](preview/explain-before-after.mp4)
- [戻し始めの指先・袖口・ひじ下の拡大比較](preview/return-comparison.png)
- [編集用CMO3](nagi-fullbody-new-art-v3-explain-rig-v5.cmo3) · [再生用CAN3](nagi-fullbody-new-art-v3-explain-rig-v5.can3)

Cubism Coreで腕の差し出し始めから待機に戻るまでの全区間を描画しました。60 fps相当の169点で手と袖口を含む右腕のコマが1枚ずつ表示されました。原画03・04のキー姿勢を含む残り73コマはv4と同じ描画結果です。[Coreの確認記録](preview/core-verification.json)

再生成は、[v4の手順](../nagi-fullbody-new-art-v3-explain-rig-v4/README.md)と同じ環境で `source/build.ps1` を実行してください。比較動画の再生成には、v4とv5の書き出し作業フォルダーを `source/preview_explain.py` に渡します。

キャラクター・素材は こまいろ日和 / Komairo Hiyori。[利用条件](../../LICENSE.md)
