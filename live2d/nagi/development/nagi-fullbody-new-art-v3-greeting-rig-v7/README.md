# 瀬尾凪 原画v3「あいさつ」回転リグ v7

1.00〜1.07秒では、[原画「あいさつ03」](../nagi-fullbody-new-art-v3/art/wave-03.png)に合わせ、袖口の付け根の中央に丸みをつけ、左右の端を少し上げました。袖口と前腕袖に共通の変形を入れ、縫い目の位置がずれないようにしています。

上げ始めは[原画「あいさつ01」](../nagi-fullbody-new-art-v3/art/wave-01.png)をひじと手首で位置合わせし、ひじ内側の袖を調整しました。上腕側からひじに向かう内縁を広げ、前腕側では布を少し絞っています。既存の上げ始め用パラメーター `ParamNagiV6ElbowCloth` とひじの曲げ角度で補間しています。

- [原画03とv6・v7の袖口の付け根の重ね合わせ](preview/greeting03-cuff-overlay.png)
- [原画01とv6・v7の上げ始めの重ね合わせ（0.30〜0.47秒）](preview/early-elbow-overlay.png)
- [v6とv7の同じ画角による通し再生](preview/v6-v7-comparison.mp4)
- [編集用CMO3](nagi-fullbody-new-art-v3-greeting-rig-v7.cmo3) · [確認用CAN3](nagi-fullbody-new-art-v3-greeting-rig-v7.can3)

袖口下端の暗い縫い目を原画座標の13列で追うと、平均縦方向差は1.00秒で1.08 pxから0.77 pxになりました。1.07秒でも0.77 pxです。袖口単体のシルエットの重なりは74.68%から71.70%となり、袖口側面には原画との差が残っています。上げ始めのひじ内縁では、0.30、0.40、0.47秒の平均差がそれぞれ1.71→0.12 px、2.82→1.35 px、3.53→1.24 pxになりました。[計測記録](preview/outline-verification.json)

Cubism Coreで腕の上げ始めから待機に戻るまで描画しました。60 fpsの全163点で、ひじと手首に固定したメッシュの頂点と、モーション値がv6に一致しました。CAN3は同じフォルダーのCMO3と再読込できることを確認しました。[描画記録](preview/core-verification.json)

`source/build.ps1` で再生成できます。依存関係は[v6の手順](../nagi-fullbody-new-art-v3-greeting-rig-v6/README.md)と同じです。`source/compare.py` にv6とv7の `greeting-full.rgb` と出力先を渡すと比較動画を再生成できます。

キャラクター・素材は こまいろ日和 / Komairo Hiyori。[利用条件](../../LICENSE.md)
