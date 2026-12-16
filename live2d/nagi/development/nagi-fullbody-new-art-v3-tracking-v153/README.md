# 瀬尾凪 全身原画v3 表情・追従 v153

[v152](../nagi-fullbody-new-art-v3-tracking-v152/)を保全し、「説明」の0.833秒付近でひじ下の毛束の陰影を整えた開発版です。[v152と原画の比較記録](../nagi-fullbody-new-art-v3-tracking-v150/explain-audit/)

[原画「説明02」との重ね合わせ](preview/explain02-v152-v153-overlay.jpg) · [波音リツ音声付き比較（左 v152、右 v153）](preview/v152-v153-explain-wave-ritsu.mp4) · [SDK 5.0ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v153.model3.json) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v153-VTS.zip)

## 調整と検証

原画「説明02」とv152の両方で髪に当たる範囲を確認し、0.767〜0.933秒の6コマで、ひじ下の毛束内部の明暗と描線を調整しました。髪のアルファ、指、袖口、腕の軌道はv152と同じです。

Cubism Coreで単体85コマと通し567コマを比較し、変更範囲が対象6コマの毛束内部に収まることを確認しました。0.833秒で原画とモデルの輪郭が重なる範囲の平均RGB差は、8ビット階調で37.62から35.00に減りました。輪郭の計測値、動き出しと待機復帰、足の接地はv152と一致しました。[測定値](preview/verification.json)

原画とモデルで毛束の外縁や分かれる位置には差が残ります。比較動画は採用シナリオの3.300〜6.600秒を同じ画角・音声で収録しました。v153のVTube Studio再生は未確認です。

## 再生成

1. [v152の再生成手順](../nagi-fullbody-new-art-v3-tracking-v152/#再生成)で編集素材と通し・単体の描画を用意します。
2. `python source/prepare_v153.py <v152作業先> <v153作業先> <v153成果物先>` を実行します。
3. [共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)に `-BuildDirectory <v153作業先>` と `-Javac <javac.exe>` を渡します。
4. `python source/verify_v153.py <v152/runtime> <v153作業先> <v153成果物先> <v152単体描画RGB> <v152通し描画RGB> <承認済みWAV> <Cubismのapp>` でランタイム、ZIP、比較資料を生成します。

原画・モデルは瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。
