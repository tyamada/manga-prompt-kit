# 三輪くるみ 全身原画版 v37

このページは制作時の記録です。比較動画と検証資料を掲載しています。 v37は再生成用の基準モデルも掲載しています。

v36（`addd3d3`）を基準に、おじぎの入りと戻りで袖と胴体の間に開く隙間を修正した開発版です。浅いおじぎで使用する左右の腕メッシュに横方向の分割を追加し、袖を胴体に重ねたまま、前腕から手首に向けて外側へ開く動きを適用しました。

- [修正前後の拡大比較](verification/bow-sleeve-closeup.png)
- [全身比較動画](preview/kurumi-v37-bow-sleeve-comparison.mp4)
- [Cubism Core検証結果](verification/core-check.json)
- [VTube Studio用モデル](kurumi-illustration-v37-sdk50.zip)
- [Cubism Editor用CMO3](source/kurumi-illustration-v37-cmo3.zip)

Cubism Editor 5.3とJava 21で `source/build.py` を実行すると、v35の編集データから再生成できます。VTube Studio実機での再生は未確認です。

『ためし部』三輪くるみのキャラクターと採用原画は、こまいろ日和 / Komairo Hiyori によるものです。[利用条件](../illustration-fullbody-history-license.md)

Cubism Coreで24 fpsの83コマを比較しました。2.958秒の袖と胴体の間の最大幅は、832×1760 pxの画像の検査範囲でv36の左右43・42 pxから、v37では左右とも1 pxになりました。0.333秒では68・66 pxから4・1 pxに減少しました。手の先端35 pxの肌色領域の中心を追跡した最大移動量は、入りが5.5→5.5 px、戻りが5.5→5.7 pxでした。前腕まで含む広い領域では、袖を胴体に寄せたことで肌色の重心の移動量が増えました。腰・太もも中央の検査位置に背景が見える隙間はありませんでした。

[利用条件](../illustration-fullbody-history-license.md)
