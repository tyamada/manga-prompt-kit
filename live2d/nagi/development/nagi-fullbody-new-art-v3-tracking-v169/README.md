# 瀬尾凪 全身原画v3 表情・追従 v169

[全身と右腕の比較動画（無音・3.5秒）](preview/v168-v169-wave.mp4) · [12時点の拡大比較](preview/wave-12-pairs.png) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v169-VTS.zip) · [ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v169.model3.json)

[中間原画v3の12枚](../nagi-fullbody-new-art-v3-wave-midpoints-v3/)を使い、[v168](../nagi-fullbody-new-art-v3-tracking-v168/)の「あいさつ」で、右袖のしわや手の陰影を調整した。比較は左がv168、右がv169。動画の0.500秒が動作開始。VTube Studioでは画面ホットキー1に設定している。

## 反映した箇所

腕を上げる4枚と戻す7枚は、袖と肌を区別して、既存の輪郭と重なる部分を37コマの動作素材に反映した。各原画の強さを前後のコマで変え、既存の腕の軌道、指の輪郭、顔の追従と口パクは維持した。[素材ごとの反映記録](preview/texture-edits.csv)

最後の3.133秒は既に共通の待機姿勢を使う。専用メッシュの袖を「あいさつ」と通し確認のみに追加し、通しの93〜95コマで `ParamNagiWaveReturn` を0.5、1、0.5と変化させた。96コマで0に戻る。

| 動画時刻 | 参照コマ（0始まり） | 反映区間（通しのコマ） |
| --- | ---: | ---: |
| [0.867秒](../nagi-fullbody-new-art-v3-wave-midpoints-v3/art/wave-0867.png) | 26 | 24〜27 |
| [1.033秒](../nagi-fullbody-new-art-v3-wave-midpoints-v3/art/wave-1033.png) | 31 | 29〜33 |
| [1.200秒](../nagi-fullbody-new-art-v3-wave-midpoints-v3/art/wave-1200.png) | 36 | 35〜38 |
| [1.367秒](../nagi-fullbody-new-art-v3-wave-midpoints-v3/art/wave-1367.png) | 41 | 40〜43 |
| [2.333秒](../nagi-fullbody-new-art-v3-wave-midpoints-v3/art/wave-2333.png) | 70 | 69〜71 |
| [2.433秒](../nagi-fullbody-new-art-v3-wave-midpoints-v3/art/wave-2433.png) | 73 | 72〜74 |
| [2.567秒](../nagi-fullbody-new-art-v3-wave-midpoints-v3/art/wave-2567.png) | 77 | 76〜78 |
| [2.667秒](../nagi-fullbody-new-art-v3-wave-midpoints-v3/art/wave-2667.png) | 80 | 79〜81 |
| [2.800秒](../nagi-fullbody-new-art-v3-wave-midpoints-v3/art/wave-2800.png) | 84 | 83〜85 |
| [2.900秒](../nagi-fullbody-new-art-v3-wave-midpoints-v3/art/wave-2900.png) | 87 | 86〜88 |
| [3.033秒](../nagi-fullbody-new-art-v3-wave-midpoints-v3/art/wave-3033.png) | 91 | 90〜91 |
| [3.133秒](../nagi-fullbody-new-art-v3-wave-midpoints-v3/art/wave-3133.png) | 94 | 93〜95 |

## 確認範囲

Cubism Coreで「あいさつ」単体82コマと通し567コマを描画した。各40コマに変化があり、12時点すべてで反映を確認。対象外のコマ、顔と足元はv168と画素単位で一致し、単体の最後は開始時の待機姿勢と一致した。[検証記録](preview/verification.json)。ZIPの内容と参照先を確認した。Windows版VTube Studioでの実機再生は未確認。

## 再生成

1. v168の編集素材と通し確認用RGBを用意する。Python、NumPy、Pillow、OpenCV、JDK 17以降、Cubism 5.3、FFmpegを使用する。
2. `python source/prepare.py <v168作業先> <v169作業先> <JDKのbin>` を実行し、[共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1) に `-BuildDirectory <v169作業先> -Javac <javac.exe>` を渡す。編集用CMO3は作業先に保存される。
3. `python source/verify.py <v168作業先> <v169作業先> <Cubismのapp>` で検証と梱包を行い、PowerShellで `./source/compare.ps1 <v168作業先> <v169作業先>` を実行する。

原画・モデル・映像は瀬尾凪 / こまいろ日和（Komairo Hiyori） / [CC BY 4.0](../../LICENSE.md)。生成AIを使用した中間原画を加工して使用。音声は含まない。
