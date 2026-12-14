# 瀬尾凪 原画v3「説明」モーション試作 v8

[試作v7](../nagi-fullbody-new-art-v3-explain-rig-v7/)を残し、[待機原画と「説明01」](../nagi-fullbody-new-art-v3/art/)の間を調整しました。0.33秒前後でひじ上の縦じわと横じわが交差して見えていたため、待機時の縦じわを先に薄め、腕を曲げたときの横じわをあとから出しています。調整範囲はひじ上の布の陰影で、肩と髪の外縁はv7の補間を使っています。

- [v7・v8の同じ画角による通し比較動画](preview/explain-before-after.mp4)
- [0.33秒前後のひじ上のしわの拡大比較](preview/elbow-fold-comparison.png)
- [編集用CMO3](nagi-fullbody-new-art-v3-explain-rig-v8.cmo3) · [再生用CAN3](nagi-fullbody-new-art-v3-explain-rig-v8.can3)

Cubism Coreで差し出し始めから待機に戻るまでを描画し、60 fps相当の169点で、手と袖口を含む右腕のコマが1枚ずつ表示されることを確認しました。手と袖口の描画は全85コマでv7と同じです。待機と「説明01」のキー姿勢を含む修正区間外の76コマもv7と一致しました。[Coreの確認記録](preview/core-verification.json) · [フレーム比較記録](preview/frame-comparison.json)

再生成は、[v7の手順](../nagi-fullbody-new-art-v3-explain-rig-v7/README.md)と同じ環境で `source/build.ps1` を実行してください。比較動画の再生成には、v7とv8の書き出し作業フォルダーを `source/preview_explain.py` に渡します。

キャラクター・素材は こまいろ日和 / Komairo Hiyori。[利用条件](../../LICENSE.md)
