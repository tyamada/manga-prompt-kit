# すみれ全身3Dボーン版 v2 動作の真横・斜め原画

比較元は `1f084200`。すみれv2の正面原画と既存の動作を参照し、7姿勢を真横と斜め約45°で描いた。制作資料は原画7枚と、画角・靴底を登録した14面。掌返しは動作する右腕が手前に見える側、ほかの動作は画面左を向く側を採用した。

| 動作 | 追加した原画 |
| --- | --- |
| 掌返し | [返す途中](art/motion-views/palm-turn.png) ／ [掌を上に向けた決め姿勢](art/motion-views/palm-present.png) |
| おじぎ | [入り](art/motion-views/bow-entry.png) ／ [最深部](art/motion-views/bow-deep.png) ／ [起き上がり](art/motion-views/bow-rise.png) |
| 重心移動 | [画面左へ](art/motion-views/shift-screen-left.png) ／ [画面右へ](art/motion-views/shift-screen-right.png) |

[床線を揃えた横・斜めの原画一覧](verification/motion-view-art.jpg) ／ [作画指示](art/motion-views/prompts.md) ／ [画像上の関節座標](verification/motion-view-landmarks.csv)

## ボーンに反映した前後関係

座標のZ正は身体の前方。位置は生成原画上の読み取り点で、輪郭に隠れた関節は推定。両画角は作画上の独立した参照のため、透視や衣装の見え方が完全には一致しない。

- **掌返し**。真横と斜めで共通する、二の腕・前腕・掌が順に前へ出る向きを採用した。骨長と手の画面内余白を保ちながら、決め姿勢で前方へ、肩→肘41.0 px、肘→手首103.4 px、手首→掌20.5 pxの奥行きを割り当てた。掌の長軸を正面に再投影し、5指の骨格を掌に追従させた。指先の個別の曲げ角は推定のまま。描画は既存の手の中間画を使う。斜め原画では手の突き出しがボーンの斜め投影より長く描かれている。[右腕・掌・指の3D座標](verification/palm-motion-bones-3d.csv)
- **おじぎ**。肩・首から骨盤への軸を横と斜めで確認し、入り・起き上がりの前傾量、深い礼の胸郭角、骨盤の後退、腕の後傾を補正した。決め姿勢の胸郭は41.0°→41.9°。既存の裾・太腿の構成と中間原画の切り替えを使う。
- **重心移動**。真横の腰と足首を参照し、左右の決め姿勢で骨盤を約4.9 px前方へ移した。既存の左右32 pxの移動と、足首を目標とする膝の解法を引き継いだ。

[原画に重ねたボーンの横・斜め投影](verification/motion-view-bone-projections.jpg) ／ [採用した計算値](source/motion-view-calibration.json)

掌返しは、その後に[斜め45°での前腕の突き出しを再調整](palm-view-fit-review.md)した。

## Core確認

全身の24 fpsで、おじぎと左右移動205コマ、掌返し109コマを修正前後で比較した。靴底領域のRGB差は全コマ0画素。どちらのモーションも終了時の全身が冒頭の待機と一致した。モーションファイルは同じ。掌返しの8キーで、二の腕から指先までの親子ボーン長の最大誤差は0.000001 px未満だった。

横・斜めの図は原画とボーンの比較用。書き出したCubismモデルは既存の正面画角で確認した。Viewer、VTube Studio、Editor画面での再生と、指の独立操作は未確認。

[全身の修正前後](verification/motion-view-core-before-after.jpg) ／ [おじぎ・重心移動の試写](verification/fullbody-contact-review.mp4) ／ [掌返しの試写](verification/palm-presentation.mp4) ／ [検証集計](verification/motion-view-results.json) ／ [編集用CMO3](source/sumire-3d-bone-v2.cmo3) ／ [ランタイム](runtime/sumire-3d-bone-v2.model3.json)
