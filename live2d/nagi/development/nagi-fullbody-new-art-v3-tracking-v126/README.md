# 瀬尾凪 全身原画v3 表情・追従 v126

[v125](../nagi-fullbody-new-art-v3-tracking-v125/)を保全し、「あいさつ」の1.70秒付近で袖口の縫い目の画面右側に残った濃淡を調整した開発版です。

[波音リツ音声付き通し比較（左 v125、右 v126）](preview/v125-v126-wave-ritsu.mp4) · [全身原画との重ね合わせ](preview/full-body-overlay.jpg) · [縫い目の拡大比較](preview/cuff-elbow-detail.jpg) · [前後のコマ](preview/hand-transition.jpg) · [SDK 5.0ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v126.model3.json) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v126-VTS.zip)

## 調整

[1.70秒の途中原画](../nagi-fullbody-new-art-v3-v114-intermediate-art-v1/art/f066.png)を共通の全身キャンバスの位置で照合した。画面右側には淡い箇所と原画より濃い箇所が隣接していたため、それぞれの明暗差を補正し、縫い目全体の平均をv125に揃えた。原画の平行移動や拡縮は追加していない。

補正は動作1.60〜1.77秒の6コマで量を変えて適用した。袖の外縁、指の開き、手首の軌道、0.27秒のひじ脇にはv125の作画を使用した。[補正コマと照合条件](preview/edits.json)

## 検証

Cubism Coreの全567コマを照合した。描画差は動作1.60〜1.77秒の6コマだった。変更したテクスチャの透明度、手・指の肌色画素と範囲、1.70秒と1.77秒の手首の接合部、ひじ側の袖の外縁、0.27秒のひじ脇、全コマの足元と待機復帰後の描画はv125と一致した。

1.70秒の縫い目の画面右側（共通キャンバスのx=233〜238）では、周囲の布と縫い目の平均明暗差が原画47.22に対して45.18→47.12になった。画素ごとの濃淡の平均誤差は7.64→1.45。縫い目全体の平均は41.064→41.102で、ほぼ同じだった。右側の細かな濃淡には差が残る。

比較動画は3.50秒。採用済み波音リツ音声の時間差は照合した3区間で0サンプルだった。VTube Studio実機での再生は未確認。

[全コマ比較、縫い目の明暗差、音声の同期](preview/verification.json)

## 再生成

1. [v125の再生成手順](../nagi-fullbody-new-art-v3-tracking-v125/#再生成)で編集用素材、ランタイム、`compare/continuity-v125.rgb` と対応CSVを用意する。
2. `python source/prepare_v126.py <v125作業先> <v126作業先> <v126成果物先>` で対象コマの色を補正する。
3. [共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)を `-BuildDirectory <v126作業先>` で実行する。CMO3はv126作業先に生成される。
4. `python source/verify_v126.py <v125/runtime> <v125作業先> <v126作業先> <v126成果物先> <承認済みWAV> <Cubismのapp>` でランタイム、ZIP、原画比較、音声付き比較を生成する。

映像・原画は瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。
