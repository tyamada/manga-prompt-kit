# 三輪くるみ 全身原画版 v7（開発用）

このページは制作時の記録です。比較動画と検証資料を掲載しています。 当時の配布用ZIP・編集原本に関する記述は制作時点のものです。

[全身原画版 v6](../illustration-fullbody-v6/README.md)（`2d2bba471b9ca3a65a0d2824c0e36b123fe1245e`）から胸元と腰を修正しました。左右4姿勢の顎下・襟・リボンを使い、採用の全身立ち絵に由来するブラウスの下半分を前立ての両縁に合わせ、裾まで一続きの画像にしています。左右向きではこのブラウスが表示されます。スカートのメッシュを細分化し、袖と裾は共通の胴体変形に追従します。

## 検証結果

Cubism Coreで、正面と左右4姿勢に胴体Z 0°・−8°・＋8°を組み合わせた15通りを確認しました。−8°で生じていた裾とスカートの間の透過領域は、測定した腰の中央領域で0画素になりました。待機、片目閉じと開口、おじぎ、右腕の代表ポーズで、腰より上の描画がv6と一致しました。追加で胴体Zを2°刻みで検証し、−8°〜＋8°では同領域に透過画素がありませんでした。−10°では縮小計測上で微小な透過が残ります。左右向きの原画は段階的に切り替わります。

| 成果物 | 内容 |
| --- | --- |
| [v6とv7の比較動画](preview/kurumi-v7-blouse-waist-comparison.mp4) | 約6秒から胴を左右に傾けて比較 |
| [胴体Z 0°](verification/neck-seam-z+0.jpg) · [−8°](verification/neck-seam-z-8.jpg) · [＋8°](verification/neck-seam-z+8.jpg) | 左右4姿勢の胸元と腰 |
| 編集用CMO3 · 分割PSD | 編集データ |
| 導入用ZIP · model3.json | SDK 5.0ランタイム |
| [Cubism Core検証](verification/neck-seam-core.json) · [利用条件](../illustration-fullbody-history-license.md) | 計測とクレジット |

VTube StudioではZIPを展開し、`kurumi-illustration-v7` を Live2DModels に置きます。左右向き・おじぎ・紹介モーションと表情にはv6と同じファイルを使用しています。

MacのSteam版VTube Studio 1.35.10で読み込み、左右向き・おじぎ・紹介の3モーションを通し再生しました。[実機検証](verification/native-check.json) · [パラメータ記録](verification/native-playback.csv)
