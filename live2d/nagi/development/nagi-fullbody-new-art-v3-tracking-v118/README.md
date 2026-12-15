# 瀬尾凪 全身原画v3 表情・追従 v118

[v117](../nagi-fullbody-new-art-v3-tracking-v117/)を保全し、「あいさつ」の1.70〜1.77秒で指の開き方と前腕袖のしわを原画に合わせた開発版です。

[波音リツ音声付き比較（左 v117、右 v118）](preview/v117-v118-wave-ritsu.mp4) · [原画との重ね合わせ](preview/art-overlay.jpg) · [手首を揃えた1.70秒の比較](preview/wrist-aligned-f66.jpg) · [前後のコマ](preview/hand-transition.jpg) · [SDK 5.0ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v118.model3.json) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v118-VTS.zip)

[あいさつ全82コマの原画比較（動画・重ね合わせ・比較表）](wave-audit/)

## 原画との照合

| 動作時刻 | 通し動画 | 対応原画と調整内容 |
| --- | --- | --- |
| 1.700秒 | [2.200秒・F066](preview/compare-f66.jpg) | [途中姿勢原画](../nagi-fullbody-new-art-v3-v114-intermediate-art-v1/art/f066.png)を手首の位置で左へ2 px、上へ10 px合わせ、指先と指の間の輪郭を取り込んだ。袖は袖口とひじの対応点を使い、肩から袖への形を保ちながら内側のしわを調整した。 |
| 1.733秒 | 2.233秒・F067 | 両側の原画をそれぞれ動きの中で位置合わせし、指の輪郭をつなげた。 |
| 1.767秒 | [2.267秒・F068](preview/compare-f68.jpg) | [姿勢指定原画](../nagi-fullbody-new-art-v3-tracking-v113/art-fit/registered/wave-f053.png)に合わせて指の開きと手のひら側の輪郭を調整した。前腕で光が当たる面と斜めのしわを袖の中へなじませた。 |

手首の接合部の手前で指の補正を弱め、v117の腕の軌道と動作時間を使用した。しわは原画の位置に描線を合わせ、旧版のしわの成分を弱めてから移した。影響は動作内1.60〜1.93秒の11コマに広げ、前後で弱めた。[適用コマと位置合わせの記録](preview/edits.json)

## 検証

Cubism Coreで全567コマを照合した。描画差が生じたのは通しのF063〜F073の11コマ。1.70秒・1.77秒の手首の接合部はv117と画素単位で一致し、腕の上げ始めと待機復帰後の描画、および全コマの足元も一致した。前後のコマを確認し、指の隙間と袖口のつながりを比較した。

| 対象 | 1.700秒・v117→v118 | 1.767秒・v117→v118 |
| --- | ---: | ---: |
| 原画との指先・指の間の平均描線距離 | 1.378→0.973 px | 0.567→0.368 px |
| 袖口・ひじを揃えた上でのしわの平均描線距離 | 1.404→1.146 px | 0.812→0.509 px |

袖全体を元の画角のまま測った1.70秒の広い領域では1.015→1.073 pxで、全体の陰影と位置差は残った。[袖口とひじを揃えた前腕袖の比較](preview/registered-sleeve.jpg)

動画は3.50秒。共通の0秒から再生した波音リツ音声との時間差は照合した3区間で0サンプル。VTube Studio実機での再生は未確認。

[描線距離・確認したフレーム・音声の測定記録](preview/verification.json)

## 再生成

1. [v117の再生成手順](../nagi-fullbody-new-art-v3-tracking-v117/#再生成)で編集用素材、ランタイム、`compare/continuity-v117.rgb` と対応するCSVを用意する。
2. `python source/prepare_v118.py <v117作業先> <v118作業先> <v118成果物先>` で該当コマの指先と袖の素材を作る。
3. [共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)を `-BuildDirectory <v118作業先>` で実行する。CMO3はv118作業先に生成される。
4. `python source/verify_v118.py <v117/runtime> <v117作業先> <v118作業先> <v118成果物先> <承認済みWAV> <Cubismのapp>` でランタイム、ZIP、比較資料を生成する。

映像・原画は瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。
