# 瀬尾凪 全身原画v3 表情・追従 v136

[v135](../nagi-fullbody-new-art-v3-tracking-v135/)を保全し、「あいさつ」の戻りでひじ内側の袖地に残った淡い境目の残差をさらに整えた開発版。

[原画と修正前後の6コマ拡大比較](preview/elbow-fabric-comparison.jpg) · [波音リツ音声付き通し比較（左 v135、右 v136）](preview/v135-v136-wave-ritsu.mp4) · [SDK 5.0ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v136.model3.json) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v136-VTS.zip)

## 調整

[1.900秒の位置合わせ済み原画F072](../nagi-fullbody-new-art-v3-tracking-v115/art-fit/registered/f072.png)と照合した。1.867〜2.033秒の袖地の境目を追い、両脇の布の色からなだらかな濃淡を補った。髪側と輪郭から距離を取り、袖地のRGBだけを補正した。1.900秒を中心に、範囲を確認しながら各色を最大6階調調整した。[素材別の補正範囲](preview/edits.json)

## 検証

Cubism Coreで567コマを比較した。1.900秒の袖地の境目は、両脇の布に対する平均の明暗差が8ビット階調で1.10から0.23に減った。毛束の暗部マスクは補正したコマで一致し、1.700〜1.900秒の肩・ひじ・手首の測定位置も一致した。[濃淡と関節位置の測定値](preview/elbow-fabric-verification.json)

同じ画角の比較動画は、待機姿勢から動作後に待機へ戻るまでの3.50秒。波音リツの同じ音声を使用した。VTube Studioでの再生は未確認。[描画と音声の照合結果](preview/verification.json)

## 再生成

1. [v135の再生成手順](../nagi-fullbody-new-art-v3-tracking-v135/#再生成)で編集用素材、ランタイム、`compare/continuity-v135.rgb` とCSVを用意する。
2. `python source/prepare_v136.py <v135作業先> <v136作業先> <v136成果物先>` を実行する。
3. [共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)に `-BuildDirectory <v136作業先>` と `-Javac <javac.exe>` を渡す。
4. `python source/verify_v136.py <v135/runtime> <v135作業先> <v136作業先> <v136成果物先> <承認済みWAV> <Cubismのapp>` でランタイム、ZIP、動画を生成する。
5. `python source/compare_elbow_fabric.py <v135作業先> <v136作業先> <位置合わせ済みF072のPNG> <v136成果物先/preview>` で拡大比較を生成する。

映像・原画は瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。
