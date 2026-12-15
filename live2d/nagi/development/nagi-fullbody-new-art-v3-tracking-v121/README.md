# 瀬尾凪 全身原画v3 表情・追従 v121

[v120](../nagi-fullbody-new-art-v3-tracking-v120/)を保全し、「あいさつ」の1.70秒付近で袖口の縫い目とひじ側の輪郭を整えた開発版です。

[波音リツ音声付き通し比較（左 v120、右 v121）](preview/v120-v121-wave-ritsu.mp4) · [全身原画との重ね合わせ](preview/full-body-overlay.jpg) · [袖とひじの拡大比較](preview/art-overlay.jpg) · [前後のコマ](preview/hand-transition.jpg) · [SDK 5.0ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v121.model3.json) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v121-VTS.zip)

## 調整

[1.70秒の途中原画](../nagi-fullbody-new-art-v3-v114-intermediate-art-v1/art/f066.png)を、前回と同じ全身キャンバスの位置で照合した。袖口では太く淡く見えていた縫い目を、原画の細い弧と陰影に沿って描き直した。ひじでは外縁、とくに前腕袖の先端から後ろ髪へつながる部分を局所的に整えた。原画の追加の平行移動、拡縮、回転は使用していない。

動作1.60〜1.77秒の6コマに補正を配分した。手と袖口の接合部より下に調整を限定し、指の開きと手首の軌道、0.27秒のひじ脇の修正を保った。[適用フレームと補正範囲](preview/edits.json)

## 検証

Cubism Coreで全567コマを比較した。変更した6コマの手・指の肌色画素と範囲、1.70秒・1.77秒の手首の接合部、0.27秒を含む上げ始めのひじ脇、待機に戻った後の描画はv120と一致した。足元は全コマ一致した。

| 1.70秒・全身画角での原画との平均描線距離 | v120 | v121 |
| --- | ---: | ---: |
| 袖口周辺 | 0.772 px | 0.501 px |
| ひじ側 | 0.644 px | 0.205 px |
| 袖口からひじまで | 0.719 px | 0.383 px |

袖口からひじまでの比較範囲では、袖の面積の重なりが80.37%から84.51%に増えた。縫い目の濃さや袖の外縁に細かな差が残る。

比較動画は3.50秒。共通の0秒から始まる波音リツ音声との時間差は、照合した3区間とも0サンプル。VTube Studio実機での再生は未確認。

[全コマ比較・描線距離・音声の測定結果](preview/verification.json)

## 再生成

1. [v120の再生成手順](../nagi-fullbody-new-art-v3-tracking-v120/#再生成)で編集用素材、ランタイム、`compare/continuity-v120.rgb` と対応するCSVを用意する。
2. `python source/prepare_v121.py <v120作業先> <v121作業先> <v121成果物先>` で縫い目とひじ側の輪郭を補正する。
3. [共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)を `-BuildDirectory <v121作業先>` で実行する。CMO3はv121作業先に生成される。
4. `python source/verify_v121.py <v120/runtime> <v120作業先> <v121作業先> <v121成果物先> <承認済みWAV> <Cubismのapp>` でランタイム、ZIP、音声付き比較と重ね合わせを生成する。

映像・原画は瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。
