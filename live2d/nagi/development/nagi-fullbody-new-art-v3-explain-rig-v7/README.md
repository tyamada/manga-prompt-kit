# 瀬尾凪 原画v3「説明」モーション試作 v7

[試作v6](../nagi-fullbody-new-art-v3-explain-rig-v6/)を残し、[待機原画と「説明01」](../nagi-fullbody-new-art-v3/art/)の間の9コマ（0.17〜0.43秒）を修正しました。肩口、上腕袖の縫い目、袖にかかる髪の位置を原画同士で揃え、0.27〜0.37秒でまだらに見えていた陰影を整えました。肩の色としわを原画から補間し、ひじ側で既存の袖につないでいます。

- [v6・v7の同じ画角による通し比較動画](preview/explain-before-after.mp4)
- [差し出し始めの肩と上腕袖の拡大比較](preview/shoulder-start-comparison.png)
- [編集用CMO3](nagi-fullbody-new-art-v3-explain-rig-v7.cmo3) · [再生用CAN3](nagi-fullbody-new-art-v3-explain-rig-v7.can3)

Cubism Coreで腕の差し出し始めから待機に戻るまで描画しました。60 fps相当の169点で、手と袖口を含む右腕のコマが1枚ずつ表示されました。手と袖口を含む画面下側は全85コマでv6と一致し、待機原画と「説明01」のキー姿勢も含め、修正区間以外の76コマは同じ描画結果でした。[Coreの表示確認](preview/core-verification.json) · [境目の比較記録](preview/shoulder-start-verification.json)

再生成は、[v6の手順](../nagi-fullbody-new-art-v3-explain-rig-v6/README.md)と同じ環境で `source/build.ps1` を実行してください。比較動画の再生成には、v6とv7の書き出し作業フォルダーを `source/preview_explain.py` に渡します。

キャラクター・素材は こまいろ日和 / Komairo Hiyori。[利用条件](../../LICENSE.md)
