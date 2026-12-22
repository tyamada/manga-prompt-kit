# すみれ全身3Dボーン版 v2 腕の独立操作

基準版は `3256e341`。左右それぞれで、肩→肘→手首→指の付け根の親子構成を追加した。既存の3D骨格から関節を正面へ投影し、おじぎ・重心移動・掌返しの各キーに合わせて支点を動かす。上腕袖、前腕袖、カフス、掌、指先をそれぞれ対応するデフォーマに接続した。カフスは前腕に追従し、掌と指先の支点は袖口にある手首と共有する。

各IDの末尾は右が `R`、左が `L`。推奨入力は−1〜+1、既定値0。調整角は正面画面内の回転量。

| ID | 最大調整角 | 動く部位 |
| --- | ---: | --- |
| `ParamUpperArmR` / `ParamUpperArmL` | ±7° | 肩を支点に腕全体 |
| `ParamForearmR` / `ParamForearmL` | ±8° | 肘を支点に前腕・袖口・手 |
| `ParamWristR` / `ParamWristL` | ±10° | 手首を支点に掌と指先 |
| `ParamFingerCurlR` / `ParamFingerCurlL` | ±8° | 指の付け根を支点に指先側 |

指先側は掌と分け、一まとまりで調整する。指一本ずつの曲げと開きは未実装。布と肌の接点には透明な切れ目が出にくいよう、元の輪郭内に重なりを拡張した。

この版の後、[左右の5指を一本ずつ曲げ伸ばしできるようにした](finger-articulation-review.md)。

## 掌返しのコマ送り

`Present` に4.5秒の調整済みモーションを割り当てた。右腕を出す途中で肘と手首の角度を調整し、指先を少し曲げ、決め姿勢で緩めてから待機へ戻す。`PresentBase` には従来の入力を保存した。

[全身の比較動画](verification/arm-articulation-comparison.mp4) ／ [全身のコマ送り](verification/arm-articulation-full.jpg) ／ [袖口・手首の拡大](verification/arm-articulation-cuff.jpg)

[正面の軸](verification/arm-articulation-front.jpg) ／ [横の原画と軸](verification/arm-articulation-side.jpg) ／ [斜め45°の原画と軸](verification/arm-articulation-45.jpg)

袖口はCoreの正面描画で、入り、保持、戻りを比較した。横と斜めでは、肩から中指先までのボーンを原画に投影し、手首の丸印でカフスの接続を照合した。正面で対応する原画がある保持姿勢は原画に重ねた。

## Coreの確認

- 8パラメータを、掌返しの入力0・0.62・1で正負の端まで単独操作した。計48条件で、上腕→前腕→手首→指先の順に下流だけが追従し、反対側の袖と靴の頂点は動かなかった。[単独入力CSV](verification/arm-control-isolation.csv)
- 掌返し109コマで靴底の修正前後のRGB差0画素。終了時の全身は冒頭の待機と画素単位で一致。240 Hz・1,081サンプルの靴頂点も差0 px。[240 Hzの測定](verification/arm-articulation-core.csv)
- おじぎと重心移動の205コマでも、靴底と待機復帰の差は0画素。従来描画との全身RGB差は1コマ最大3画素。元のモーション曲線、基準の3D骨格の座標、基準のワープキーは同一。[集計](verification/arm-articulation-results.json)

Cubism Editor 5.3.05のライブラリで50デフォーマ・115 ArtMeshのCMO3を再読み込みし、SDK 5.0に書き出した。Editor画面、Viewer、VTube Studioでの再生は未確認。

[編集用CMO3](source/sumire-3d-bone-v2.cmo3) ／ [分割PSD](source/sumire-3d-bone-v2.psd) ／ [ランタイム](runtime/sumire-3d-bone-v2.model3.json) ／ [再比較スクリプト](source/review_arm_articulation.py)
