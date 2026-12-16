# 瀬尾凪 全身原画v3 表情・追従 v142

[v141](../nagi-fullbody-new-art-v3-tracking-v141/)を保全し、「あいさつ」の戻りでひじ内側の袖地に残った淡い境目の残差をさらに整えた開発版。

[原画と修正前後の6コマ拡大比較](preview/elbow-fabric-comparison.jpg) · [波音リツ音声付き通し比較（左 v141、右 v142）](preview/v141-v142-wave-ritsu.mp4) · [SDK 5.0ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v142.model3.json) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v142-VTS.zip)

## 調整

1.900秒の直前を確認し、1.867秒のひじ内側に残った筋の中心に絞って補正した。描画上で差が残った箇所を特定し、対応する袖地のテクスチャ3画素を各色3階調明るくした。[1.900秒の位置合わせ済み原画F072](../nagi-fullbody-new-art-v3-tracking-v115/art-fit/registered/f072.png)を袖地の基準として使用した。1.867秒と同時刻の原画はない。[素材別の補正範囲](preview/edits.json)

## 検証

Cubism Coreで567コマを比較した。1.867秒の筋と周囲の袖地との平均明暗差は、8ビット階調で0.25から0.00に減った。描画差が出たのは1.867秒の袖地のみ。毛束の暗部マスクと肩・ひじ・手首の測定位置は一致した。[濃淡と関節位置の測定値](preview/elbow-fabric-verification.json)

比較動画は待機姿勢から動作後に待機へ戻るまでの3.50秒。同じ画角と波音リツの採用音声を使用した。VTube Studioでの再生は未確認。[描画と音声の照合結果](preview/verification.json)

## 再生成

1. [v141の再生成手順](../nagi-fullbody-new-art-v3-tracking-v141/#再生成)で編集用素材、ランタイム、`compare/continuity-v141.rgb` とCSVを用意する。
2. `python source/prepare_v142.py <v141作業先> <v142作業先> <v142成果物先>` を実行する。
3. [共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)に `-BuildDirectory <v142作業先>` と `-Javac <javac.exe>` を渡す。
4. `python source/verify_v142.py <v141/runtime> <v141作業先> <v142作業先> <v142成果物先> <承認済みWAV> <Cubismのapp>` でランタイム、ZIP、動画を生成する。
5. `python source/compare_elbow_fabric.py <v141作業先> <v142作業先> <位置合わせ済みF072のPNG> <v142成果物先/preview>` で拡大比較を生成する。

映像・原画は瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。
