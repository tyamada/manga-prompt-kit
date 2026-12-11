# 瀬尾凪 全身原画v3 表情・追従試作v3

[試作v2](../nagi-fullbody-new-art-v3-tracking-v2/)と[原画v2](../nagi-fullbody-new-art-v3-expression-art-v2/)の[比較計測](../nagi-fullbody-new-art-v3-tracking-v2-angle-audit/)を基に、顔を大きく横に向けたときの頬・顎と耳を調整しました。

- [原画とv2・v3の5方向の重ね合わせ](preview/five-angle-v2-v3-overlay.png)
- [同じ画角・波音リツの音声による比較動画](preview/tracking-v2-v3-ritsu.mp4)
- [ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v3.model3.json)

## 修正

頬と顎の輪郭を原画の測定点へ寄せ、頭部のメッシュを細分化しました。眉・まぶた・視線・口の独立パラメーターを引き継ぎ、目と口の位置を顔の向きに連動させました。

手前側の耳には原画v2から切り出した耳の絵を使い、見える範囲を広げました。既存の体ポーズに描き込まれた耳の位置には髪を描き足しました。奥側の耳は横髪に沿うクリッピング範囲を狭め、横を向くにつれて隠れるようにしました。

## 検証

正面で固定した画角で、顔角度Xの0、±8、±16とその途中を比較しました。[輪郭と耳の数値](preview/five-angle-measurements.json)と、[奥側の耳の見える面積の推移](preview/ear-reveal-sweep.json)を保存しています。左右端の顎先の横差はv2の17〜18 pxからv3の2〜5 pxに、頬の左右の最大横差は11〜16 pxから4 pxに縮まりました。±16では奥側の耳が見えなくなりました。4°刻みの計測では、奥側の耳の見える面積が画面左で98→60→31→0→0 px²、画面右で98→69→45→0→0 px²と減りました。数値はレンダリング上で見えている肌色部分の概算です。

試写は「あいさつ」「説明」「お礼」「左右の重心移動」で、まばたき・視線・表情・発話を重ねています。[Cubism Coreの検証記録](preview/core-verification.json)を保存しました。実カメラ・マイクでの追従は未確認です。

## 再生成

試作v2の中間出力から `source/prepare_v3.py <v2中間出力> <v3作業先>` で輪郭と耳の素材を生成し、`source/build.ps1 -BuildDirectory <v3作業先> -Javac <javac> -CubismApp <Cubismのapp>` で書き出します。`source/verify_tracking.py <v3作業先> <Cubismのapp> --voice <試写音声の作業先>` と `source/compare_five_angles.py <v3作業先> <Cubismのapp>` で比較を再生成します。

編集用CMO3は作業先に保存しています。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

確認動画の音声 VOICEVOX: 波音リツ
