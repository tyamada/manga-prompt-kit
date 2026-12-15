# 瀬尾凪 全身原画v3 表情・追従 v117

[v116](../nagi-fullbody-new-art-v3-tracking-v116/)を保全し、[全動作の原画比較](../nagi-fullbody-new-art-v3-tracking-v116/art-audit/)で確認した「あいさつ」のひじ脇・指先・袖の描線を調整しました。

[波音リツ音声付き比較（左 v116、右 v117）](preview/v116-v117-wave-ritsu.mp4) · [原画との重ね合わせ](preview/art-overlay.jpg) · [SDK 5.0ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v117.model3.json) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v117-VTS.zip)

| 動作時刻 | 通し動画 | 原画と修正内容 |
| --- | --- | --- |
| 0.267秒 | [0.767秒・F023](preview/compare-f23.jpg) | 姿勢指定原画に合わせて、ひじ脇で袖の外に張り出していた暗い毛先を収めた。袖の外縁を数px整え、毛先と重なっていた部分を隣の袖の色に合わせた。 |
| 1.700秒 | [2.200秒・F066](preview/compare-f66.jpg) | 途中原画から手首を基準に親指から小指までの開きを照合し、指先を局所的に動かした。袖口からひじへつながる陰影を原画のしわに寄せた。 |
| 1.767秒 | [2.267秒・F068](preview/compare-f68.jpg) | 姿勢指定原画に合わせて親指の角度と指先の間隔を調整し、前腕袖の斜めのしわをなじませた。 |

時間が近い姿勢に補正を徐々に配分した。手首・ひじと腕全体の作画セレクターには元の動作モーションを使用した。F066の原画は手首の高さと位置にも差があるため、重ね合わせでは全身を登録した原画をそのまま表示し、指先の比較用に原画を左へ2 px、上へ10 px移動した。[手首を揃えた1.70秒の比較](preview/wrist-aligned-f66.jpg)[補正したコマと使用した原画](preview/edits.json)

## 検証

Cubism Coreで、待機・腕の上げ始め・手振り・戻りを30 fpsで確認した。567コマを比較し、動作開始前と待機に戻った後の描画、および全コマの足元はv116と一致した。腕周辺の隣接コマ画素差は最大値が両版とも8.321で、最大となる時刻も同じだった。

対象部位の原画との平均描線距離は、0.267秒の毛先・袖の外縁で2.986→2.575 px、1.700秒の手首を揃えた指先で1.557→1.378 px、1.767秒の指先で0.603→0.567 px、1.767秒の袖のしわで0.977→0.837 px。指の開きや袖の輪郭には原画との差が残る。

動画は3.50秒。映像と波音リツの採用音声は共通の0秒から開始し、照合した3区間の時間差は0サンプルだった。VTube Studio実機の再生は未確認。

[全コマ比較・描線距離・音声の測定結果](preview/verification.json)

## 再生成

1. [v116の再生成手順](../nagi-fullbody-new-art-v3-tracking-v116/#再生成)でモデル素材と `compare/continuity-v116.rgb` を用意する。
2. `python source/prepare_v117.py <v116作業先> <v117作業先> <v117成果物先>` で「あいさつ」の該当する画像を補正する。
3. [共通のビルド手順](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)を `-BuildDirectory <v117作業先>` で実行する。CMO3はv117作業先に生成される。
4. `python source/verify_v117.py <v116/runtime> <v116作業先> <v117作業先> <v117成果物先> <承認済みWAV> <Cubismのapp>` でランタイム、ZIPと比較結果を生成する。

映像・原画は瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。
