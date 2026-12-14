# 瀬尾凪 原画v3「あいさつ」回転リグ v4

[原画v3「あいさつ03」](../nagi-fullbody-new-art-v3/art/wave-03.png)を基準に、1.00〜1.07秒のひじを上げ、手首を下げました。肩・ひじ・手首の親子関係を保ち、右前腕の奥行きによる見かけの長さを `ParamNagiV4ForearmPerspective`（既定値0、範囲0〜1）で調整しています。袖口と手首は同じ量を移動し、前腕袖のメッシュにはその移動を分散しました。遠近の値は0.40〜1.00秒に増やし、1.50〜2.20秒に戻します。

- [原画とv4の輪郭の重ね合わせ（1.00秒・1.07秒）](preview/greeting03-sleeve-overlay.png)
- [v3とv4の同じ画角による通し再生](preview/v3-v4-comparison.mp4)
- [編集用CMO3](nagi-fullbody-new-art-v3-greeting-rig-v4.cmo3) · [確認用CAN3](nagi-fullbody-new-art-v3-greeting-rig-v4.can3)

原画座標（640×1024 px）で、1.00秒と1.07秒のひじ・手首は原画の基準点それぞれから約0.5 px以内です。ひじから手首までの見かけの長さはv3の139.1 pxからv4の79.8 pxとなり、原画の79.8 pxと揃いました。前腕袖と袖口のシルエットの重なり（共通部分の面積÷和集合の面積）は、1.00秒でv3の30.5%からv4の68.7%になりました。上腕の袖と髪の境界、前腕の外側のふくらみには原画との形の差が残ります。[v3の測定記録](../nagi-fullbody-new-art-v3-greeting-rig-v3/README.md)

Cubism Coreで腕の上げ始めから待機に戻るまでの163点を60 fpsで測りました。前腕の長さの最大変化は縮む側が2.47 px/フレーム、戻る側が2.12 px/フレームです。描画した82フレームを通して袖口と手の動きを見比べ、開始と終了は同じ待機姿勢に戻ることを確認しました。CAN3は同じフォルダーのCMO3と読み直し、遠近のカーブも読み込まれることを確認しました。[関節位置・長さの計測値](preview/forearm-verification.json) · [Coreの描画記録](preview/core-verification.json)

`source/build.ps1` で再生成できます。依存関係は[v3の手順](../nagi-fullbody-new-art-v3-greeting-rig-v3/README.md)と同じです。比較動画の再生成には `source/compare.py` にv3とv4の `greeting-full.rgb` と出力先を渡します。

キャラクター・素材は こまいろ日和 / Komairo Hiyori。[利用条件](../../LICENSE.md)
