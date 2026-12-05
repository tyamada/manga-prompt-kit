# 瀬尾凪 顔角度XYZ v56（全身立ち絵60枚を基にした関節調整・開発版）

[VTube Studio用 SDK 5.0 ZIP](nagi-v56-vtube-studio-sdk50.zip) · [ランタイム入口](nagi-v56-gestures/nagi-v56-gestures.model3.json) · [編集用CMO3](nagi-angle-xyz-v56.cmo3)

3動作の各時刻について、左右の肩・肘・手首の座標と肘の曲げ角を指定し、全身を描いたイラストを1姿勢につき1枚、計60枚生成しました。顔・衣装・画角は従来の凪の設定画を、姿勢と数値は[v55の0.1秒ごとの座標指定](../nagi-angle-xyz-v55/nagi-v55-drawn-joint-targets.csv)を参照しています。下の画像はv56への反映前に用意したもので、時刻ごとの画像をZIPに収録しています。

| 動作 | 全身立ち絵一覧 | 個別PNG |
| --- | --- | --- |
| あいさつ | [23姿勢](nagi-drawn-wave.png) | [23枚のZIP](nagi-illustrations-wave.zip) |
| 説明 | [19姿勢](nagi-drawn-present.png) | [19枚のZIP](nagi-illustrations-present.zip) |
| お礼 | [18姿勢](nagi-drawn-thanks.png) | [18枚のZIP](nagi-illustrations-thanks.zip) |

[各時刻の生成指示](nagi-v56-drawing-requests.json) · [作画指定、画像からの推定点、モデルの測定値 CSV](nagi-v56-illustration-to-rig.csv)

イラストの座標は、頭と足の位置を基準に幅640px・高さ960pxの正面画角に揃えて比較しました。画像の肘と手首は袖と手から読み取った投影上の推定点です。指定値と画像から推定した右手首の差は、比較用画角で最大約29pxありました。生成によるコマごとの揺れをそのまま持ち込まないよう、前後のイラストも参照して曲線をならし、v56で右腕と袖の変形を調整しました。左腕は作画指定に含め、Live2Dでは待機側としてv55の軌道を引き継いでいます。各モーションは0秒始まりで、お礼には1.65秒の終点を追加しています。

[同じ画角・波音リツ音声付きの通し比較](nagi-v55-v56-illustrated-gestures-ritsu-comparison.mp4)は左がv55、右がv56です。Cubism Coreで3動作の開始から戻りまで確認しました。 正面画角で調整後の目標に対する右手首の二乗平均平方根誤差は、あいさつで7.22→3.01px、説明で6.83→0.81px、お礼で4.63→0.33pxでした。説明の右肘は0.73→1.31pxで、最大差は2.22pxでした。VTube Studioでホットキー再生と、立ち絵60枚を使った同時刻の静止比較を実施しました。0.80秒と0.90秒では右肘付近の袖の輪郭と手首の高さに差が残ります。実カメラ入力は未確認です。[VTube Studioの比較結果と全60姿勢](vtube-studio-check/README.md)

瀬尾凪／こまいろ日和。立ち絵は既存の設定を参照したAI生成イラストです。動画音声は VOICEVOX:波音リツです。[利用条件・クレジット](../../LICENSE.md)
