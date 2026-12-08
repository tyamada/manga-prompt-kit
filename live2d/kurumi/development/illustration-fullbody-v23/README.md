# 三輪くるみ 全身原画版 v23（横髪と後ろ髪の継ぎ目）

このページは制作時の記録です。比較動画と検証資料を掲載しています。 当時の配布用ZIP・編集原本に関する記述は制作時点のものです。

[v22](../illustration-fullbody-v22/README.md)（`fdc5c07`）の比較動画の1秒付近で、画面右の耳の下に背景色の縦筋が見えました。左向きの途中で、横髪と後ろ髪の内側の境界が離れていた箇所です。角度Xの負側で後ろ髪の内側を局所的に横髪の裏へ伸ばし、重なりを確保しました。

[0.75・0.90・1.00・1.10・1.30秒の継ぎ目の拡大比較](verification/hair-seam-closeup.jpg)では、1秒の縦筋が解消しました。近傍の同じ矩形で背景色と完全一致する画素は215から21へ減少しました。矩形には毛束の外側も含まれます。

- [v22・v23の比較動画](preview/kurumi-v23-yaw-comparison.mp4)
- [Cubism Coreの検証値](verification/core-check.json)
- 編集用CMO3
- VTube Studio用 SDK 5.0 ZIP

v15の編集用CMO3とランタイム、Cubism Editor 5.3、Java 21で `python3 source/build.py` を実行すると再生成できます。VTube Studioの実機入力は未確認です。

『ためし部』三輪くるみと採用原画は、こまいろ日和 / Komairo Hiyori。[利用条件](../illustration-fullbody-history-license.md)
