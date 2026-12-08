# 三輪くるみ 全身原画版 v6（開発用）

このページは制作時の記録です。比較動画と検証資料を掲載しています。 当時の配布用ZIP・編集原本に関する記述は制作時点のものです。

[全身原画版 v5](../illustration-fullbody-v5/README.md)（`1f1e573c1a027d27e96d685a3d41f62d8c233aad`）を基に、左右向きの顎下・首・襟・肩口を修正しました。左右4姿勢それぞれの原画から、顔と首、襟、胸元のリボンを連続したパーツとして切り出しました。左右向きでは旧首と胴の下地を隠し、肩口とリボンより下の布を胴側の衣装へなじませています。顔・胸元・髪はv5と同じ胴体ワープに追従します。

## 確認結果

Cubism Coreで左右4姿勢に胴体Z 0°・−8°・＋8°を組み合わせた12通りを比較しました。新パーツの表示、元の首と胴の下地の非表示、胴体への追従を確認しました。旧リボンの色領域は、各サンプルで98%以上がほぼ不透明な新パーツに覆われました。待機、顔角度・片目閉じ・開口、右腕、おじぎの代表4フレームはv5と画素単位で一致しました。

左右向きの原画は段階的に切り替わります。大きく胴を傾けたとき、胸元から既存の衣装へつなぐ箇所に淡い布のしわが見えることがあります。

| 成果物 | 内容 |
| --- | --- |
| [v5とv6の比較動画](preview/kurumi-v6-neck-seam-comparison.mp4) | 6秒までは胴を正面に固定。6秒以降は左右に傾けて比較 |
| [胴体Z 0°](verification/neck-seam-z+0.jpg) · [−8°](verification/neck-seam-z-8.jpg) · [＋8°](verification/neck-seam-z+8.jpg) | 左右4姿勢の首元の比較 |
| 編集用CMO3 · 分割PSD | 編集データ |
| 導入用ZIP · model3.json | Cubism SDK 5.0ランタイム |
| [Cubism Core検証](verification/neck-seam-core.json) · 切り出しと配置 · [利用条件](../illustration-fullbody-history-license.md) | 計測、制作資料、クレジット |

VTube Studioに導入する場合は、ZIP内の `kurumi-illustration-v6` フォルダーを Live2DModels に置きます。`Head Turn`・`Bow`・`Illustration Introduction` のモーションと表情設定にはv5のファイルを使用しています。

MacのSteam版VTube Studio 1.35.10でモデルを読み込み、左右向き、おじぎ、紹介モーションの通し再生で各姿勢を確認しました。[実機検証](verification/native-check.json) · [再生ログ](verification/native-playback.csv)
