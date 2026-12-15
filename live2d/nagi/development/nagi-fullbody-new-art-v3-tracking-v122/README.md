# 瀬尾凪 全身原画v3 表情・追従 v122

[v121](../nagi-fullbody-new-art-v3-tracking-v121/)を保全し、「あいさつ」の1.70秒付近で袖口の縫い目の濃さと、ひじ側の袖の外縁を調整した開発版です。

[波音リツ音声付き通し比較（左 v121、右 v122）](preview/v121-v122-wave-ritsu.mp4) · [全身原画との重ね合わせ](preview/full-body-overlay.jpg) · [縫い目と外縁の拡大](preview/cuff-elbow-detail.jpg) · [前後のコマ](preview/hand-transition.jpg) · [SDK 5.0ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v122.model3.json) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v122-VTS.zip)

## 調整

[1.70秒の途中原画](../nagi-fullbody-new-art-v3-v114-intermediate-art-v1/art/f066.png)を、全身キャンバスの既存位置で照合した。袖口の縫い目は円弧に沿った狭い範囲で中心の濃さを整え、周囲の布の明暗が急に変わらないようにした。ひじ側は、袖が背景と後ろ髪に接する外縁を原画の描線に近づけた。比較で原画の拡縮や平行移動は行っていない。

動作1.60〜1.77秒の6コマに適用し、前後のコマへ補正量を配分した。指・手首と0.27秒のひじ脇はv121の描画を保った。[補正範囲と適用コマ](preview/edits.json)

## 検証

Cubism Coreの全567コマを比較した。変更した6コマで手・指の肌色画素と範囲はv121と一致し、1.70秒・1.77秒の手首の接合部も一致した。0.27秒のひじ脇を含む上げ始めの8コマ、全コマの足元、待機に戻った後の描画もv121と一致した。

| 1.70秒・同じ全身画角での比較 | v121 | v122 |
| --- | ---: | ---: |
| 原画との縫い目の濃さの差（8 bit輝度の局所コントラスト） | 18.33 | 12.58 |
| ひじ側の外縁付近の原画との平均輝度差（8 bit） | 14.12 | 9.21 |
| ひじ側の検査範囲の平均描線距離 | 0.205 px | 0.170 px |

原画の縫い目の平均局所コントラストは40.54。v122は32.87で、濃さの差が残る。比較動画は3.50秒。採用済み波音リツの音声と映像は同じ0秒から始まり、照合した3区間の時間差は0サンプル。VTube Studio実機の再生は未確認。

[全コマ比較、縫い目と外縁の測定、音声の同期](preview/verification.json)

## 再生成

1. [v121の再生成手順](../nagi-fullbody-new-art-v3-tracking-v121/#再生成)で編集用素材、ランタイム、`compare/continuity-v121.rgb` と対応するCSVを用意する。
2. `python source/prepare_v122.py <v121作業先> <v122作業先> <v122成果物先>` で袖口の縫い目と外縁を整える。
3. [共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)を `-BuildDirectory <v122作業先>` で実行する。CMO3はv122作業先に生成される。
4. `python source/verify_v122.py <v121/runtime> <v121作業先> <v122作業先> <v122成果物先> <承認済みWAV> <Cubismのapp>` でランタイム、ZIP、音声付き比較と重ね合わせを生成する。

映像・原画は瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。
