# 三輪くるみ 全身原画版 v35

このページは制作時の記録です。比較動画と検証資料を掲載しています。 当時の配布用ZIP・編集原本に関する記述は制作時点のものです。

v34（`8960a8f`）を基準に、おじぎ中のスカートの中ほどでひだが二重に見える問題を修正した開発版です。

前傾から礼に使う4枚の全身原画から、腰帯から裾までのスカートを切り出しました。おじぎ中は上半身と同じ段階のスカートを表示し、標準姿勢用スカートのひだが重なる区間を解消しています。裾は既存の脚の位置に合わせて補正しています。既存の `Bow` ホットキーで確認できます。

- [原画・v34・v35の拡大比較](verification/deep-bow-skirt.png)
- [v34・v35の全身比較動画](preview/kurumi-v35-bow-skirt-comparison.mp4)
- [Cubism Core検証結果](verification/core-check.json)
- VTube Studio用モデル（SDK 5.0）
- Cubism Editor用CMO3

VTube Studio実機での再生は未確認です。Cubism Editor 5.3、Java 21、Pillow、NumPy、OpenCVを用意し、`source/build.py` を実行すると再生成できます。

『ためし部』三輪くるみのキャラクターと採用原画は、こまいろ日和 / Komairo Hiyori によるものです。[利用条件](../illustration-fullbody-history-license.md)

Cubism Coreで24 fpsの83コマを検証しました。検査した腰の中央5列と左右の太もも中央では背景色の隙間が0、開始・終了の標準姿勢と靴の頂点はv34と一致しました。深い礼の1.70秒で、スカートの中ほどに重なっていたひだが消え、原画のひだが腰帯から裾まで続くことを確認しました。
