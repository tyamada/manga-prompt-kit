# 瀬尾凪 原画v3「説明」モーション試作 v3

[試作v2](../nagi-fullbody-new-art-v3-explain-rig-v2/)を保全し、[原画v3「説明02〜03」](../nagi-fullbody-new-art-v3/art/)の間を修正しました。1.00秒前後では、指の間を少し開き、指の境目に残っていた重複した描線を薄めて、原画の指に対応する一本の線でつなぎました。袖は、ひじから前腕に続く大きな陰影を保ち、細い線が重なる部分を整理して主なしわを残しました。補正は両方の原画姿勢に近づくにつれて弱まります。

- [v2・v3の通し比較動画](preview/explain-before-after.mp4)
- [1.00秒前後の手と袖の拡大比較](preview/palm-turn-comparison.png)
- [編集用CMO3](nagi-fullbody-new-art-v3-explain-rig-v3.cmo3) · [再生用CAN3](nagi-fullbody-new-art-v3-explain-rig-v3.can3)

Cubism Coreで、差し出し始めから待機に戻るまでの2.80秒を描画しました。60 fps相当の169点で、手と袖口を含む右腕のコマが1枚だけ表示されることを確認しました。原画のキー姿勢「説明02」「説明03」を含め、補間区間以外の75コマはv2と同じ描画結果でした。[Coreの確認記録](preview/core-verification.json)

再生成は、[v2の手順](../nagi-fullbody-new-art-v3-explain-rig-v2/README.md)と同じ環境で `source/build.ps1` を実行してください。比較動画の再生成には、v2とv3の書き出し作業フォルダーを `source/preview_explain.py` に渡します。

キャラクター・素材は こまいろ日和 / Komairo Hiyori。[利用条件](../../LICENSE.md)
