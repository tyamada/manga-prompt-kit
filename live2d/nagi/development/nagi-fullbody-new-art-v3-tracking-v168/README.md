# 瀬尾凪 全身原画v3 表情・追従 v168

[全身と右腕の比較動画（無音・3.5秒）](preview/v167-v168-wave.mp4) · [14時点の拡大比較](preview/wave-14-pairs.png) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v168-VTS.zip) · [ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v168.model3.json)

[中間原画v2の14枚](../nagi-fullbody-new-art-v3-wave-midpoints-v2/)から、右袖の折り目や手の陰影を[v167](../nagi-fullbody-new-art-v3-tracking-v167/)の「あいさつ」に追加した。元の手指と袖の輪郭、腕の軌道、口パク、まばたきは維持した。VTube Studioでは画面ホットキー1に設定している。

## 原画との対応

動画の左がv167、右がv168。拡大比較は各組の左がv167、右がv168で、左上から横に2組ずつ並べた。0.500秒が動作開始。30 fpsのため、コマ間の中点では原画v2の作画に使ったコマに合わせた。

| 拡大比較 | 左の組（動画時刻・参照コマ） | 右の組（動画時刻・参照コマ） |
| --- | --- | --- |
| 1段目 | [0.567秒](../nagi-fullbody-new-art-v3-wave-midpoints-v2/art/wave-0567.png)・17 | [0.700秒](../nagi-fullbody-new-art-v3-wave-midpoints-v2/art/wave-0700.png)・21 |
| 2段目 | [0.942秒](../nagi-fullbody-new-art-v3-wave-midpoints-v2/art/wave-0942.png)・28 | [1.292秒](../nagi-fullbody-new-art-v3-wave-midpoints-v2/art/wave-1292.png)・39 |
| 3段目 | [1.525秒](../nagi-fullbody-new-art-v3-wave-midpoints-v2/art/wave-1525.png)・46 | [1.642秒](../nagi-fullbody-new-art-v3-wave-midpoints-v2/art/wave-1642.png)・49 |
| 4段目 | [1.783秒](../nagi-fullbody-new-art-v3-wave-midpoints-v2/art/wave-1783.png)・54 | [1.950秒](../nagi-fullbody-new-art-v3-wave-midpoints-v2/art/wave-1950.png)・59 |
| 5段目 | [2.075秒](../nagi-fullbody-new-art-v3-wave-midpoints-v2/art/wave-2075.png)・62 | [2.158秒](../nagi-fullbody-new-art-v3-wave-midpoints-v2/art/wave-2158.png)・65 |
| 6段目 | [2.217秒](../nagi-fullbody-new-art-v3-wave-midpoints-v2/art/wave-2217.png)・67 | [2.250秒](../nagi-fullbody-new-art-v3-wave-midpoints-v2/art/wave-2250.png)・68 |
| 7段目 | [2.500秒](../nagi-fullbody-new-art-v3-wave-midpoints-v2/art/wave-2500.png)・75 | [2.967秒](../nagi-fullbody-new-art-v3-wave-midpoints-v2/art/wave-2967.png)・89 |

0.567秒の袖は独立したメッシュとし、通しの16〜18コマで `ParamNagiWaveLead` を0.5、1、0.5と変化させた。19コマは前回の0.633秒の原画を維持した。ほかの13枚は、布と布、肌と肌が重なる部分を60枚の動作素材に反映した。2.217秒と2.250秒は、原画v1の2.233秒を含む66〜68コマで重ねる割合を調整した。[適用範囲と強さ](preview/texture-edits.csv)

## 検証と再生成

Cubism Coreで「あいさつ」単体82コマ、通し567コマをv167と比較。各63コマで変化を確認した。対象外のコマ、顔と足元は画素単位で一致し、単体の最終描画は開始時の待機と一致した。[検証記録](preview/verification.json)。ZIPとモデルの参照先を確認した。Windows版VTube Studioでの実機再生は未確認。

1. v167の編集素材と通し確認用RGBを用意し、`python source/prepare.py <v167作業先> <v168作業先> <JDKのbin>` を実行する。Python、NumPy、Pillow、OpenCV、JDK 17以降、Cubism 5.3、FFmpegを使用する。
2. [共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1) に `-BuildDirectory <v168作業先> -Javac <javac.exe>` を指定する。編集用CMO3は作業先に保存される。
3. `python source/verify.py <v167作業先> <v168作業先> <Cubismのapp>` で検証と梱包を行い、PowerShellで `./source/compare.ps1 <v167作業先> <v168作業先>` を実行する。

原画・モデル・映像は瀬尾凪 / こまいろ日和（Komairo Hiyori） / [CC BY 4.0](../../LICENSE.md)。生成AIを使用した中間原画を加工して使用。音声は含まない。
