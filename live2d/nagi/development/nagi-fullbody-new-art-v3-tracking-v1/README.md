# 瀬尾凪 全身原画v3 表情・追従試作v1

全身原画v3から制作した「あいさつ」v8、「説明」v9、「お礼」v6、「左右の重心移動」v3に、独立した顔の入力を組み込んだ開発版です。既存モデルと各モーションの作業版は保全しました。

## 使い方

- モデルの入口は [model3.json](runtime/nagi-fullbody-new-art-v3-tracking-v1.model3.json) です。
- モーションはポーズの表示を指定します。まばたき、視線、眉、口のパラメーターは再生中も入力できます。
- 表情は過去に採用した「少し考える」「静かに驚く」「安心して笑う」を参考にし、通常顔との中間を用意しました。表情ファイルは各パラメーターへの加算です。

| 入力 | 既定値 | 範囲 |
| --- | ---: | --- |
| 顔の向き `ParamAngleX/Y/Z` | 0 | モデル上は各 ±30。確認範囲は X ±16、Y ±7、Z ±4 |
| 左右まぶた `ParamEyeLOpen`・`ParamEyeROpen` | 1 | 0〜1 |
| 視線 `ParamEyeBallX/Y` | 0 | −1〜1 |
| 左右眉 `ParamBrowLY`・`ParamBrowRY` | 0 | −1〜1 |
| 左右の笑い目 `ParamEyeLSmile`・`ParamEyeRSmile` | 0 | 0〜1 |
| 口の開閉 `ParamMouthOpenY` | 0 | 0〜1 |
| 口幅 `ParamMouthForm` | 0 | −1〜1 |
| 微笑み `ParamMouthSmile` | 0 | 0〜1 |

表示側から口の開閉を入力する際は `ParamMouthOpenY` を使います。鼻を基準に口の位置を合わせ、閉口、浅い開口、半開口、広い開口に形状キーを置きました。

## 確認資料

- [顔向き・まばたき・表情の中間形状・開口の一覧](preview/tracking-face-matrix.png)
- [Cubism Coreの確認記録](preview/core-verification.json)
- [4動作の音声付き通し試写](preview/tracking-ritsu-preview.mp4)

正面と左右の ±8°・±16° で、待機、おじぎ、重心移動の3姿勢に各11通りの入力を組み合わせ、Cubism Coreで165ケースの描画差分を確認しました。入力確認はCubism Coreで行い、カメラ・マイクによる実機追従とVTube Studioでの入力割り当ては未確認です。

## 再生成

編集用CMO3は約117 MBのため作業先に保存しました。下記の手順で再生成できます。

Cubism 5.3、JDK 17、Python（Pillow・NumPy・OpenCV・psd-tools）、FFmpegを使用します。作業ディレクトリは各出力版ごとに分けます。

1. 原画v3のPNGとパーツ分けPSD、および「あいさつ」v8、「説明」v9、「お礼」v6、「左右の重心移動」v3の中間出力を揃えます。
2. `source/render_wave_alpha.py <作業先> <あいさつ中間出力> <Cubismのapp> <javac>` で「あいさつ」のアルファ復元用フレームを書き出します。
3. `source/prepare_tracking.py <作業先> <原画PNG> <パーツ分け版> <あいさつ中間出力> <説明中間出力> <お礼中間出力> <重心移動中間出力>` で素材と配置を生成します。
4. `source/build.ps1 -BuildDirectory <作業先> -Javac <javac> -CubismApp <Cubismのapp>` でCMO3とMOC3を書き出します。
5. `source/preview_tracking.py <作業先> <Cubismのapp> --voice <試写音声の作業先>` でランタイムと確認資料を生成します。音声には `wave.wav`、`present.wav`、`thanks.wav`、`face.wav` と発音情報の `narration.json` を使います。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)
確認動画の音声 VOICEVOX: 波音リツ
