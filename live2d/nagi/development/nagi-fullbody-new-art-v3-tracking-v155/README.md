# 瀬尾凪 全身原画v3 表情・追従 v155

[v154](../nagi-fullbody-new-art-v3-tracking-v154/)を保全し、「説明」の0.833秒付近でひじ下の毛束の陰影と描線を整えた開発版です。[v154と原画の比較記録](../nagi-fullbody-new-art-v3-tracking-v150/explain-audit/)

[原画「説明02」との重ね合わせ](preview/explain02-v154-v155-overlay.jpg) · [波音リツ音声付き比較（左 v154、右 v155）](preview/v154-v155-explain-wave-ritsu.mp4) · [SDK 5.0ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v155.model3.json) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v155-VTS.zip)

## 調整と検証

「説明」0.833秒の原画「説明02」を基準に、0.733〜0.967秒の8コマを調整しました。v154の毛束の分かれ目と輪郭に沿い、原画とモデルで髪が重なる箇所の陰影と描線の色を近づけました。素材の透明度とモーションはv154と一致します。

Cubism Coreで単体85コマと通し567コマを比較しました。変更は対象8コマの毛束内部に収まり、0.833秒の毛束の輪郭指標はv154と一致しました。原画と重なる範囲の平均RGB差は8ビット階調で37.99から34.45に減りました。対象区間の毛束周辺で、隣接コマの平均RGB差の最大値も27.76から27.46に下がりました。[測定値](preview/verification.json)

指と袖口、足の接地、動き出しと待機復帰の描画は保っています。原画との毛束の形や描線の細さには差が残ります。動画は採用シナリオの3.300〜6.600秒を同じ画角と音声で収録しました。v155のVTube Studio再生は未確認です。

## 再生成

1. [v154の再生成手順](../nagi-fullbody-new-art-v3-tracking-v154/#再生成)で編集素材と通し・単体の描画を用意します。
2. `python source/prepare_v155.py <v154作業先> <v155作業先> <v155成果物先>` を実行します。
3. [共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)に `-BuildDirectory <v155作業先>` と `-Javac <javac.exe>` を渡します。
4. `python source/verify_v155.py <v154/runtime> <v155作業先> <v155成果物先> <v154単体描画RGB> <v154通し描画RGB> <承認済みWAV> <Cubismのapp>` でランタイム、ZIP、比較資料を生成します。

原画・モデルは瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。
