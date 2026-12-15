# 瀬尾凪 全身原画v3 表情・追従 v134

[v133](../nagi-fullbody-new-art-v3-tracking-v133/)を保全し、「あいさつ」の戻りでひじ内側に残る毛束の暗い先端を整えた開発版。

[原画と6コマの拡大比較](preview/elbow-hair-comparison.jpg) · [波音リツ音声付き通し比較（左 v133、右 v134）](preview/v133-v134-wave-ritsu.mp4) · [SDK 5.0ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v134.model3.json) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v134-VTS.zip)

## 調整

[1.900秒の位置合わせ済み原画F072](../nagi-fullbody-new-art-v3-tracking-v115/art-fit/registered/f072.png)に照らし、ひじの内側へ丸く入り込んでいた毛束の先を細くした。袖地と髪の境目は、同じ素材の周囲の色を使ってなじませた。補正を1.867〜2.033秒の6コマに配分し、腕が戻る際に境目がつながるよう整えた。[素材別の補正位置](preview/edits.json)

## 検証

Cubism Coreで567コマを比較した。1.900秒のひじ内側（24×15 px）で、原画の暗い領域と一致しない画素は119から24、原画の暗い領域からはみ出す画素は119から23に減った。描画差が出たのは1.867〜2.033秒の6コマに限られ、1.700〜1.900秒の肩・ひじ・手首の測点は一致した。[ひじ内側と関節位置の測定値](preview/elbow-hair-verification.json)

波音リツ音声付き比較は待機から待機復帰までの3.50秒。VTube Studioでの再生は未確認。[描画と音声の照合結果](preview/verification.json)

## 再生成

1. [v133の再生成手順](../nagi-fullbody-new-art-v3-tracking-v133/#再生成)で編集用素材、ランタイム、`compare/continuity-v133.rgb` とCSVを用意する。
2. `python source/prepare_v134.py <v133作業先> <v134作業先> <v134成果物先>` を実行する。
3. [共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)に `-BuildDirectory <v134作業先>` と `-Javac <javac.exe>` を渡し、CMO3とランタイム素材を書き出す。
4. `python source/verify_v134.py <v133/runtime> <v133作業先> <v134作業先> <v134成果物先> <承認済みWAV> <Cubismのapp>` でランタイム、ZIP、動画を生成する。
5. `python source/compare_elbow_hair.py <v133作業先> <v134作業先> <F072の位置合わせ済みPNG> <v134成果物先/preview>` で拡大比較と測定値を生成する。

映像・原画は瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。
