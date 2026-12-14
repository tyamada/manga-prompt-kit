# 瀬尾凪 原画v3「説明」モーション試作 v6

[試作v5](../nagi-fullbody-new-art-v3-explain-rig-v5/)を残し、[原画「説明04」と待機原画](../nagi-fullbody-new-art-v3/art/)の間の12コマ（2.13〜2.50秒）を修正しました。2.27〜2.40秒に段が見えていた肩の外縁と上腕袖の縫い目、顔の横の毛束の両縁を原画同士で対応させました。袖と髪が接する領域を一緒に補間し、ひじ側の既存の袖につなげました。

- [v5・v6の同じ画角による通し比較動画](preview/explain-before-after.mp4)
- [待機に戻る途中の上腕袖と髪の拡大比較](preview/shoulder-return-comparison.png)
- [編集用CMO3](nagi-fullbody-new-art-v3-explain-rig-v6.cmo3) · [再生用CAN3](nagi-fullbody-new-art-v3-explain-rig-v6.can3)

Cubism Coreで腕の差し出しから待機に戻るまでを描画しました。60 fps相当の169点で、手と袖口を含む右腕のコマが1枚ずつ表示されました。ひじから下の描画は全85コマでv5と一致しました。修正の対象外の73コマも、説明04と待機のキー姿勢を含めてv5と一致しています。[Coreの表示確認](preview/core-verification.json) · [境目の比較記録](preview/shoulder-return-verification.json)

境目の同じ範囲で、背景に近い白い画素は2.27秒で24→2、2.33秒で57→0、2.40秒で89→0に減りました。

再生成は、[v5の手順](../nagi-fullbody-new-art-v3-explain-rig-v5/README.md)と同じ環境で `source/build.ps1` を実行してください。比較動画の再生成には、v5とv6の書き出し作業フォルダーを `source/preview_explain.py` に渡します。

キャラクター・素材は こまいろ日和 / Komairo Hiyori。[利用条件](../../LICENSE.md)
