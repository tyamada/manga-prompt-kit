# 瀬尾凪 全身原画v3 表情・追従 v124

[v123](../nagi-fullbody-new-art-v3-tracking-v123/)を保全し、「あいさつ」の1.70秒付近に残っていた袖口の縫い目の濃淡を局所的に整えた開発版です。

[波音リツ音声付き通し比較（左 v123、右 v124）](preview/v123-v124-wave-ritsu.mp4) · [全身原画との重ね合わせ](preview/full-body-overlay.jpg) · [縫い目の拡大比較](preview/cuff-elbow-detail.jpg) · [前後のコマ](preview/hand-transition.jpg) · [SDK 5.0ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v124.model3.json) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v124-VTS.zip)

## 調整

[1.70秒の途中原画](../nagi-fullbody-new-art-v3-v114-intermediate-art-v1/art/f066.png)を共通の全身キャンバスに置き、縫い目に沿って周囲の布との明暗差を比較した。画像右側の立ち上がりでは線が淡く、その手前には濃い箇所があった。テクスチャの局所的な濃淡を両方向に補正し、縫い目全体の平均の濃さはv123の値を基準に保った。原画の移動や拡縮は加えていない。

動作1.60〜1.77秒の6コマで補正が徐々につながるようにした。ひじ側の外縁、指の開き、手首の軌道、0.27秒のひじ脇にはv123の作画を使用した。[適用コマと濃淡の照合条件](preview/edits.json)

## 検証

Cubism Coreの全567コマを比較した。描画差は動作1.60〜1.77秒の6コマに限られ、編集した作画の透明度は画素単位で一致した。変更コマの手・指の肌色と輪郭、1.70秒・1.77秒の手首の接合部、ひじ側の袖の外縁、0.27秒のひじ脇を含む上げ始めの描画、足元、待機復帰後の描画はv123と一致した。

縫い目84画素の平均コントラスト（8 bit輝度）は原画40.541、v123が41.099、v124が41.076。縫い目全体の濃さの変化は0.023だった。画素ごとの原画との差の平均は12.822→10.593に縮まり、縫い目を横方向に分けた5区間すべてで小さくなった。画像右側の立ち上がりには平均値の差が残る。

比較動画は3.50秒。映像と波音リツの採用済み音声は同じ0秒から開始し、照合した3区間の時間差は0サンプル。VTube Studio実機の再生は未確認。

[全コマ比較、部位別の明暗差、音声の同期](preview/verification.json)

## 再生成

1. [v123の再生成手順](../nagi-fullbody-new-art-v3-tracking-v123/#再生成)で編集用素材、ランタイム、`compare/continuity-v123.rgb` と対応するCSVを用意する。
2. `python source/prepare_v124.py <v123作業先> <v124作業先> <v124成果物先>` で縫い目の濃淡を調整する。
3. [共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)を `-BuildDirectory <v124作業先>` で実行する。CMO3はv124作業先に生成される。
4. `python source/verify_v124.py <v123/runtime> <v123作業先> <v124作業先> <v124成果物先> <承認済みWAV> <Cubismのapp>` でランタイム、ZIP、比較資料を生成する。

映像・原画は瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。
