# 瀬尾凪 全身原画v3 表情・追従 v132

[v131](../nagi-fullbody-new-art-v3-tracking-v131/)を保全し、「あいさつ」の1.700〜1.900秒で画面左の上腕袖が胴側に入り込んでから急に戻る動きを修正した開発版。

[修正前後と原画の全7コマ重ね合わせ](preview/upper-arm-comparison.jpg) · [波音リツ音声付き通し比較（左 v131、右 v132）](preview/v131-v132-wave-ritsu.mp4) · [SDK 5.0ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v132.model3.json) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v132-VTS.zip)

## 調整

[v131の調査](../nagi-fullbody-new-art-v3-tracking-v131/upper-arm-audit/)で測った5つの高さを基準に、袖の素材ごとに上腕の外縁から布の内側へなだらかに横変形を配分した。1.600〜1.667秒と1.933秒にも小さく配分し、前後の素材とつないだ。手の肌色とその周囲を保護し、ひじ・手首・袖口の範囲から離れた領域に変形を収めた。[素材ごとの補正量](preview/edits.json)

比較の青緑は原画の袖地の外縁。F066とF072では対応する原画を直接参照し、途中のF067〜F071は両端原画の同じ高さから補間した座標を使った。

## 検証

Cubism Coreで567コマを照合した。対象7コマ・各5測点で、原画または両端原画からの補間輪郭に対する平均の絶対差は4.17 pxから0.33 px、最大差は9.0 pxから1.0 pxに縮まった。y=260 pxの隣り合うコマ間の最大移動は4 pxから1 pxになった。[全7コマの座標](preview/upper-arm-metrics.csv)

描画差は1.600〜1.933秒の上腕周辺に限られた。指の肌色画素、手首と袖口の接続、1.70秒の縫い目の濃淡、0.27秒のひじ脇が一致した。波音リツ音声付き比較は待機から待機復帰までの3.50秒。VTube Studioでの再生は未確認。[描画と音声の照合結果](preview/verification.json)

[肩・ひじ・手首の1.700〜1.900秒の原画比較](joint-audit/)

## 再生成

1. [v131の再生成手順](../nagi-fullbody-new-art-v3-tracking-v131/#再生成)で編集用素材、ランタイム、`compare/continuity-v131.rgb` とCSVを用意する。
2. `python source/prepare_v132.py <v131作業先> <v132作業先> <v132成果物先>` を実行する。
3. [共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)に `-BuildDirectory <v132作業先>` と `-Javac <javac.exe>` を渡し、CMO3とランタイム素材を書き出す。
4. `python source/verify_v132.py <v131/runtime> <v131作業先> <v132作業先> <v132成果物先> <承認済みWAV> <Cubismのapp>` でランタイム、ZIP、動画を生成する。
5. `python source/compare_upper_arm.py <v131作業先> <v132作業先> <v115/art-fit/registered> <v132成果物先/preview>` で7コマの重ね合わせと測定値を生成する。

映像・原画は瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。
