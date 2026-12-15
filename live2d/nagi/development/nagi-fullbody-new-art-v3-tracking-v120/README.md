# 瀬尾凪 全身原画v3 表情・追従 v120

[v119](../nagi-fullbody-new-art-v3-tracking-v119/)を保全し、「あいさつ」の1.70秒付近で、全身原画に対して高く見えていた袖口の縫い目と前腕袖のひじ側の輪郭を調整しました。

[波音リツ音声付き通し比較（左 v119、右 v120）](preview/v119-v120-wave-ritsu.mp4) · [同じ全身画角の原画重ね合わせ](preview/full-body-overlay.jpg) · [修正箇所の拡大](preview/art-overlay.jpg) · [前後のコマ](preview/hand-transition.jpg) · [SDK 5.0ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v120.model3.json) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v120-VTS.zip)

## 調整

[1.70秒の途中原画](../nagi-fullbody-new-art-v3-v114-intermediate-art-v1/art/f066.png)は全身登録済みの位置で比較した。比較時に原画を袖口や手首に合わせて移動していない。手首との接合部を固定し、その下の袖口の縫い目を下げ、ひじまでの位置と輪郭を原画に近づけた。前腕のしわと陰影は袖の変形に合わせて移動させた。

動作1.567〜1.733秒の6コマに補正を配分した。1.70秒が最大で、袖への垂直方向の局所変位は6.88 px。1.767秒にはv119の袖に戻る。指の開き、手首の軌道、0.267秒に修正したひじ脇の髪と袖の境目はv119の作画を使用した。[適用したフレームと補正量](preview/edits.json)

## 検証

Cubism Coreで全567コマを比較した。画素差が生じたのは動作1.567〜1.733秒の6コマ。変更コマの手・指の肌色画素とその範囲はv119と一致した。1.70秒の手首近くでは袖側の色に小さな変化がある。0.267秒を含む腕の上げ始めの8コマ、全コマの足元、待機に戻った後の描画はv119と一致した。

| 1.70秒・同じ全身画角での測定 | v119 | v120 |
| --- | ---: | ---: |
| 袖口からひじまでの原画との平均描線距離 | 1.257 px | 0.719 px |
| 同区間の袖の面積の重なり（共通部分／和集合） | 73.73% | 80.37% |
| ひじ側の原画との平均描線距離 | 1.224 px | 0.644 px |

縫い目や袖の外縁には原画との差が残る。比較動画は3.50秒。映像と採用済み波音リツ音声を同じ0秒から再生し、音の時間差は照合した3区間で0サンプルだった。VTube Studio実機での再生は未確認。

[全コマ比較・描線距離・音声の測定結果](preview/verification.json)

## 再生成

1. [v119の再生成手順](../nagi-fullbody-new-art-v3-tracking-v119/#再生成)で編集用素材、ランタイム、`compare/continuity-v119.rgb` と対応するCSVを用意する。
2. `python source/prepare_v120.py <v119作業先> <v120作業先> <v120成果物先>` で袖を補正する。
3. [共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)を `-BuildDirectory <v120作業先>` で実行する。CMO3はv120作業先に生成される。
4. `python source/verify_v120.py <v119/runtime> <v119作業先> <v120作業先> <v120成果物先> <承認済みWAV> <Cubismのapp>` でランタイム、ZIP、音声付き比較と重ね合わせを生成する。

映像・原画は瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。
