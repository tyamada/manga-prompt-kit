# 瀬尾凪 全身原画v3 表情・追従 v150

[v149](../nagi-fullbody-new-art-v3-tracking-v149/)を保全し、「あいさつ」の戻りで待機に戻る途中で袖地に残った線を整えた開発版。

[原画と修正前後の拡大比較](preview/return-sleeve-comparison.jpg) · [波音リツ音声付き通し比較（左 v149、右 v150）](preview/v149-v150-wave-ritsu.mp4) · [SDK 5.0ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v150.model3.json) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v150-VTS.zip)

## 調整

2.300秒と2.500秒の原画、および2.333〜2.433秒の描画を照合した。2.333秒では袖が髪の前を通る途中の輪郭が見え、2.367〜2.400秒では袖地の内側に離れた暗い点が残る。袖と髪の外形を保ち、袖地の内側に残った点の色を調整した。[補正コマ](preview/edits.json)

## 検証

Cubism Coreで567コマを比較した。変更は2.367秒と2.400秒の2コマの袖地に収まった。点の中心の赤成分は8ビット階調で2.367秒が157から172、2.400秒が203から209になった。既に調整した線の明暗差と、1.867秒、1.900秒、2.500秒の描画はv149と一致した。2.333秒から2.367秒にかけての輪郭の変化は、袖と髪の重なりとして残した。[袖地の測定値](preview/return-sleeve-verification.json)

比較動画は同じ画角と波音リツの採用音声を使用し、待機へ戻るまでの3.50秒を収録した。VTube Studioでの再生は未確認。[描画と音声の照合結果](preview/verification.json)

## 再生成

1. [v149の再生成手順](../nagi-fullbody-new-art-v3-tracking-v149/#再生成)で編集用素材、ランタイム、`compare/continuity-v149.rgb` とCSVを用意する。
2. `python source/prepare_v150.py <v149作業先> <v150作業先> <v150成果物先>` を実行する。
3. [共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)に `-BuildDirectory <v150作業先>` と `-Javac <javac.exe>` を渡す。
4. `python source/verify_v150.py <v149/runtime> <v149作業先> <v150作業先> <v150成果物先> <承認済みWAV> <Cubismのapp>` でランタイム、ZIP、動画を生成する。
5. `python source/compare_return_sleeve.py <v149作業先> <v150作業先> <位置合わせ済みF084のPNG> <位置合わせ済みF090のPNG> <v150成果物先/preview>` で拡大比較を生成する。

映像・原画は瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。
