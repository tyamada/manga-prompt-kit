# 瀬尾凪 全身原画v3 表情・追従 v123

[v122](../nagi-fullbody-new-art-v3-tracking-v122/)を保全し、「あいさつ」の1.70秒付近で袖口の縫い目の濃さを調整した開発版です。

[波音リツ音声付き通し比較（左 v122、右 v123）](preview/v122-v123-wave-ritsu.mp4) · [全身原画との重ね合わせ](preview/full-body-overlay.jpg) · [袖口の縫い目の拡大](preview/cuff-elbow-detail.jpg) · [前後のコマ](preview/hand-transition.jpg) · [SDK 5.0ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v123.model3.json) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v123-VTS.zip)

## 調整

[1.70秒の途中原画](../nagi-fullbody-new-art-v3-v114-intermediate-art-v1/art/f066.png)を、既存の全身キャンバスの位置で照合した。袖口の縫い目と隣接する布の明暗差を測り、作画の縫い目だけを暗くした。元のメッシュ、透明度、手首の位置、袖の外縁は継承した。原画の移動と拡縮は加えていない。

補正した位置を追従させ、動作1.60〜1.77秒の6コマで適用量を徐々に変えた。[補正範囲と適用コマ](preview/edits.json)

## 検証

Cubism Coreで全567コマを比較し、描画差は動作1.60〜1.77秒の6コマに限られた。変更した作画素材の透明度は画素単位で一致した。変更コマの指と手の肌色画素、1.70秒・1.77秒の手首の接合部、ひじ側の袖の外縁、0.27秒のひじ脇、足元と待機復帰後の描画はv122と一致した。

袖口の縫い目84画素と周囲の布の平均明暗差（8 bit輝度）は、原画40.54、v122 32.87、v123 41.10だった。平均値は原画との差が7.67から0.56に縮まった。画素ごとの絶対差の平均は12.58から12.82となり、縫い目の一部には濃淡の差が残る。

比較動画は3.50秒。共通の0秒から開始する波音リツ音声との時間差は、照合した3区間で0サンプル。VTube Studio実機の再生は未確認。

[全コマ比較、縫い目の濃さ、音声の同期](preview/verification.json)

## 再生成

1. [v122の再生成手順](../nagi-fullbody-new-art-v3-tracking-v122/#再生成)で編集用素材、ランタイム、`compare/continuity-v122.rgb` と対応するCSVを用意する。
2. `python source/prepare_v123.py <v122作業先> <v123作業先> <v123成果物先>` で袖口の縫い目を補正する。
3. [共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)を `-BuildDirectory <v123作業先>` で実行する。CMO3はv123作業先に生成される。
4. `python source/verify_v123.py <v122/runtime> <v122作業先> <v123作業先> <v123成果物先> <承認済みWAV> <Cubismのapp>` でランタイム、ZIP、比較資料を生成する。

映像・原画は瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。
