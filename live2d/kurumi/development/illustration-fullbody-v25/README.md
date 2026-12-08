# 三輪くるみ 全身原画版 v25（右斜め原画の組み込み試作）

このページは制作時の記録です。比較動画と検証資料を掲載しています。 当時の配布用ZIP・編集原本に関する記述は制作時点のものです。

[v24](../illustration-fullbody-v24/README.md)（`cf44560`）を基準に、添付と同じv14の5姿勢の全身原画を比較に使いました。今回は右斜めを優先し、原画のポニーテールの一部を切り出してモデルに組み込みました。

- 右中間の原画から切り出した毛束を、右向きのときだけ後ろ髪の背面に表示します。角度Xの0・+8・+15間で配置と不透明度を補間します。
- 右中間までに奥側の耳を隠し、顔の端に描き込まれていた耳に見える肌色も横髪の裏に収めます。
- 奥側の白目・まぶたと虹彩の幅を別々に調整し、斜め原画の目のプロポーションに寄せています。

## 確認用ファイル

- [v24・v25の比較動画](preview/kurumi-v25-yaw-comparison.mp4)
- [5枚の原画とモデルの比較画像](verification/yaw-reference-comparison.jpg)
- [Cubism Coreの検証値](verification/core-check.json)
- 編集用CMO3
- VTube Studio用 SDK 5.0 ZIP

右斜めを優先した試作です。原画から直接組み込んだ新規パーツはポニーテールの一部です。VTube Studioの実機入力は未確認です。再生成にはv15の編集用CMO3、v16の描画素材取り込みコード、Cubism Editor 5.3、Java 21を使用します。

『ためし部』三輪くるみと採用原画は、こまいろ日和 / Komairo Hiyori。[利用条件](../illustration-fullbody-history-license.md)
