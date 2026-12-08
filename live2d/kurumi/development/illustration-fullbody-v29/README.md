# 三輪くるみ 全身原画版 v29（あいさつの開始に中間原画を追加）

このページは制作時の記録です。比較動画と検証資料を掲載しています。 当時の配布用ZIP・編集原本に関する記述は制作時点のものです。

[v28](../illustration-fullbody-v28/README.md)（`e159acf`）で、あいさつの2コマ目から3コマ目に袖と手の描線が飛ぶ問題を調整しました。新規の全身中間原画から右の上袖、カフスと前腕、手を切り出しました。

最初は標準姿勢のカフスと手首に中間原画を合わせ、描画の比率を徐々に移します。次に、腕を持ち上げながら中間原画から上げ始めの原画へつなぎます。24 fpsの同時刻比較と、開始・終了姿勢などのCubism Core検証を行いました。

- [v28・v29のあいさつ比較動画](preview/kurumi-v29-greeting-comparison.mp4)
- [1〜3コマ目を含む冒頭の拡大比較](verification/greeting-start-frames.jpg)
- [Cubism Coreの検証値](verification/core-check.json)
- 編集用CMO3（ZIP）
- VTube Studio用 SDK 5.0 ZIP

重なり区間では袖のしわや指の輪郭にわずかな二重線が残ります。VTube Studio実機での確認は未実施です。再生成にはv25の編集用CMO3、v2の原画切り出しコード、v1の原画とパーツ、Cubism Editor 5.3、Java 21とPythonのPillow・OpenCV・NumPyを使用します。

『ためし部』三輪くるみと採用原画は、こまいろ日和 / Komairo Hiyori。中間原画は採用原画を参照してChatGPTで生成しました。[利用条件](../illustration-fullbody-history-license.md)
