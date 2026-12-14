# 瀬尾凪 原画v3「説明」モーション試作 v4

[試作v3](../nagi-fullbody-new-art-v3-explain-rig-v3/)を保全し、[原画v3「説明01〜02」](../nagi-fullbody-new-art-v3/art/)の間の10コマ（0.50〜0.80秒）を修正しました。0.67〜0.73秒で掌が見えてくるときは、原画02の分かれた指の形を取り入れ、手首を基準に角度と幅を変えています。袖口は同じ手首を軸に前腕に沿わせています。

ひじ側の袖の直下には、原画02の後ろ髪の色と毛束を用いて下地を補いました。袖の後ろに続く毛束の根元を埋め、下の方に見える毛束同士の間隔を残しています。0.67〜0.73秒の3コマでは、ひじ際の同一範囲で明るい隙間に相当する画素が51〜57から各3に減りました。[隙間の計測記録](preview/raise-verification.json)

- [v3・v4の同じ画角の通し比較動画](preview/explain-before-after.mp4)
- [腕を差し出す途中の拡大比較](preview/raise-comparison.png)
- [編集用CMO3](nagi-fullbody-new-art-v3-explain-rig-v4.cmo3) · [再生用CAN3](nagi-fullbody-new-art-v3-explain-rig-v4.can3)

Cubism Coreで腕の差し出し始めから待機に戻るまでの全区間を描画し、60 fps相当の169点で手と袖口を含む右腕のコマが1枚ずつ表示されることを確認しました。原画01・02のキー姿勢を含め、修正区間以外の75コマはv3と同じ描画結果でした。[Coreの確認記録](preview/core-verification.json)

再生成は、[v3の手順](../nagi-fullbody-new-art-v3-explain-rig-v3/README.md)と同じ環境で `source/build.ps1` を実行してください。比較動画の再生成には、v3とv4の書き出し作業フォルダーを `source/preview_explain.py` に渡します。

キャラクター・素材は こまいろ日和 / Komairo Hiyori。[利用条件](../../LICENSE.md)
