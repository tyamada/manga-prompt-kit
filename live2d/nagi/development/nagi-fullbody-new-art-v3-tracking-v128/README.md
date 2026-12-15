# 瀬尾凪 全身原画v3 表情・追従 v128

[v127](../nagi-fullbody-new-art-v3-tracking-v127/)を保全し、「あいさつ」の1.70秒付近で袖口の縫い目の中ほどに残った濃淡を調整した開発版です。

[波音リツ音声付き通し比較（左 v127、右 v128）](preview/v127-v128-wave-ritsu.mp4) · [同じ画角での全身原画重ね合わせ](preview/full-body-overlay.jpg) · [縫い目の原寸画素を拡大した比較](preview/seam-pixels.png) · [前後のコマ](preview/hand-transition.jpg) · [SDK 5.0ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v128.model3.json) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v128-VTS.zip)

## 調整

[1.70秒の途中原画](../nagi-fullbody-new-art-v3-v114-intermediate-art-v1/art/f066.png)を同じ全身キャンバス上で照合した。印象差が大きかった袖口の縫い目の中ほどを対象に、線と周囲の布の濃淡を原画に寄せた。右端と縫い目全体のコントラストを保つ条件で、袖のRGBのみを補正した。補正は動作1.60〜1.77秒の前後に配分した。原画の位置合わせはv127と同条件で、袖の輪郭、指と手首、0.27秒のひじ脇を保った。[補正コマと濃淡の照合条件](preview/edits.json)

## 検証

Cubism Coreで567コマを比較した。描画差が出たのは「あいさつ」の1.600〜1.767秒の6コマ。1.70秒の縫い目の中ほどでは原画との明暗差（8ビット階調の平均絶対差）が12.622から4.372に減少した。右端の明暗差は0.299から0.298、縫い目全体の平均コントラストの変化は0.032階調。袖の外縁、指の肌色画素、手首との境目、0.27秒のひじ脇の描画が一致した。

比較動画は待機から待機復帰までの3.50秒。波音リツの採用音声を使用し、追加の同期補正は加えていない。VTube Studioでの再生は未確認。[全コマ比較、縫い目の明暗差、音声の同期](preview/verification.json)

## 再生成

1. [v127の再生成手順](../nagi-fullbody-new-art-v3-tracking-v127/#再生成)で編集用素材、ランタイム、`compare/continuity-v127.rgb` と対応するCSVを用意する。
2. `python source/prepare_v128.py <v127作業先> <v128作業先> <v128成果物先>` で縫い目の濃淡を補正する。
3. [共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)を `-BuildDirectory <v128作業先>` で実行する。CMO3はv128作業先に生成される。
4. `python source/verify_v128.py <v127/runtime> <v127作業先> <v128作業先> <v128成果物先> <承認済みWAV> <Cubismのapp>` でランタイム、ZIP、原画比較、音声付き比較を生成する。

映像・原画は瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。
