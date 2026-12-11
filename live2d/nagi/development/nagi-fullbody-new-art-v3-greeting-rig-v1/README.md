# 瀬尾凪 原画v3「あいさつ」回転リグ v1

[原画v3の分割PSD](../nagi-fullbody-new-art-v3-parts/)の待機姿勢をCubism Editor 5.3.05で読み込みました。右手の開いた形は「あいさつ」03のPSDから取り、待機の手と袖口の回転軸に合わせました。腕を上げて見える脇と後ろ髪の下地は「あいさつ」02〜04から補っています。

- [編集用CMO3](nagi-fullbody-new-art-v3-greeting-rig-v1.cmo3)
- [確認用CAN3](nagi-fullbody-new-art-v3-greeting-rig-v1.can3)。CMO3と同じフォルダーで開きます。
- [通し再生動画](preview/greeting-playback.mp4) · [上げ始めから戻りまでの連続画像](preview/greeting-key-poses.png) · [Coreの確認記録](preview/core-verification.json)

## 回転デフォーマと袖

胴体の回転デフォーマの下に、左右それぞれの肩、ひじ、手首を順につなぎました。上腕袖は肩、前腕袖と袖口はひじ、手と袖口の下に隠れる手首の肌は手首の子です。ひじ周辺のメッシュを細分化し、ひじの角度に応じて上腕袖と前腕袖の変形を境目へ分散しています。袖口は前腕の角度に従い、手首だけを振ったときは肌の重なりが袖口の下に残ります。

| 操作 | パラメーター | 既定値 | 設定範囲 |
| --- | --- | ---: | ---: |
| 胴体 | `ParamNagiV3Body` | 0 | −8〜8° |
| 左右の肩 | `ParamNagiV3ShoulderR` / `ParamNagiV3ShoulderL` | 0 | −12〜42° |
| 左右のひじ | `ParamNagiV3ElbowR` / `ParamNagiV3ElbowL` | 0 | 0〜145° |
| 左右の手首 | `ParamNagiV3WristR` / `ParamNagiV3WristL` | 0 | −24〜24° |
| 右手の表示 | `ParamNagiV3PalmR` | 0 | 0〜1 |

## 確認範囲

「あいさつ」は肩から動き始め、ひじを曲げて手を上げ、手首を振ってから待機へ戻ります。Cubism Editorのタイムラインで通し再生し、Cubism Coreで82フレームを描画しました。袖口から手首にかけての接続、腕を大きく曲げたときの袖の折れ、左右の靴の接地を見比べています。開始と終了の画像は一致しました。大きく曲げた姿勢を拡大すると、脇の髪と袖の境界や、ひじの折れに細い跡が残る箇所があります。検証対象は右手の「あいさつ」です。

## 再生成

WindowsのCubism Editor 5.3、JDK 17以降、Python 3、NumPy、Pillow、psd-toolsを使います。FFmpegは動画の再生成に使用します。`source/build.ps1 -BuildDirectory <作業フォルダー> -Javac <javacのパス>` で、元PSDから編集用CMO3・CAN3と確認用動画を書き出します。CAN3は隣にあるCMO3を相対参照します。

キャラクター・素材は こまいろ日和 / Komairo Hiyori。[利用条件](../../LICENSE.md)
