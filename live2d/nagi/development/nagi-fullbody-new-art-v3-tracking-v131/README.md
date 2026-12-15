# 瀬尾凪 全身原画v3 表情・追従 v131

[v130](../nagi-fullbody-new-art-v3-tracking-v130/)を保全し、「あいさつ」の1.70秒付近で袖口の縫い目の中ほどに残る小さな明暗差を調整した開発版です。

[波音リツ音声付き通し比較（左 v130、右 v131）](preview/v130-v131-wave-ritsu.mp4) · [同じ画角での全身原画重ね合わせ](preview/full-body-overlay.jpg) · [縫い目の原寸画素を拡大した比較](preview/seam-pixels.png) · [前後のコマ](preview/hand-transition.jpg) · [SDK 5.0ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v131.model3.json) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v131-VTS.zip)

## 調整

[1.70秒の途中原画](../nagi-fullbody-new-art-v3-v114-intermediate-art-v1/art/f066.png)を[位置合わせ済みの画像](../nagi-fullbody-new-art-v3-tracking-v115/art-fit/registered/f066.png)として参照した。先に出力したv130を8ビットのグレースケールで測り、袖口の縫い目の中ほどに残る局所コントラストの差を求めた。1.70秒の描画で差が大きかった縫い目の中ほどの2画素を対象に、袖テクスチャ上の7画素を最大2階調調整した。縫い目の右端と全体のコントラストを保つよう補正量を求め、1.60〜1.77秒の前後のコマへ配分した。袖のアルファと形、モーションの入力値を保持した。[補正コマと原画](preview/edits.json)

## 検証

Cubism Coreで567コマを比較した。描画差が出たのは「あいさつ」の1.700秒の1コマ。1.70秒の縫い目の中ほどでは原画との明暗差（8ビット階調の平均絶対差）が0.358から0.196に減少した。右端の明暗差は0.298から0.298、縫い目全体の平均コントラストの変化は0.008階調。袖の外縁、指の肌色画素、手首との境目、0.27秒のひじ脇の描画が一致した。

比較動画は待機から待機復帰までの3.50秒。波音リツの採用音声を使用し、追加の同期補正は加えていない。VTube Studioでの再生は未確認。[全コマ比較、縫い目の明暗差、音声の同期](preview/verification.json)

[1.700〜1.900秒の上腕袖の全コマ調査](upper-arm-audit/)

## 再生成

1. [v130の再生成手順](../nagi-fullbody-new-art-v3-tracking-v130/#再生成)で編集用素材、ランタイム、`compare/continuity-v130.rgb` と対応するCSVを用意する。
2. `python source/prepare_v131.py <v130作業先> <v131作業先> <v131成果物先>` で縫い目の濃淡を補正する。
3. [共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)を `-BuildDirectory <v131作業先>` で実行する。CMO3はv131作業先に生成される。
4. `python source/verify_v131.py <v130/runtime> <v130作業先> <v131作業先> <v131成果物先> <承認済みWAV> <Cubismのapp>` でランタイム、ZIP、原画比較、音声付き比較を生成する。

映像・原画は瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。
