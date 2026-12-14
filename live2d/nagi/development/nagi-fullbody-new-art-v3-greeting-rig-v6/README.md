# 瀬尾凪 原画v3「あいさつ」回転リグ v6

1.00〜1.07秒では、[原画「あいさつ03」](../nagi-fullbody-new-art-v3/art/wave-03.png)に合わせて袖口の縁を広げ、袖口の下とひじ側の丸みを整えました。袖口と前腕袖の接続には同じ変形を使っています。

上げ始めは[原画「あいさつ01」](../nagi-fullbody-new-art-v3/art/wave-01.png)を使いました。原画のひじと手首をモデルの位置に揃えて比較すると、v5では外側の布が約3 px細く見えました。ひじ周辺の外縁だけを広げています。補正用の `ParamNagiV6ElbowCloth` は既定値0、範囲0〜1で、0.15秒から徐々に効き、0.58秒で0に戻ります。

- [原画03とv6の重ね合わせ（1.00秒・1.07秒）](preview/greeting03-sleeve-overlay.png)
- [原画01、v5、v6の上げ始めの重ね合わせ（0.30〜0.47秒）](preview/early-elbow-overlay.png)
- [v5とv6の同じ画角による通し再生](preview/v5-v6-comparison.mp4)
- [編集用CMO3](nagi-fullbody-new-art-v3-greeting-rig-v6.cmo3) · [確認用CAN3](nagi-fullbody-new-art-v3-greeting-rig-v6.can3)

1.00秒では、原画と重なる面積の割合が、袖口で65.45%から74.68%、ひじ側の範囲（y=345〜374）で83.77%から91.56%になりました。上げ始めのひじ外縁は0.30〜0.47秒の3姿勢で、原画との差が平均3.22〜3.38 pxから0.56〜0.62 pxになりました。袖口の付け根と上げ始めの袖の内側にはわずかな形の差が残っています。[輪郭の計測記録](preview/outline-verification.json)

Cubism Coreで60 fpsの全163点を測り、ひじと手首にそれぞれ固定したメッシュの頂点と、v5から引き継いだモーション値が一致することを確認しました。腕の上げ始めから待機に戻るまでの描画では、袖口と手のつながりを確認しました。CAN3は同じフォルダーのCMO3と再読込できることを確認しました。[描画記録](preview/core-verification.json)

`source/build.ps1` で再生成できます。依存関係は[v5の手順](../nagi-fullbody-new-art-v3-greeting-rig-v5/README.md)と同じです。`source/compare.py` にv5とv6の `greeting-full.rgb` と出力先を渡すと比較動画を再生成できます。

キャラクター・素材は こまいろ日和 / Komairo Hiyori。[利用条件](../../LICENSE.md)
