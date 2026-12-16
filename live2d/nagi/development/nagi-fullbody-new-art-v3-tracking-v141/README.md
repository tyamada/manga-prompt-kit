# 瀬尾凪 全身原画v3 表情・追従 v141

[v140](../nagi-fullbody-new-art-v3-tracking-v140/)を保全し、「あいさつ」の戻りでひじ内側の袖地に残った淡い境目の残差をさらに整えた開発版。

[原画と修正前後の6コマ拡大比較](preview/elbow-fabric-comparison.jpg) · [波音リツ音声付き通し比較（左 v140、右 v141）](preview/v140-v141-wave-ritsu.mp4) · [SDK 5.0ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v141.model3.json) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v141-VTS.zip)

## 調整

1.900秒の直前を確認し、1.867秒のひじ内側に残った筋の中心に絞って補正した。袖地の近傍の色を使い、毛束との境界から離れた布のRGBだけを調整した。[1.900秒の位置合わせ済み原画F072](../nagi-fullbody-new-art-v3-tracking-v115/art-fit/registered/f072.png)を袖地の基準として使用した。1.867秒と同時刻の原画はない。[素材別の補正範囲](preview/edits.json)

## 検証

Cubism Coreで567コマを比較した。1.867秒の筋と周囲の袖地との平均明暗差は、8ビット階調で0.94から0.25に減った。描画差が出たのは1.867秒の袖地のみ。毛束の暗部マスクと肩・ひじ・手首の測定位置は一致した。[濃淡と関節位置の測定値](preview/elbow-fabric-verification.json)

比較動画は待機姿勢から動作後に待機へ戻るまでの3.50秒。同じ画角と波音リツの採用音声を使用した。VTube Studioでの再生は未確認。[描画と音声の照合結果](preview/verification.json)

## 再生成

1. [v140の再生成手順](../nagi-fullbody-new-art-v3-tracking-v140/#再生成)で編集用素材、ランタイム、`compare/continuity-v140.rgb` とCSVを用意する。
2. `python source/prepare_v141.py <v140作業先> <v141作業先> <v141成果物先>` を実行する。
3. [共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)に `-BuildDirectory <v141作業先>` と `-Javac <javac.exe>` を渡す。
4. `python source/verify_v141.py <v140/runtime> <v140作業先> <v141作業先> <v141成果物先> <承認済みWAV> <Cubismのapp>` でランタイム、ZIP、動画を生成する。
5. `python source/compare_elbow_fabric.py <v140作業先> <v141作業先> <位置合わせ済みF072のPNG> <v141成果物先/preview>` で拡大比較を生成する。

映像・原画は瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。
