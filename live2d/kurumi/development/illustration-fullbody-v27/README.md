# 三輪くるみ 全身原画版 v27（手の大きさ・前腕の幅）

このページは制作時の記録です。比較動画と検証資料を掲載しています。 当時の配布用ZIP・編集原本に関する記述は制作時点のものです。

[v26](../illustration-fullbody-v26/README.md)（`496d808`）を基準に、同じ原画と関節軌道で手と前腕の倍率を調整しました。手は素材の不透明部分の面積を測り、手首を支点に原画間の大きさを揃えました。前腕とカフスは肘と手首を結ぶ方向に長さを合わせ、直交する幅は原画ごとに測った補正値を用います。

| 動作内の比較箇所 | v26 | v27 |
| --- | --- | --- |
| あいさつ 0.650〜0.658秒 | 手の面積が約48%増加 | 約6%増加 |
| 紹介 3.275〜3.283秒 | 前腕素材の代表幅が290→71 px | 135→135 px |

手の面積は同じ倍率で右手のメッシュを単独で描画して測定しました。前腕の幅は、肘と手首を結ぶ軸に直交する代表幅で、単位はモデルキャンバス上のピクセルです。袖のしわや指の線には、原画の切り替えによる差が残ります。

- [v26・v27の全身と手元の比較動画](preview/kurumi-v27-hand-gestures-comparison.mp4)
- [0.66秒と3秒台の同時刻比較](verification/hand-size-closeup.jpg)
- [Cubism Core検証結果](verification/core-check.json)
- 編集用CMO3
- VTube Studio用 SDK 5.0 ZIP

VTube Studioでは、あいさつは **Wave** または **Smiling Greeting**、紹介は **Palm** です。実機での確認は未実施です。再生成にはv25の編集用CMO3、v2の原画切り出しコード、v1の原画とパーツ、Cubism Editor 5.3、Java 21とPythonのPillow・OpenCV・NumPyを使います。

『ためし部』三輪くるみと採用原画は、こまいろ日和 / Komairo Hiyori。[利用条件](../illustration-fullbody-history-license.md)
