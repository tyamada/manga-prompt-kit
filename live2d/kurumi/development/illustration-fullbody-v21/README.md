# 三輪くるみ 全身原画版 v21（横髪と耳の重なり）

このページは制作時の記録です。比較動画と検証資料を掲載しています。 当時の配布用ZIP・編集原本に関する記述は制作時点のものです。

基準版は[v20](../illustration-fullbody-v20/README.md)（`31d89ea`）。左右を向く5枚の全身原画と比較し、奥側の毛先が頬の裏に入り、耳が隠れる関係と、手前側で横髪・耳・前髪が重なる順序を追加しました。

- 左を向くと画面左の横髪、右を向くと画面右の横髪が奥側になります。頭頂との接続を支点にし、奥側の毛先を頬の裏に入れます。
- 横を向いた端点では、奥側の横髪を顔より後ろに描画します。手前側は横髪、耳、前髪の順に手前へ配置し、奥側の耳は角度に応じて隠します。
- 顔の角度Xは−15〜+15です。輪郭は既存のArtMeshを使っているため、原画の細かな毛先や耳のシルエットには差が残ります。

## 確認用ファイル

- [v20・v21の比較動画](preview/kurumi-v21-yaw-comparison.mp4)
- [全身原画と左右5姿勢の比較画像](verification/yaw-reference-comparison.jpg)
- [Cubism Coreの検証値と描画順](verification/core-check.json)
- 編集用CMO3
- VTube Studio用 SDK 5.0 ZIP

v15の編集用CMO3とランタイム、Cubism Editor 5.3、Java 21で `python3 source/build.py` を実行すると再生成できます。VTube Studioの実機入力は未確認です。

『ためし部』三輪くるみと採用原画は、こまいろ日和 / Komairo Hiyori。参照原画は採用立ち絵からChatGPTで生成しました。[利用条件](../illustration-fullbody-history-license.md)
