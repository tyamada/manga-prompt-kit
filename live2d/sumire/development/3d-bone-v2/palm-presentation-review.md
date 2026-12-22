# すみれ全身3Dボーン版 v2 右手の掌返し

制作計画の試作順に沿い、既存のおじぎと重心移動に続いて、右手のひらを返して紹介する動作を追加した。比較元は `baae2c70`。すみれv2の正面待機を参照して[紹介姿勢の全身原画](art/palm-present-raw.png)を新規作画し、掌と指の絵を手首の位置で登録した。既存の上腕袖・前腕袖・カフスは肩、肘、手首で変形する。

| ID | 既定値 | 検証モーションでの使い方 |
| --- | ---: | --- |
| `ParamGesturePresent` | 0 | 0〜1。腕を上げ、手首を返して掌を見せ、0へ戻す。 |

待機、肘を曲げる途中、回転、掌を上に向けた保持、待機への戻りを4.5秒の単独モーションにした。モデルの `Present` グループから再生できる。前腕は奥行き方向に向けて正面投影を短くする。手が側面を向いた狭い姿勢を境に、待機の手と新しく切り出した掌を切り替える。指は一枚の絵の中でまとめて動く。

[全身の試写](verification/palm-presentation.mp4) ／ [全身のコマ画像](verification/palm-presentation-frames.jpg) ／ [入りと戻りの袖口拡大](verification/palm-presentation-wrist.jpg) ／ [新規原画とリグの決め姿勢](verification/palm-presentation-art-comparison.jpg)

入りと戻りの指先・袖口を再調整した。[輪郭の修正前後と確認結果](palm-contour-review.md)

## 再生確認

Cubism Coreで512×1024、24 fps、終点込み109コマ。肩口、上腕袖と前腕袖、カフスと手首をコマ送りで確認した。画面左端から手まで最小20 px。動作の前後で待機姿勢は全身のRGB差0画素だった。既存のおじぎと重心移動は同じ条件で205コマを比較し、修正前とのRGB差0画素だった。

初回版の240 Hz・1,081点で、靴・左袖・胸のメッシュ頂点は差0 px。手は24 fpsで1枚ずつ表示された。Cubism Editor 5.3.05のライブラリで、34デフォーマ・42 ArtMeshのCMO3の再読み込みとSDK 5.0への書き出しを確認した。修正版の測定は[輪郭の検証記録](palm-contour-review.md)を参照。Viewer、VTube Studio、Cubism Editor画面での再生、おじぎや重心移動と同時の入力、指の独立操作は未確認。

[編集用CMO3](source/sumire-3d-bone-v2.cmo3) ／ [分割PSD](source/sumire-3d-bone-v2.psd) ／ [ランタイム](runtime/sumire-3d-bone-v2.model3.json) ／ [モーション](runtime/palm-presentation.motion3.json) ／ [計測結果](verification/palm-presentation-results.json)

再生成は[既存の手順](production.md#再生成)を使用する。右腕の投影と掌の切り出しは[palm_gesture.py](source/palm_gesture.py)。
