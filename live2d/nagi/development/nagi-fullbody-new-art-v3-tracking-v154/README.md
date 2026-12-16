# 瀬尾凪 全身原画v3 表情・追従 v154

[v153](../nagi-fullbody-new-art-v3-tracking-v153/)を保全し、「説明」の0.833秒付近でひじ下の毛束の分かれ目を整えた開発版です。[v153と原画の比較記録](../nagi-fullbody-new-art-v3-tracking-v150/explain-audit/)

[原画「説明02」との重ね合わせ](preview/explain02-v153-v154-overlay.jpg) · [波音リツ音声付き比較（左 v153、右 v154）](preview/v153-v154-explain-wave-ritsu.mp4) · [SDK 5.0ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v154.model3.json) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v154-VTS.zip)

## 調整と検証

原画「説明02」では、袖から伸びる画面左の二つの毛先がv153よりスカートに近い位置にありました。0.733〜0.967秒の8コマで、毛束のつながりを保ちながら、分かれ目と毛先をスカート側へ寄せました。0.833秒で調整を最も強くし、その前後で段階的になじませています。

Cubism Coreで単体85コマと通し567コマを比較し、変更範囲が対象8コマのひじ下に収まることを確認しました。指と足の接地、動き出し・待機復帰はv153の描画と一致しています。

0.833秒の原画との輪郭距離は、95パーセンタイルで10.77 pxから7.81 pxに縮まりました。調整区間の毛束周辺で隣接コマ間の平均RGB差の最大値は33.41から27.76に減りました。陰影も形に合わせ直しましたが、原画と重なる範囲の平均RGB差は、形の調整前の35.00に対し37.99で、色と描線に差が残ります。[測定値](preview/verification.json)

比較動画は採用シナリオの3.300〜6.600秒を同じ画角・音声で収録しました。v154のVTube Studio再生は未確認です。

## 再生成

1. [v153の再生成手順](../nagi-fullbody-new-art-v3-tracking-v153/#再生成)で編集素材と通し・単体の描画を用意します。
2. `python source/prepare_v154.py <v153作業先> <v154作業先> <v154成果物先>` を実行します。
3. [共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)に `-BuildDirectory <v154作業先>` と `-Javac <javac.exe>` を渡します。
4. `python source/verify_v154.py <v153/runtime> <v154作業先> <v154成果物先> <v153単体描画RGB> <v153通し描画RGB> <承認済みWAV> <Cubismのapp>` でランタイム、ZIP、比較資料を生成します。

原画・モデルは瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。
