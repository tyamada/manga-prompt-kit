# 瀬尾凪 全身原画v3 表情・追従試作v2

[表情・顔向き原画v2](../nagi-fullbody-new-art-v3-expression-art-v2/)を、[表情・追従試作v1](../nagi-fullbody-new-art-v3-tracking-v1/)とは別のLive2Dモデルに反映しました。4つの全身モーションと顔入力の割り当てを引き継いでいます。

- [ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v2.model3.json)
- [同じ画角・波音リツ音声のv1 / v2比較動画](preview/tracking-v1-v2-ritsu.mp4)
- [顔向き9姿勢の比較](preview/turns-before-after.png) · [表情と発話を重ねた比較](preview/expressions-before-after.png)
- [Cubism Coreの検証記録](preview/core-verification.json)

## 原画の反映

正面と左右2段階の原画から目、眉、鼻、口、耳、顎、前髪と外側の髪の位置を取り、顔の向きXに連続したワープを設定しました。間の向きでは顔の輪郭とパーツを一緒に変形させています。肩・胸元の変形量は抑えています。

目・眉・閉じ目・唇・口内の素材を新しい原画から抽出しました。左右のまぶたと眉、視線、口開閉、口幅、微笑みは独立入力です。閉眼では白目と虹彩を隠し、半目では虹彩を開口の内側にクリップします。「少し考える」の口角と「静かに驚く」の目元は、強さを0〜1で調整できます。口の位置は鼻との関係を保ち、閉口から最大開口まで、上唇と口角の移動を抑えながら下唇側を開きます。

## 確認範囲

Cubism Coreで、正面、±8、±16とその間の角度を確認しました。比較動画は同じ入力、画角、波音リツの音声を使用しています。角度Xの0.25°刻みの走査は開眼・片目閉じ・両目閉じの3条件で行いました。VTube Studioでの入力割り当てと、実カメラ・実マイクでの追従は未確認です。

## 再生成

試作v1の生成手順で `sprites.csv`、`placements.csv`、`manifest.json`、体・前髪スプライトとモーションを揃えます。別の作業ディレクトリを用意し、次の順に実行します。

1. `source/prepare_face_art.py <原画v2のart> <試作v1の中間出力> <v2作業先>`
2. `source/build.ps1 -BuildDirectory <v2作業先> -Javac <javac> -CubismApp <Cubismのapp>`
3. `source/verify_tracking.py <v2作業先> <Cubismのapp> --voice <試写音声の作業先>`

編集用CMO3は容量のため作業先に保存しています。ランタイムと比較資料はこの版のフォルダーに収録しています。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

確認動画の音声 VOICEVOX: 波音リツ
