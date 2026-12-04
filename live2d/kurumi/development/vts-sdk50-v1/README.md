# 三輪くるみ VTube Studio用開発版 v1

公開 [v11](../v11/README.md)（`98f0c9e`）を基準にした、MacのSteam版向けの開発版です。取得時のGitHub `main`（`d44e64d`）で、v11のファイルが公開時点と同じことを確認しました。

- [VTube Studio用モデルZIP](kurumi-vts-sdk50-v1.zip)
- [model3.json](runtime/kurumi-vts-v1.model3.json) と [VTube Studio設定](runtime/kurumi-vts-v1.vtube.json)
- [v11との比較動画](preview/kurumi-v11-vts-sdk50-comparison.mp4)（20秒、VOICEVOX:四国めたん）
- [検証記録](verification/README.md) と [Cubism Coreの計測結果](verification/core.json)
- [利用条件](LICENSE.md)

Cubism Editor 5.3の書き出し機構で、v11の編集用CMO3からSDK 5.0形式のMOC3を生成しました。基準版のテクスチャ、`Smug` と `Surprise`、既存7本のモーションを収録しています。基準版に物理設定ファイルはなく、呼吸はv11の `ParamBreath` を駆動するモーションを使用します。編集は[v11のCMO3](../v11/source/kurumi-v11-introduction.cmo3)から再開できます。

## 導入

1. ZIPを展開し、`kurumi-vts-sdk50-v1` フォルダーをMacのSteam版VTube Studioの `Live2DModels` に配置します。フォルダーはアプリのモデル選択画面から開けます。
2. モデル一覧で `kurumi-vts-sdk50-v1` を選びます。ZIPに調整済みの設定を同梱しています。Auto-Setupを再実行した場合は、下の表に沿って割り当てを戻してください。配布設定では、顔位置に連動する画面内の移動・拡大を無効にしています。画角はアプリで用途に合わせて調整できます。
3. カメラを正面で校正してから、左右のまばたき、視線、微笑みながらの発話を確認します。マイクで開閉させる場合は、VTube Studioの設定で校正した `VoiceVolume` 等を `ParamMouthOpenY` の入力に選び、`MouthSmile → ParamMouthForm` を別の割り当てとして保持します。音量で駆動する場合は、無音で開口が0になるように調整してください。

| 機能 | VTube Studio入力 | Live2D出力 | 同梱設定の入力 → 出力 | モデルの範囲・既定値 |
| --- | --- | --- | --- | --- |
| 顔の左右 | `FaceAngleX` | `ParamAngleX` | −15〜+15 → −15〜+15 | −30〜+30、0 |
| 顔の上下 | `FaceAngleY` | `ParamAngleY` | −12〜+12 → −12〜+12 | −30〜+30、0 |
| 顔の傾き | `FaceAngleZ` | `ParamAngleZ` | −10〜+10 → −10〜+10 | −30〜+30、0 |
| 左右の開眼 | `EyeOpenLeft`／`EyeOpenRight` | `ParamEyeLOpen`／`ParamEyeROpen` | 各0〜1 → 各0〜1、平滑化0 | 各0〜1、1 |
| 視線 | `EyeRightX`／`EyeRightY` | `ParamEyeBallX`／`ParamEyeBallY` | 各−1〜+1。出力Xは+1〜−1、Yは−1〜+1 | 各−1〜+1、0 |
| 口の開閉 | `MouthOpen` | `ParamMouthOpenY` | 0〜1 → 0〜1 | 0〜1、0 |
| 微笑みの口形 | `MouthSmile` | `ParamMouthForm` | 0〜1 → 0〜1 | −1〜+1、0 |
| 左右の笑顔目 | `MouthSmile` | `ParamEyeLSmile`／`ParamEyeRSmile` | 0〜1 → 各0〜0.52 | 各0〜1、0 |
| 眉の上下 | `Brows` | `ParamBrowLY`／`ParamBrowRY` | 0〜1 → 各−0.7〜+0.7 | 各−1〜+1、0 |
| 左右の眉角度・丸み | 表情ボタン | `ParamBrowLAngle`／`ParamBrowRAngle`、`ParamBrowLForm`／`ParamBrowRForm` | v11の表情プリセット | 各−1〜+1、0 |
| 上半身の傾き | `FaceAngleZ` | `ParamBodyAngleZ` | −10〜+10 → −3〜+3 | −10〜+10、0 |
| 呼吸 | 待機モーション | `ParamBreath` | 3.85秒ループ、0〜1 | 0〜1、0 |

## 表情とモーション

画面ボタン1が `Smug`、2が `Surprise`、3が表情一括解除です。もう一度同じボタンを押して個別にも解除できます。表情が指定する口形と、ライブ入力の開閉は独立しています。

ボタン4は上半身の動きを含む約20秒の紹介モーション、5は眉の表情確認モーションです。ライブ追従を確認するときは紹介モーションの終了を待ち、待機モーションには `breathing.motion3.json` を指定します。比較動画はv11とSDK 5.0書き出し版に同じモーションを適用し、同じ画角・既存の四国めたん音声でCubism Coreから描画したものです。

VTube Studioの公式案内は [モデル読み込み](https://github.com/DenchiSoft/VTubeStudio/wiki/Loading-your-own-Models) と [パラメータ設定](https://github.com/DenchiSoft/VTubeStudio/wiki/VTS-Model-Settings) を参照してください。
