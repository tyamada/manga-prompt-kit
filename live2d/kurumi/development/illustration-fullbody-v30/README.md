# 三輪くるみ 全身原画版 v30（あいさつの中間コマ）

このページは制作時の記録です。比較動画と検証資料を掲載しています。 当時の配布用ZIP・編集原本に関する記述は制作時点のものです。

[v29](../illustration-fullbody-v29/README.md)（`f4149f3`）のあいさつを24 fpsで同じ大きさに描画し、隣接コマの色差を測りました。変化が大きい冒頭・持ち上げ・腕を下ろす区間に再生時間を足し、原画の切り替えに対応する短い区間に60 fpsの中間キーを配しました。

- [v29・v30の比較動画（60 fps）](preview/kurumi-v30-greeting-comparison.mp4)
- [同じ24 fpsと60 fpsで測った色差](verification/core-check.json)
- [v29の時刻とv30の時刻の対応](verification/greeting-time-map.json)
- VTube Studio用 SDK 5.0 ZIP

編集用モデルと原画はv29を参照します。v30の更新内容はあいさつのモーションです。VTube Studioでは **Wave** または **Smiling Greeting** から使えます。VTube Studio実機での確認は未実施です。隣接する原画を重ねる短い区間では、袖や指の描線が一時的に二重に見える箇所があります。

v29のランタイムを配置して `python3 source/retime_greeting.py .` で再生成できます。『ためし部』三輪くるみと採用原画は、こまいろ日和 / Komairo Hiyori。[利用条件](../illustration-fullbody-history-license.md)
