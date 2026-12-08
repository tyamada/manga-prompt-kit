# 三輪くるみ 全身原画版 v22（左右向きの目・輪郭・耳）

このページは制作時の記録です。比較動画と検証資料を掲載しています。 当時の配布用ZIP・編集原本に関する記述は制作時点のものです。

基準版は[v21](../illustration-fullbody-v21/README.md)（`3e80e96`）。5枚の全身原画と照合し、表情を維持したまま左右を向くときの目の位置と形、頬・顎、手前の耳を調整しました。

- 目の移動量を原画を参考に補正し、左右とも正面からその向きへ連続して移動するキーにしました。奥側の白目とまぶたの横幅を狭め、虹彩の幅を維持します。
- 横を向くほど目より下の頬を絞り、顎・口と首上端を同じ向きに追従させました。画面左の耳は右向きで位置を上げ、横髪の間から見える範囲を調整しました。
- モデルの角度Xは−15〜+15です。原画の横顔で見える鼻先や耳の内側の描線には既存テクスチャとの差が残ります。

## 確認用ファイル

- [v21・v22の比較動画](preview/kurumi-v22-yaw-comparison.mp4)
- [全身原画と左右5姿勢の比較画像](verification/yaw-reference-comparison.jpg)
- [Cubism Coreの検証値](verification/core-check.json)
- 編集用CMO3
- VTube Studio用 SDK 5.0 ZIP

v15の編集用CMO3とランタイム、Cubism Editor 5.3、Java 21で `python3 source/build.py` を実行すると再生成できます。VTube Studioの実機入力は未確認です。

『ためし部』三輪くるみと採用原画は、こまいろ日和 / Komairo Hiyori。参照原画は採用立ち絵からChatGPTで生成しました。[利用条件](../illustration-fullbody-history-license.md)
