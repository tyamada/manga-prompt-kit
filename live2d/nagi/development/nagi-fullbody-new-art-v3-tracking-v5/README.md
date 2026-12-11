# 瀬尾凪 全身原画v3 表情・追従試作v5

[試作v4](../nagi-fullbody-new-art-v3-tracking-v4/)を保全し、＋16°で残っていた顎脇の差を[表情・顔向き原画v2](../nagi-fullbody-new-art-v3-expression-art-v2/)に合わせて調整しました。

- [原画とv4・v5の5方向の重ね合わせ](preview/five-angle-v4-v5-overlay.png)
- [同じ画角・波音リツ音声の比較動画](preview/tracking-v4-v5-ritsu.mp4)
- [ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v5.model3.json)

## 修正と確認

画面右へ向く途中から、顎脇の2箇所を局所的に補正しました。顎先、目と口の位置、耳を覆う横髪のマスクはv4の設定を引き継ぎました。耳とマスクを単独で描画した9方向で、v4と画像が一致することを確認しました。

＋16°の顎脇の最大横差は約5 pxから約1 pxに縮まりました。顎先の測定位置はv4と同じ（352, 190）です。正面、±8°、−16°は試作v4の描画と画素単位で一致しました。数値には輪郭線の幅による読み取り差が含まれます。

[5方向の計測値](preview/five-angle-measurements.json) · [耳の描画比較](preview/ear-reveal-check.json) · [Cubism Coreの検証記録](preview/core-verification.json)

比較動画は4つの既存モーションに同じ表情・まばたき・視線・口パクを重ね、v4とv5を同じ画角で並べています。実カメラ・マイクでの追従は未確認です。

## 再生成

1. `source/prepare_v5.py <v4中間出力> <v5作業先>` を実行します。
2. `source/build.ps1 -BuildDirectory <v5作業先> -Javac <javac> -CubismApp <Cubismのapp>` でCMO3とMOC3を書き出します。
3. `source/verify_v5.py <v5作業先> <Cubismのapp> --voice <試写音声の作業先>` でランタイムと比較資料を生成します。

編集用CMO3は作業先に保存しています。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

確認動画の音声 VOICEVOX: 波音リツ
