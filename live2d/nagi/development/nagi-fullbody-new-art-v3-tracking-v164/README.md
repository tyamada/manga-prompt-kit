# 瀬尾凪 全身原画v3 表情・追従 v164

[v163](../nagi-fullbody-new-art-v3-tracking-v163/)を保全し、「説明」の0.767〜0.800秒でひじ下の袖と毛先が切り替わる箇所を調整した開発版です。

[0.767秒の原画との重ね合わせ](preview/explain-0767-hair-sleeve-overlay.jpg) · [0.733〜0.833秒のコマ比較](preview/explain-hair-sleeve-transition.jpg) · [波音リツ音声付き通し比較](preview/v163-v164-explain-wave-ritsu.mp4) · [SDK 5.0ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v164.model3.json) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v164-VTS.zip)

## 調整

0.767秒の袖直下では、細い毛先がひじの外へ一度張り出し、0.800秒で袖の裏に戻って見えていました。0.800秒の毛束の形と袖の陰影を参照し、0.733秒と0.767秒のひじ下で段階的につながるよう整えました。原画との比較には[v162で待機原画と揃えた0.767秒原画](../nagi-fullbody-new-art-v3-tracking-v162/preview/registered-art/explain-023.png)を使用しています。

## 確認

Cubism Coreで単体85コマと採用シナリオ567コマを描画しました。修正差は0.733秒・0.767秒のひじ下に収まり、手の肌色領域と袖口との接点、全コマの足元はv163と一致しました。0.800秒・0.833秒は全画面が一致し、待機復帰後は開始時と同じ姿勢になりました。

0.767〜0.800秒の袖・毛束周辺の平均画素変化量は 28.49 → 8.87 です。0.767秒の原画に対する同じ範囲の輪郭の平均距離は 4.54 → 2.19 px です。比較動画は動作前から待機復帰まで同じ画角と採用済み波音リツ音声で収録しています。拡大すると0.767秒の袖口寄りに淡い描線がわずかに残ります。VTube Studio上の再生は未確認です。[検証記録](preview/verification.json)

## 再生成

1. [v163の再生成手順](../nagi-fullbody-new-art-v3-tracking-v163/#再生成)で編集素材と通し・単体の描画を用意します。
2. `python source/prepare_v164.py <v163作業先> <v164作業先> <v164成果物先>` で対象の2コマを調整します。
3. [共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)に `-BuildDirectory <v164作業先>` と `-Javac <javac.exe>` を渡します。編集用CMO3はビルド作業先に出力されます。
4. `python source/verify_v164.py <v163/runtime> <v164作業先> <v164成果物先> <v163単体描画RGB> <v163通し描画RGB> <承認済みWAV> <Cubismのapp>` でランタイム、ZIP、比較資料を生成します。

原画・モデルは瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。
