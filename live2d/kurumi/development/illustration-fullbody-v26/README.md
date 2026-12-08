# 三輪くるみ 全身原画版 v26（手のあいさつ・紹介）

このページは制作時の記録です。比較動画と検証資料を掲載しています。 当時の配布用ZIP・編集原本に関する記述は制作時点のものです。

[v25](../illustration-fullbody-v25/README.md)（`9c8e28c`）を基準に、既存のあいさつ全身原画4枚と紹介全身原画6枚の右腕を使用しました。

- **あいさつ**は、右手を上げ、開いたまま手首を左右に振り、待機姿勢に戻ります。
- **紹介**は、右手を胸元から前に出し、手のひらを上に向けて見せてから下ろします。

各原画の上袖・前腕とカフス・手を分け、肩・肘・手首が共通の軌道に沿うように位置を補間します。原画で描線が異なる部分は、対応する関節位置を重ねたうえで短い区間で切り替えます。指が開く途中や袖のしわには原画の切り替わりが残ります。

VTube Studioでは既存の **Wave** または **Smiling Greeting** があいさつ、**Palm** が紹介です。配布ZIP内のモデルで各ホットキーに必要なキーを割り当てて使います。

- [v25とv26の全身・手元比較動画](preview/kurumi-v26-hand-gestures.mp4)
- [動き始め・中間・決め姿勢・戻りの比較](verification/hand-gesture-poses.jpg)
- [Cubism Core検証結果](verification/core-check.json)
- 編集用CMO3
- VTube Studio用 SDK 5.0 ZIP

v25の編集用CMO3、v2の原画切り出しコード、v1の原画とパーツ、Cubism Editor 5.3、Java 21とPythonのPillow・OpenCV・NumPyで `python3 source/build.py` を実行すると再生成できます。VTube Studioの実機入力は未確認です。

『ためし部』三輪くるみと採用原画は、こまいろ日和 / Komairo Hiyori。[利用条件](../illustration-fullbody-history-license.md)
