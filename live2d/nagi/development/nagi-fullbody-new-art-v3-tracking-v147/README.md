# 瀬尾凪 全身原画v3 表情・追従 v147

[v146](../nagi-fullbody-new-art-v3-tracking-v146/)を保全し、「あいさつ」の戻りで待機に戻る途中で袖地に残った線を整えた開発版。

[原画と修正前後の拡大比較](preview/return-sleeve-comparison.jpg) · [波音リツ音声付き通し比較（左 v146、右 v147）](preview/v146-v147-wave-ritsu.mp4) · [SDK 5.0ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v147.model3.json) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v147-VTS.zip)

## 調整

2.400秒付近の袖地の細い線を、2.300秒と2.500秒の位置合わせ済み原画で確認した。2.367秒と2.400秒を中心に、2.367〜2.467秒の袖地に残る濃淡を調整して、線が薄れる過程をなだらかにした。2.400秒には同時刻の原画がないため、前後の原画を比較に使用した。[補正コマ](preview/edits.json)

## 検証

Cubism Coreで567コマを比較した。2.400秒の線と周囲の袖地との平均明暗差は、8ビット階調で20.07から9.50に減った。前後6コマの明暗差の最大変化幅も27.29から17.57に縮まった。1.867秒、1.900秒、2.500秒の描画はv146と一致した。[袖地の測定値](preview/return-sleeve-verification.json)

比較動画は同じ画角と波音リツの採用音声を使用し、待機へ戻るまでの3.50秒を収録した。VTube Studioでの再生は未確認。[描画と音声の照合結果](preview/verification.json)

## 再生成

1. [v146の再生成手順](../nagi-fullbody-new-art-v3-tracking-v146/#再生成)で編集用素材、ランタイム、`compare/continuity-v146.rgb` とCSVを用意する。
2. `python source/prepare_v147.py <v146作業先> <v147作業先> <v147成果物先>` を実行する。
3. [共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)に `-BuildDirectory <v147作業先>` と `-Javac <javac.exe>` を渡す。
4. `python source/verify_v147.py <v146/runtime> <v146作業先> <v147作業先> <v147成果物先> <承認済みWAV> <Cubismのapp>` でランタイム、ZIP、動画を生成する。
5. `python source/compare_return_sleeve.py <v146作業先> <v147作業先> <位置合わせ済みF084のPNG> <位置合わせ済みF090のPNG> <v147成果物先/preview>` で拡大比較を生成する。

映像・原画は瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。
