# 瀬尾凪 原画v3「あいさつ」回転リグ v5

[原画v3「あいさつ03」](../nagi-fullbody-new-art-v3/art/wave-03.png)を基に、右前腕袖の外縁を手首側では少しふくらませ、ひじ側では丸みを残しつつ余分な幅を詰めました。上腕袖は肩の上側を整え、元の袖と前髪脇の間に見えていた部分を、原画から切り出した布で補いました。布は側髪の後ろに置き、腕の上げ下げに合わせて表示を補間しています。

- [原画とv5の輪郭の重ね合わせ（1.00秒・1.07秒）](preview/greeting03-sleeve-overlay.png)
- [v4とv5の同じ画角による通し再生](preview/v4-v5-comparison.mp4)
- [編集用CMO3](nagi-fullbody-new-art-v3-greeting-rig-v5.cmo3) · [確認用CAN3](nagi-fullbody-new-art-v3-greeting-rig-v5.can3)

1.00秒では、前腕袖の外側（原画の y=288〜360）の平均横方向誤差が4.58 pxから0.99 pxになりました。右袖全体と原画のシルエットの重なりは63.1%から93.8%、前腕袖と袖口では68.7%から75.2%です。各輪郭は640×1024 pxで不透明度50%を境界として測りました。袖口付近とひじ側にわずかな輪郭差が残ります。[計測記録](preview/outline-verification.json)

腕の上げ始めから戻りまでCubism Coreで描画し、袖口と手、髪と袖のつながりを比較しました。60 fpsの全163点で、v4とv5の袖口の頂点とモーション値が一致しています。ひじ・手首の回転軸と遠近のカーブはv4と同じです。開始・終了は同じ待機姿勢で、CAN3は同じフォルダーのCMO3と再読込できることを確認しました。[Coreの描画記録](preview/core-verification.json)

`source/build.ps1` で再生成できます。依存関係は[v4の手順](../nagi-fullbody-new-art-v3-greeting-rig-v4/README.md)と同じです。`source/compare.py` にv4とv5の `greeting-full.rgb` と出力先を渡すと比較動画を再生成できます。

キャラクター・素材は こまいろ日和 / Komairo Hiyori。[利用条件](../../LICENSE.md)
