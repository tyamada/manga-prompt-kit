# 瀬尾凪 全身原画v3 表情・追従 v170

[比較動画（無音・3.300秒）](preview/v169-v170-explain.mp4) · [21時点の拡大比較](preview/explain-21-pairs.png) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v170-VTS.zip) · [ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v170.model3.json)

[「説明」の中間原画21枚](../nagi-fullbody-new-art-v3-explain-midpoints-v1/)を使い、[v169](../nagi-fullbody-new-art-v3-tracking-v169/)の右腕（画面左）の袖のしわ、袖口と手の陰影を調整した。比較は左がv169、右がv170。確認動画の0.200秒が動作開始。VTube Studioではホットキー2に設定。

## 組み込み

14枚は動きのある39コマの素材に、袖と肌を区別して原画と重なる部分を反映した。腕の軌道と指の外形、顔の追従と口パクは維持した。待機と手を差し出したままの姿勢は複数の時点で素材を共有するため、残る7枚は別々のメッシュにした。「説明」と通し確認でのみ、指定コマの前後で表示強度を0.5、1、0.5と変化させる。[素材ごとの反映記録](preview/texture-edits.csv)

| 動画時刻 | 動画フレーム | モーション内フレーム | 組み込み先 |
|---:|---:|---:|---|
| [0.300秒](../nagi-fullbody-new-art-v3-explain-midpoints-v1/art/explain-0300.png) | 9 | 3 | ParamNagiExplainArt9 |
| [0.400秒](../nagi-fullbody-new-art-v3-explain-midpoints-v1/art/explain-0400.png) | 12 | 6 | ExplainJoined47_074 |
| [0.467秒](../nagi-fullbody-new-art-v3-explain-midpoints-v1/art/explain-0467.png) | 14 | 8 | ExplainJoined47_076 |
| [0.567秒](../nagi-fullbody-new-art-v3-explain-midpoints-v1/art/explain-0567.png) | 17 | 11 | ExplainJoined47_079 |
| [0.767秒](../nagi-fullbody-new-art-v3-explain-midpoints-v1/art/explain-0767.png) | 23 | 17 | ExplainJoined47_085 |
| [1.200秒](../nagi-fullbody-new-art-v3-explain-midpoints-v1/art/explain-1200.png) | 36 | 30 | ExplainJoined47_098 |
| [1.333秒](../nagi-fullbody-new-art-v3-explain-midpoints-v1/art/explain-1333.png) | 40 | 34 | ExplainJoined47_102 |
| [1.533秒](../nagi-fullbody-new-art-v3-explain-midpoints-v1/art/explain-1533.png) | 46 | 40 | ParamNagiExplainArt46 |
| [1.633秒](../nagi-fullbody-new-art-v3-explain-midpoints-v1/art/explain-1633.png) | 49 | 43 | ParamNagiExplainArt49 |
| [1.733秒](../nagi-fullbody-new-art-v3-explain-midpoints-v1/art/explain-1733.png) | 52 | 46 | ParamNagiExplainArt52 |
| [1.833秒](../nagi-fullbody-new-art-v3-explain-midpoints-v1/art/explain-1833.png) | 55 | 49 | ParamNagiExplainArt55 |
| [1.900秒](../nagi-fullbody-new-art-v3-explain-midpoints-v1/art/explain-1900.png) | 57 | 51 | ExplainJoined47_105 |
| [2.000秒](../nagi-fullbody-new-art-v3-explain-midpoints-v1/art/explain-2000.png) | 60 | 54 | ExplainJoined47_108 |
| [2.100秒](../nagi-fullbody-new-art-v3-explain-midpoints-v1/art/explain-2100.png) | 63 | 57 | ExplainJoined47_111 |
| [2.200秒](../nagi-fullbody-new-art-v3-explain-midpoints-v1/art/explain-2200.png) | 66 | 60 | ExplainJoined47_114 |
| [2.400秒](../nagi-fullbody-new-art-v3-explain-midpoints-v1/art/explain-2400.png) | 72 | 66 | ExplainJoined47_120 |
| [2.500秒](../nagi-fullbody-new-art-v3-explain-midpoints-v1/art/explain-2500.png) | 75 | 69 | ExplainJoined47_123 |
| [2.600秒](../nagi-fullbody-new-art-v3-explain-midpoints-v1/art/explain-2600.png) | 78 | 72 | ExplainJoined47_126 |
| [2.700秒](../nagi-fullbody-new-art-v3-explain-midpoints-v1/art/explain-2700.png) | 81 | 75 | ExplainJoined47_129 |
| [2.800秒](../nagi-fullbody-new-art-v3-explain-midpoints-v1/art/explain-2800.png) | 84 | 78 | ParamNagiExplainArt84 |
| [2.900秒](../nagi-fullbody-new-art-v3-explain-midpoints-v1/art/explain-2900.png) | 87 | 81 | ParamNagiExplainArt87 |

## 確認範囲

フレーム番号は0始まり。通しのフレーム番号は動画の番号に99を加える。Cubism Coreで「説明」単体85コマと通し567コマを描画し、各60コマ、原画21時点すべてに変化を確認した。対象外のコマ、顔、足元、画面右の肩はv169と画素単位で一致した。単体の最終コマは開始時の待機姿勢と一致した。[検証記録](preview/verification.json)。ZIPとモデルの参照先を確認済み。Windows版VTube Studioでの実機再生は未確認。

## 再生成

1. v169の編集素材と通し確認用RGB、Python、NumPy、Pillow、OpenCV、JDK 17以降、Cubism 5.3、FFmpegを用意する。
2. `python source/prepare.py <v169作業先> <v170作業先> <JDKのbin>` を実行し、[共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1) に `-BuildDirectory <v170作業先> -Javac <javac.exe>` を渡す。編集用CMO3は作業先に保存する。
3. `python source/verify.py <v169作業先> <v170作業先> <Cubismのapp>` で検証と梱包を行い、PowerShellで `./source/compare.ps1 <v169作業先> <v170作業先>` を実行する。

原画・モデル・映像は瀬尾凪 / こまいろ日和（Komairo Hiyori） / [CC BY 4.0](../../LICENSE.md)。生成AIを使用した中間原画を加工して使用。音声は含まない。
