# 瀬尾凪 原画v3「あいさつ」回転リグ v3

[原画v3の「あいさつ03」](../nagi-fullbody-new-art-v3/art/wave-03.png)と[v2](../nagi-fullbody-new-art-v3-greeting-rig-v2/)の1.07秒を見比べました。v2ではひじが原画より低く、深く曲げると袖の内側に暗い切れ込みが見えました。

深く曲げる区間で、ひじの回転軸を上方かつ胴体側へ寄せ、上腕袖の変形を周囲に分散しました。前腕・袖口・手は同じ親子関係で動きます。袖の内側には原画の袖色で作った布の下地を追加し、曲げに応じて徐々に表示しています。原画とv2の編集データは保全しています。

- [原画・v2・v3の1.07秒比較](preview/source-and-rig-comparison.png)
- [v2とv3を同じ画角で並べた通し再生](preview/v2-v3-comparison.mp4)
- [編集用CMO3](nagi-fullbody-new-art-v3-greeting-rig-v3.cmo3) · [確認用CAN3](nagi-fullbody-new-art-v3-greeting-rig-v3.can3)

Cubism Coreで同じカーブと画角から両版を30fpsで82フレーム描画し、腕を上げ始めてから待機に戻るまで比較しました。1秒前後の暗い切れ込みは弱まり、袖口と手は連動しています。ひじの曲げを示す薄いしわは残しています。CAN3は同じフォルダーのCMO3と再読込できることを確認しました。[Coreの確認記録](preview/core-verification.json)

再生成には `source/build.ps1` を使います。[v2の再生成手順](../nagi-fullbody-new-art-v3-greeting-rig-v2/README.md)と同じ依存関係が必要です。`source/compare.py` に修正前後の `greeting-full.rgb`、参考原画、出力先を渡すと比較画像と動画を再生成できます。

キャラクター・素材は こまいろ日和 / Komairo Hiyori。[利用条件](../../LICENSE.md)
