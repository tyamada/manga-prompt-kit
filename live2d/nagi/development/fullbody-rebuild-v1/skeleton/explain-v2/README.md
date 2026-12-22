# 瀬尾凪「説明」全身3D骨格モーション v2

[5方向で再生・v1と比較](index.html) ／ [Blender 5.3](Explain-v2.blend) ／ [時系列・局所回転](motion.json) ／ [v1](../explain-v1/README.md) ／ [原画v3](../../artwork/explain-v3/README.md) ／ [共通骨格v6](../common-v6/README.md) ／ [計画書](../../../../docs/fullbody-phase3-bone-rebuild-v1.md)

比較画面をチェックアウト内で開き、原画IDと表示範囲を選択。「v1も重ねる」で旧骨格を橙の破線で表示する。朱色は読取幅外。停止中は原画のあるフレームを5方向で確認できる。再生中と補間フレームでは骨格だけを表示。

## 変更と再検証

30 fps、動作内F0〜84。F84は2.800秒の復帰端点。身長169 cmを930 pxに換算。本人右・上・前が正で、Blenderでは右・前・上の順、m単位。全109骨×85姿勢の9,265区間を保存後に再検査した。共通骨格v6との最大骨長差は0.00002188 cm。待機F0・F84と説明F25の全点を固定し、保存後の最大位置差0.000138 px。固定3姿勢の採点410件は全て幅内。踵と母趾球の最大移動は0.00018 px未満。膝は両脚とも前側を維持。

| 修正箇所 | v1 | v2 |
|---|---:|---:|
| F17〜22 右掌の最大局所回転（度/コマ） | 17.68 | 13.03 |
| 同区間の骨軸まわりの最大ひねり（度/コマ） | 14.52 | 8.94 |
| F23〜27 右手首の最大投影差（px） | 19.13 | 17.62 |
| 同区間の右中指先の最大投影差（px） | 28.94 | 26.47 |
| F26 右中指先の二階差（px/コマ²） | 14.76 | 13.16 |
| F32〜37 右手首の最大投影差（px） | 17.21 | 15.05 |
| 同区間の右中指先の最大投影差（px） | 20.68 | 15.72 |
| 同区間の右中指先の最大二階差（px/コマ²） | 10.78 | 10.01 |
| 左手首・左中指先・左足首の幅外件数 | 47・76・23 | 42・67・5 |

- v1の推定を初期値として、肩帯から手首の骨方向、掌と指の向きを時系列で同時に調整した。骨方向は正規化し、手指は掌と一体で回転。手指個別の屈伸はv1に準拠。掌の横幅を結ぶベクトルの変化、投影距離、位置と補正角の二階差を抑えた。両足は踵と母趾球を結ぶ軸まわりに小さく回し、股関節と足首から両骨長を満たす膝を再計算した。
- 原画ファイルのハッシュを照合し、v1と同じ観察点と判定幅を使用。右腕と足首は左前45度を推定から除外。左腕は5方向の食い違いを考慮し、左前45度の偶数フレームも利用した。固定姿勢を除く同方向の奇数フレーム315件では幅外24 → 20件。追加4方向は同じ推定資料を共有しており独立した実測ではない。
- 32時刻34組の170図に全110点を投影。顔・首の正面表示補正をv1から維持。18,700投影中3,238件を位置採点し、平均差3.57 → 3.48 px、中央値は両版とも約2.56 px。幅外433 → 379件。未採点15,462件は床原点・補助点・遮蔽・読取値の未確定など。床を除く18,530点中402点では7×7 px域に前景色が検出されなかった。前景の一致は関節中心を保証しない。

## 残る差

F23の正面原画2種で右中指先に横46 pxの違いがあり、同じ1姿勢で両方に一致させることはできない。N0133の右前45度は28.94 → 26.47 px、N0140の正面は22.61 → 24.92 px。F25直後の減速も残る。F32〜37で右手首の最大二階差は3.77 → 3.91 px/コマ²。全体で掌の回転が最も大きいのはF31（1.033秒）の14.65度。左側面の幅外は113 → 122件、全方向の左掌は41 → 44件。角度制限が未設定のため、解剖学的な可動域は未判定。リグ用の確定骨格としての採用は保留する。

## 全時刻の5方向比較

秒数はv2、IDはv1の画像。左右は本人基準。正は右、負は左。通しの時刻は3.5秒加算。同時刻の原画は同一骨格で個別に採点した。

| 動作内秒 | 原画 | 採点 | 幅外 v1 → v2 | 最大差 px v1 → v2 | v2最大差 |
|---:|---|---:|---:|---:|---|
| [0.000](preview/F000-N0278.jpg) | [N0278](../explain-v1/preview/F000-N0278.jpg) | 140 | 0 → 0 | 9.85 → 9.85 | shoulder.R（-45°） |
| [0.100](preview/F003-N0020.jpg) | [N0020](../explain-v1/preview/F003-N0020.jpg) | 87 | 11 → 12 | 15.6 → 14.01 | shoulder.L（45°） |
| [0.200](preview/F006-N0021.jpg) | [N0021](../explain-v1/preview/F006-N0021.jpg) | 91 | 14 → 17 | 13.68 → 11.6 | shoulder.L（45°） |
| [0.267](preview/F008-N0022.jpg) | [N0022](../explain-v1/preview/F008-N0022.jpg) | 89 | 15 → 15 | 13.83 → 13.83 | hip.R（90°） |
| [0.367](preview/F011-N0023.jpg) | [N0023](../explain-v1/preview/F011-N0023.jpg) | 88 | 15 → 7 | 12.66 → 12.66 | hip.R（90°） |
| [0.467](preview/F014-N0274.jpg) | [N0274](../explain-v1/preview/F014-N0274.jpg) | 91 | 14 → 10 | 15.22 → 15.22 | pelvis（90°） |
| [0.567](preview/F017-N0024.jpg) | [N0024](../explain-v1/preview/F017-N0024.jpg) | 90 | 14 → 11 | 17.96 → 17.96 | lumbar（90°） |
| [0.667](preview/F020-N0132.jpg) | [N0132](../explain-v1/preview/F020-N0132.jpg) | 93 | 12 → 9 | 12.82 → 12.82 | lumbar（90°） |
| [0.767](preview/F023-N0140.jpg) | [N0140](../explain-v1/preview/F023-N0140.jpg) | 94 | 24 → 22 | 22.61 → 24.92 | middleTip.R（0°） |
| [0.767](preview/F023-N0133.jpg) | [N0133](../explain-v1/preview/F023-N0133.jpg) | 95 | 15 → 14 | 28.93 → 26.47 | middleTip.R（45°） |
| [0.833](preview/F025-N0275.jpg) | [N0275](../explain-v1/preview/F025-N0275.jpg) | 130 | 0 → 0 | 9.88 → 9.88 | chest（-45°） |
| [0.900](preview/F027-N0134.jpg) | [N0134](../explain-v1/preview/F027-N0134.jpg) | 96 | 17 → 15 | 18.94 → 22.89 | middleTip.R（45°） |
| [1.000](preview/F030-N0025.jpg) | [N0025](../explain-v1/preview/F030-N0025.jpg) | 86 | 14 → 12 | 14.59 → 13.87 | middleTip.L（0°） |
| [1.067](preview/F032-N0135.jpg) | [N0135](../explain-v1/preview/F032-N0135.jpg) | 95 | 17 → 16 | 17.53 → 15.72 | middleTip.R（90°） |
| [1.133](preview/F034-N0026.jpg) | [N0026](../explain-v1/preview/F034-N0026.jpg) | 93 | 14 → 11 | 12.7 → 11.62 | wrist.L（0°） |
| [1.200](preview/F036-N0276.jpg) | [N0276](../explain-v1/preview/F036-N0276.jpg) | 95 | 14 → 10 | 20.3 → 14.7 | middleTip.R（0°） |
| [1.200](preview/F036-N0141.jpg) | [N0141](../explain-v1/preview/F036-N0141.jpg) | 94 | 19 → 18 | 20.68 → 15.16 | lumbar（45°） |
| [1.233](preview/F037-N0136.jpg) | [N0136](../explain-v1/preview/F037-N0136.jpg) | 95 | 18 → 17 | 17.21 → 15.05 | wrist.R（0°） |
| [1.333](preview/F040-N0027.jpg) | [N0027](../explain-v1/preview/F040-N0027.jpg) | 92 | 11 → 9 | 12.55 → 12.89 | middleTip.L（0°） |
| [1.433](preview/F043-N0028.jpg) | [N0028](../explain-v1/preview/F043-N0028.jpg) | 94 | 14 → 11 | 13.67 → 13.22 | middleTip.L（0°） |
| [1.533](preview/F046-N0029.jpg) | [N0029](../explain-v1/preview/F046-N0029.jpg) | 92 | 12 → 9 | 13.62 → 13.18 | middleTip.L（0°） |
| [1.633](preview/F049-N0030.jpg) | [N0030](../explain-v1/preview/F049-N0030.jpg) | 91 | 12 → 11 | 13.09 → 12.4 | middleTip.L（0°） |
| [1.700](preview/F051-N0031.jpg) | [N0031](../explain-v1/preview/F051-N0031.jpg) | 93 | 14 → 12 | 13.67 → 12.94 | middleTip.L（0°） |
| [1.800](preview/F054-N0032.jpg) | [N0032](../explain-v1/preview/F054-N0032.jpg) | 91 | 11 → 9 | 13.48 → 13.22 | middleTip.L（0°） |
| [1.900](preview/F057-N0033.jpg) | [N0033](../explain-v1/preview/F057-N0033.jpg) | 94 | 12 → 11 | 13.65 → 13.65 | lumbar（90°） |
| [2.000](preview/F060-N0034.jpg) | [N0034](../explain-v1/preview/F060-N0034.jpg) | 90 | 13 → 11 | 14.67 → 14.56 | middleTip.L（0°） |
| [2.100](preview/F063-N0277.jpg) | [N0277](../explain-v1/preview/F063-N0277.jpg) | 91 | 7 → 5 | 10.5 → 10.24 | palm.L（-90°） |
| [2.200](preview/F066-N0035.jpg) | [N0035](../explain-v1/preview/F066-N0035.jpg) | 88 | 17 → 14 | 18.09 → 18.09 | lumbar（90°） |
| [2.300](preview/F069-N0036.jpg) | [N0036](../explain-v1/preview/F069-N0036.jpg) | 87 | 11 → 7 | 10.52 → 10.52 | lumbar（90°） |
| [2.400](preview/F072-N0037.jpg) | [N0037](../explain-v1/preview/F072-N0037.jpg) | 88 | 17 → 13 | 13.59 → 13.59 | hip.R（90°） |
| [2.500](preview/F075-N0038.jpg) | [N0038](../explain-v1/preview/F075-N0038.jpg) | 88 | 14 → 15 | 12.85 → 11.37 | shoulder.L（45°） |
| [2.600](preview/F078-N0039.jpg) | [N0039](../explain-v1/preview/F078-N0039.jpg) | 87 | 10 → 14 | 14.24 → 12.33 | shoulder.L（45°） |
| [2.700](preview/F081-N0040.jpg) | [N0040](../explain-v1/preview/F081-N0040.jpg) | 90 | 11 → 12 | 15.7 → 14.22 | shoulder.L（45°） |
| [2.800](preview/F084-N0278.jpg) | [N0278](../explain-v1/preview/F084-N0278.jpg) | 140 | 0 → 0 | 9.85 → 9.85 | shoulder.R（-45°） |

[比較集計](comparison.csv) ／ [区間別最大値](peaks.csv) ／ [全投影](projection.csv) ／ [関節別](summary.csv) ／ [全コマの骨長・速度・加速度・回転](continuity.csv) ／ [接地・屈曲・傾斜](limbs.csv) ／ [前景確認](support.csv)

速度は前コマからの3D移動距離。二階差は移動ベクトルの差で、3コマ中最後のフレームに記録した。F0の速度とF0・F1の二階差は集計用の0。v1とv2の比較条件を固定するため、観察点にはv1の observed.csv と同じものを使用。measure.py は抽出手順の控え。Blender 5.3、PowerShell 7、Python 3でこのフォルダーから再出力する。

    blender -b --factory-startup --python-exit-code 1 -P solve.py
    blender -b --factory-startup --python-exit-code 1 -P audit.py
    blender -b --factory-startup --python-exit-code 1 -P check.py
    pwsh -NoProfile -File contact.ps1
    python compare.py

瀬尾凪 ／ © 2026 こまいろ日和・校内くらし試作部 ／ [CC BY 4.0](../../../../LICENSE.md)。全身原画v3系、追加原画v3、共通3D骨格v6と説明モーションv1に基づく改訂。
