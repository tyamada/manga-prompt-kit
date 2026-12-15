# 瀬尾凪 全身原画v3 表情・追従 v125

[v124](../nagi-fullbody-new-art-v3-tracking-v124/)を保全し、「あいさつ」の1.70秒付近で袖口の縫い目の画面右側に残っていた淡い部分を整えた開発版です。

[波音リツ音声付き通し比較（左 v124、右 v125）](preview/v124-v125-wave-ritsu.mp4) · [全身原画との重ね合わせ](preview/full-body-overlay.jpg) · [縫い目の拡大比較](preview/cuff-elbow-detail.jpg) · [前後のコマ](preview/hand-transition.jpg) · [SDK 5.0ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v125.model3.json) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v125-VTS.zip)

## 調整

[1.70秒の途中原画](../nagi-fullbody-new-art-v3-v114-intermediate-art-v1/art/f066.png)を元の全身キャンバスの位置で照合した。画面右側の立ち上がりの明暗差を原画に近づけ、隣の濃く見える箇所を弱め、縫い目全体の濃さを保つようにした。袖の重なり部分の透明度を考慮して色のみを調整した。原画の移動や拡縮は加えていない。

動作1.60〜1.77秒の6コマで適用量を補間した。ひじ側の袖の外縁、指の開きと手首の軌道、0.27秒のひじ脇はv124の描画を使用した。[適用したフレームと濃淡の照合条件](preview/edits.json)

## 検証

Cubism Coreの全567コマを比較した。描画差は動作1.60〜1.77秒の6コマだった。手・指の肌色と範囲、1.70秒・1.77秒の手首の接合部、ひじ側の袖の外縁、0.27秒のひじ脇を含む上げ始めの描画、全コマの足元と待機復帰後の描画はv124と一致した。

1.70秒の縫い目の画面右側（共通キャンバス上のx=233〜238）の平均コントラストは、原画47.22に対して38.28→45.18に近づいた。縫い目全体の平均は41.076→41.064で、ほぼ同じ。濃淡を画素ごとに見た平均差は右側で13.76→7.64、縫い目全体で10.59→8.66。一部の画素には差が残る。

比較動画は3.50秒。採用済み波音リツ音声と共通の0秒から照合した3区間で、時間差は0サンプル。VTube Studio実機での再生は未確認。

[全コマ比較、部位別の明暗差、音声の同期](preview/verification.json)

## 再生成

1. [v124の再生成手順](../nagi-fullbody-new-art-v3-tracking-v124/#再生成)で編集用素材、ランタイム、`compare/continuity-v124.rgb` と対応するCSVを用意する。
2. `python source/prepare_v125.py <v124作業先> <v125作業先> <v125成果物先>` で袖口の濃淡を調整する。
3. [共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)を `-BuildDirectory <v125作業先>` で実行する。CMO3はv125作業先に生成される。
4. `python source/verify_v125.py <v124/runtime> <v124作業先> <v125作業先> <v125成果物先> <承認済みWAV> <Cubismのapp>` でランタイム、ZIP、原画比較、音声付き比較を生成する。

映像・原画は瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。
