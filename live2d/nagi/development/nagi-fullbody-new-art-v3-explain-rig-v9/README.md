# 瀬尾凪 原画v3「説明」モーション試作 v9

[試作v8](../nagi-fullbody-new-art-v3-explain-rig-v8/)を残し、[原画「説明01〜02」](../nagi-fullbody-new-art-v3/art/)の間で、0.73〜0.80秒の3コマを修正しました。0.77秒前後で上腕袖の外縁に見えていた紺色の切れ込みを、隣接する袖の色と陰影で補いました。髪に接する袖の細い縁取りは残しています。

袖の内側の一定範囲で紺色に該当する画素は、0.73秒で27→9、0.77秒で24→0、0.80秒で12→0でした。

- [v8・v9の同じ画角による通し比較動画](preview/explain-before-after.mp4)
- [0.77秒前後の袖の外縁の拡大比較](preview/outer-sleeve-comparison.png)
- [編集用CMO3](nagi-fullbody-new-art-v3-explain-rig-v9.cmo3) · [再生用CAN3](nagi-fullbody-new-art-v3-explain-rig-v9.can3)

Cubism Coreで差し出し始めから待機に戻るまでを描画し、60 fps相当の169点で、手と袖口を含む右腕のコマが1枚ずつ表示されることを確認しました。手と袖口の描画は全85コマでv8と同じです。「説明01」「説明02」のキー姿勢を含む修正区間外の82コマもv8と一致しました。[Coreの確認記録](preview/core-verification.json) · [フレーム比較記録](preview/frame-comparison.json)

再生成は、[v8の手順](../nagi-fullbody-new-art-v3-explain-rig-v8/README.md)と同じ環境で `source/build.ps1` を実行してください。比較動画の再生成には、v8とv9の書き出し作業フォルダーを `source/preview_explain.py` に渡します。

キャラクター・素材は こまいろ日和 / Komairo Hiyori。[利用条件](../../LICENSE.md)
