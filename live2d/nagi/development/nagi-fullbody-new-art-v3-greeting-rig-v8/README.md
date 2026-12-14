# 瀬尾凪 原画v3「あいさつ」回転リグ v8

[原画「あいさつ03」](../nagi-fullbody-new-art-v3/art/wave-03.png)に合わせて、袖口の胴体側の斜めの張り出しを抑え、反対側の縁と手首を囲む上端を整えました。袖口と前腕袖に共通の補正を入れ、v7で作った付け根の丸みを保っています。ひじと手首の回転軸、モーション値はv7と同じです。

- [原画とv7・v8の袖口の重ね合わせ（1.00秒・1.07秒）](preview/greeting03-cuff-side-overlay.png)
- [v7とv8の同じ画角による通し再生](preview/v7-v8-comparison.mp4)
- [編集用CMO3](nagi-fullbody-new-art-v3-greeting-rig-v8.cmo3) · [確認用CAN3](nagi-fullbody-new-art-v3-greeting-rig-v8.can3)

1.00秒と1.07秒の袖口レイヤーのシルエットの重なりは71.70%から82.50%になりました。付け根の縫い目は、v7から平均0.08 pxの移動です。原画との差は平均0.85 pxで、両側の付け根には小さな輪郭差が残ります。輪郭は不透明度50%を境界とし、縫い目は原画座標の13列で暗い線の位置を比較しました。[計測記録](preview/outline-verification.json)

Cubism Coreで腕の上げ始めから待機に戻るまで描画し、袖口と手のつながりを確認しました。60 fpsの全163点で、ひじと手首に固定したメッシュの頂点、およびモーション値がv7と一致しています。CAN3は同じフォルダーのCMO3と再読込できることを確認しました。[描画記録](preview/core-verification.json)

`source/build.ps1` で再生成できます。依存関係は[v7の手順](../nagi-fullbody-new-art-v3-greeting-rig-v7/README.md)と同じです。`source/compare.py` にv7とv8の `greeting-full.rgb` と出力先を渡すと比較動画を再生成できます。

キャラクター・素材は こまいろ日和 / Komairo Hiyori。[利用条件](../../LICENSE.md)
