# 三輪くるみ 全身原画版 v31（あいさつから標準姿勢に戻る中間コマ）

このページは制作時の記録です。比較動画と検証資料を掲載しています。 当時の配布用ZIP・編集原本に関する記述は制作時点のものです。

[v29](../illustration-fullbody-v29/README.md)（`f4149f3`）を基準に、あいさつで腕を下ろした後、標準姿勢の袖と手に戻る最後の区間を調整しました。v29の中間原画を戻りにも使い、標準姿勢のカフスと手首に登録して重ねます。3.16秒で下ろした位置に入り、3.34秒で中間原画、3.56秒で標準姿勢の腕に戻ります。あいさつ全体の尺は3.88秒です。

- [v29・v31の戻りを比較した動画（24 fps）](preview/kurumi-v31-greeting-return-comparison.mp4)
- [最後の切り替わりの拡大比較](verification/greeting-return-frames.jpg)
- [隣接フレームの変化画素数](verification/core-check.json)
- 編集用CMO3（ZIP）
- VTube Studio用 SDK 5.0 ZIP

Cubism Coreで確認しました。原画が重なる途中には、袖のしわや手の輪郭が一時的に二重に見える箇所があります。VTube Studio実機での確認は未実施です。再生成にはv25の編集用CMO3、v2の原画切り出しコード、v1の原画とパーツ、Cubism Editor 5.3、Java 21とPythonのPillow・OpenCV・NumPyを使用します。

『ためし部』三輪くるみと採用原画は、こまいろ日和 / Komairo Hiyori。[利用条件](../illustration-fullbody-history-license.md)
