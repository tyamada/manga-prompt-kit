# 瀬尾凪 全身原画v3 表情・追従 v144

[v143](../nagi-fullbody-new-art-v3-tracking-v143/)を保全し、「あいさつ」の戻りで待機に戻る途中で袖地に残った横線を整えた開発版。

[原画と修正前後の拡大比較](preview/return-sleeve-comparison.jpg) · [波音リツ音声付き通し比較（左 v143、右 v144）](preview/v143-v144-wave-ritsu.mp4) · [SDK 5.0ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v144.model3.json) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v144-VTS.zip)

## 調整

「あいさつ」の戻りを見直し、2.400〜2.533秒にひじ上の袖地に残った横線を、[2.500秒の位置合わせ済み原画F090](../nagi-fullbody-new-art-v3-tracking-v115/art-fit/registered/f090.png)と照合した。周囲の袖地の色を参照して横線の明暗差を小さくした。[補正コマ](preview/edits.json)

## 検証

Cubism Coreで567コマを比較した。2.500秒の横線と周囲の袖地との平均明暗差は、8ビット階調で24.25から1.25に減った。同時刻の原画は0.42。1.867秒と1.900秒の描画はv143と一致した。[袖地の測定値](preview/return-sleeve-verification.json)

比較動画は同じ画角と波音リツの採用音声を使用し、待機へ戻るまでの3.50秒を収録した。VTube Studioでの再生は未確認。[描画と音声の照合結果](preview/verification.json)

## 再生成

1. [v143の再生成手順](../nagi-fullbody-new-art-v3-tracking-v143/#再生成)で編集用素材、ランタイム、`compare/continuity-v143.rgb` とCSVを用意する。
2. `python source/prepare_v144.py <v143作業先> <v144作業先> <v144成果物先>` を実行する。
3. [共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)に `-BuildDirectory <v144作業先>` と `-Javac <javac.exe>` を渡す。
4. `python source/verify_v144.py <v143/runtime> <v143作業先> <v144作業先> <v144成果物先> <承認済みWAV> <Cubismのapp>` でランタイム、ZIP、動画を生成する。
5. `python source/compare_return_sleeve.py <v143作業先> <v144作業先> <位置合わせ済みF090のPNG> <v144成果物先/preview>` で拡大比較を生成する。

映像・原画は瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。
