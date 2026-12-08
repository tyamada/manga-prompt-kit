# 三輪くるみ 全身原画版 v24（前髪の継ぎ目と口位置）

このページは制作時の記録です。比較動画と検証資料を掲載しています。 当時の配布用ZIP・編集原本に関する記述は制作時点のものです。

[v23](../illustration-fullbody-v23/README.md)（`20eff5f`）の比較動画を基準に、指摘された2箇所を調整しました。

- 1秒付近では、画面左の前髪とこめかみの間に背景が細く見えていました。左向きに応じて前髪と肌のメッシュを局所的に重ね、0.90・1.00・1.10秒の拡大比較で縦筋が消えたことを確認しました。
- 3秒付近では、口が鼻と顎に対して画面右に寄っていました。右向きの口の横移動量を抑え、口の周囲の頬も同じ移動量を参照するようにしました。3秒時点の正面からの口の移動はモデル座標で右へ38.8 pxから21.1 pxに減少しました。

## 確認用ファイル

- [1秒・3秒前後の拡大比較](verification/hair-mouth-closeup.jpg)
- [v23・v24の比較動画](preview/kurumi-v24-yaw-comparison.mp4)
- [Cubism Coreの検証値](verification/core-check.json)
- 編集用CMO3
- VTube Studio用 SDK 5.0 ZIP

v15の編集用CMO3とランタイム、Cubism Editor 5.3、Java 21で `python3 source/build.py` を実行すると再生成できます。VTube Studioの実機入力は未確認です。

『ためし部』三輪くるみと採用原画は、こまいろ日和 / Komairo Hiyori。[利用条件](../illustration-fullbody-history-license.md)
