# 三輪くるみ 全身原画版 v33

このページは制作時の記録です。比較動画と検証資料を掲載しています。 当時の配布用ZIP・編集原本に関する記述は制作時点のものです。

v32（`6a2ae7f`）を基準にした、おじぎの腰のつなぎ目の修正版です。深くおじぎするときは、スカートの上端をおじぎの深さに合わせて引き上げ、上半身の原画と重なるようにしました。補正はスカート上部で減衰し、裾と脚には適用しません。既存の `Bow` ホットキーで再生できます。

- [v32・v33の全身比較動画](preview/kurumi-v33-bow-waist-comparison.mp4)
- [腰のコマ比較](verification/bow-waist-before-after.jpg)
- [Cubism Core検証結果](verification/core-check.json)
- VTube Studio用モデル（SDK 5.0）
- Cubism Editor用CMO3

VTube Studio実機での再生は未確認です。Cubism Editor 5.3とJava 21で `source/build.py` を実行すると、v32の編集用ZIPから再生成できます。

『ためし部』三輪くるみのキャラクター・採用原画は、こまいろ日和 / Komairo Hiyori によるものです。[利用条件](../illustration-fullbody-history-license.md)

24 fpsの83コマをCubism Coreで描画し、腰の中央5列を測定しました。背景色が出たコマはv32の20コマからv33の0コマになりました。開始・終了時の標準姿勢は画素単位で一致し、靴の頂点座標も全83コマで一致しました。深い礼では上下のパーツの色の境界が腰に細く残ります。
