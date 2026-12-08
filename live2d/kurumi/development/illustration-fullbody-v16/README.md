# 三輪くるみ 全身原画版 v16（v14の左右中間原画をパーツ化）

このページは制作時の記録です。比較動画と検証資料を掲載しています。 当時の配布用ZIP・編集原本に関する記述は制作時点のものです。

[全身原画版v14](../illustration-fullbody-v14/README.md)（`4818f39`）の全身原画シートから、正面の両隣にある左右の中間姿勢を使いました。左右それぞれの髪、顔、右目、左目、口、首を透明PNGに分け、計12個のArtMeshとして組み込みました。顔の下地は目と口の切り出し跡を補い、重ねたパーツを個別に編集できるようにしています。

- [切り出した12パーツとモデルへの組み込み結果](verification/yaw-cut-parts.jpg)
- [v15・v16の全身と顔の比較動画](preview/kurumi-v16-yaw-cut-parts-comparison.mp4)
- 編集用CMO3 · VTube Studio用SDK 5.0 ZIP
- パーツの配置データ · [Cubism Core検証](verification/core-check.json)

## モデルでの表示

組み込み先は首・襟の修正版[v15](../illustration-fullbody-v15/README.md)（`9178920`）です。顔の左右角を表す `ParamAngleX` の約±5.5°で、既存の頭部と左右の切り出しパーツをまとめて切り替えます。切り替え後はパーツの位置を原画の位置まで補間します。首の位置を襟に合わせ、胴体と肩はv15のリグで描画します。

左右の目はそれぞれ開眼入力に連動する簡易のまばたきです。今回の左右原画には閉じ口だけがあるため、原画パーツを表示しているときの口は閉じ口です。切り替えの角度付近で、原画と既存リグの輪郭・描線の違いが段差として見える場合があります。VTube Studio実機による確認は未実施です。

Cubism Core 6.0.513で左右原画のパーツ表示、左右の開眼入力、14姿勢の全身動作原画との表示優先度を確認しました。正面と既存動作原画14姿勢はv15と画素単位で一致しました。Cubism Editor 5.3、Java 21、PythonのPillow・OpenCV・NumPyおよびv15の編集用CMO3とランタイムで `python3 source/build.py` を実行すると再生成できます。

『ためし部』三輪くるみと採用原画は、こまいろ日和 / Komairo Hiyori。v14の参照原画は採用立ち絵からChatGPTで作成しました。[利用条件](../illustration-fullbody-history-license.md)
