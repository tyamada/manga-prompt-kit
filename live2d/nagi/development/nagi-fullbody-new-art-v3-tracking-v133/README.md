# 瀬尾凪 全身原画v3 表情・追従 v133

[v132](../nagi-fullbody-new-art-v3-tracking-v132/)を保全し、「あいさつ」の1.700〜1.900秒でひじ付近と手首の動きを調整した開発版。

[原画と修正前後の7コマ比較](preview/joint-comparison.jpg) · [波音リツ音声付き通し比較（左 v132、右 v133）](preview/v132-v133-wave-ritsu.mp4) · [SDK 5.0ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v133.model3.json) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v133-VTS.zip)

## 調整

[v132の関節付近の原画比較](../nagi-fullbody-new-art-v3-tracking-v132/joint-audit/)を基準に、ひじの外側が高い位置にとどまってから下がる区間の袖の外縁を調整した。1.700秒で高く見えていた手首は、手と袖口を一緒に下げて原画の位置に寄せた。ひじ内側の明るい小片は隣接する後ろ髪の色で下を補い、腕を戻す途中まで処理をつないだ。対象コマの前後で補正を徐々に加えた。[素材ごとの補正内容](preview/edits.json)

比較はF066とF072で原画を直接使用した。途中5コマの関節付近の参照高さは両端からの線形補間。ひじの袖の下端と手首の肌境目は画面上の目印。

## 検証

Cubism Coreで567コマを比較した。対象7コマのひじ側の袖の下端は、原画または両端原画から補間した参照位置との差が最大8.33 pxから0.67 pxに縮まり、隣接コマでの高さの最大移動は5 pxから1 pxに減った。1.700秒の手首の高さは原画との差が9.4 pxから0.3 pxになった。肩側の袖の外縁の測点は同じ位置だった。1.867秒と1.900秒のひじ内側で孤立した明るい小片は検出されなくなり、後ろ髪と袖に沿う暗い境界が見える。[関節付近の測定値](preview/joint-metrics.csv)

描画差は1.633〜2.000秒の「あいさつ」のポーズに限られ、0.27秒のひじ脇、足の接地、ほかの動作はv132と一致した。比較動画は待機から待機復帰までの3.50秒。波音リツの同じ音声を使い、同期の補正は加えていない。VTube Studioでの再生は未確認。[描画と音声の照合結果](preview/verification.json)

## 再生成

1. [v132の再生成手順](../nagi-fullbody-new-art-v3-tracking-v132/#再生成)で編集用素材、ランタイム、`compare/continuity-v132.rgb` とCSVを用意する。
2. `python source/prepare_v133.py <v132作業先> <v133作業先> <v133成果物先>` を実行する。
3. [共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)に `-BuildDirectory <v133作業先>` と `-Javac <javac.exe>` を渡し、CMO3とランタイム素材を書き出す。
4. `python source/verify_v133.py <v132/runtime> <v132作業先> <v133作業先> <v133成果物先> <承認済みWAV> <Cubismのapp>` でランタイム、ZIP、動画を生成する。
5. `python source/compare_joints.py <v132作業先> <v133作業先> <v115/art-fit/registered> <v133成果物先/preview>` で7コマの比較と測定値を生成する。

映像・原画は瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。
