# 瀬尾凪 全身原画v3 表情・追従 v159

[v158](../nagi-fullbody-new-art-v3-tracking-v158/)を保全し、「説明」の0.833秒付近で手の下に残った淡い跡を整えた開発版です。[新しい全身原画と生成記録](../nagi-fullbody-new-art-v3-tracking-v156/motion-art/) · [待機原画との位置合わせ](../nagi-fullbody-new-art-v3-tracking-v157/preview/explain-0833-idle-alignment.jpg)

[新規原画との重ね合わせ](preview/explain-0833-v158-v159-overlay.jpg) · [波音リツ音声付き通し比較（左 v158、右 v159）](preview/v158-v159-explain-wave-ritsu.mp4) · [SDK 5.0ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v159.model3.json) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v159-VTS.zip)

## 調整と検証

「説明」の0.800〜0.900秒の4コマで、小指の下に残った淡いにじみと、0.800秒で手首側へ短く伸びる跡を除きました。原画で背景になっている箇所と、元のセルに残った薄い肌色を照合し、対象の透明度を調整しました。

0.833秒に残っていた跡の周辺では、原画で背景となる画素の平均コントラストが8ビット階調で1.90から0.40に下がりました。背景との差が5階調を超える画素は11から4になり、小指の縁の近くには細かな差が残ります。今回の測定は小指直下に絞っており、v158の制作記録の測定範囲とは異なります。[測定値](preview/verification.json)

Cubism Coreで単体85コマと通し567コマを比較しました。指と袖口の保護範囲、ひじ下の毛先と足元はv158とピクセル単位で一致しています。比較動画では採用シナリオの3.300〜6.600秒を、待機に戻るまで同じ画角・音声で確認できます。v159のVTube Studio再生は未確認です。

## 再生成

1. [v158の再生成手順](../nagi-fullbody-new-art-v3-tracking-v158/#再生成)で編集素材と通し・単体の描画を用意します。
2. `python source/prepare_v159.py <v158作業先> <v159作業先> <v159成果物先>` を実行します。
3. [共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)に `-BuildDirectory <v159作業先>` と `-Javac <javac.exe>` を渡します。
4. `python source/verify_v159.py <v158/runtime> <v159作業先> <v159成果物先> <v158単体描画RGB> <v158通し描画RGB> <承認済みWAV> <Cubismのapp>` でランタイム、ZIP、比較資料を生成します。

原画・モデルは瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。
