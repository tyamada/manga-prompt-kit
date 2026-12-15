# 瀬尾凪 全身原画v3 表情・追従 v119

[v118](../nagi-fullbody-new-art-v3-tracking-v118/)を保全し、[「あいさつ」全82コマの原画比較](../nagi-fullbody-new-art-v3-tracking-v118/wave-audit/)で見つけたひじ脇の暗い境目と、袖口からひじにかけての袖の位置・陰影を整えました。

[波音リツ音声付き比較（左 v118、右 v119）](preview/v118-v119-wave-ritsu.mp4) · [原画との重ね合わせ](preview/art-overlay.jpg) · [袖口を基準に揃えた前腕袖比較](preview/registered-sleeve.jpg) · [SDK 5.0ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v119.model3.json) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v119-VTS.zip)

| 動作時刻 | 通し時刻 | 原画との照合 |
| --- | --- | --- |
| 0.267秒 | [0.767秒・F023](preview/compare-f23.jpg) | [姿勢指定原画](../nagi-fullbody-new-art-v3-tracking-v113/art-fit/registered/wave-f008.png)に照らし、ひじの内側に分かれて見えていた暗い毛先と袖の境目をつなぎ直した。後ろ髪の暗部と袖の折れを残し、原画の境界線に近づけた。 |
| 1.700秒 | [2.200秒・F066](preview/compare-f66.jpg) | [途中姿勢原画](../nagi-fullbody-new-art-v3-v114-intermediate-art-v1/art/f066.png)に対し、手首を固定して袖口付近を合わせ、前腕袖の外縁とひじのふくらみ、しわと陰影を調整した。 |
| 1.767秒 | [2.267秒・F068](preview/compare-f68.jpg) | [姿勢指定原画](../nagi-fullbody-new-art-v3-tracking-v113/art-fit/registered/wave-f053.png)につながるよう袖の補正を配分した。指と袖口の接続を確認した。 |

袖の補正は袖口の手首側と手の輪郭を避けて適用し、腕を上げ始める前後と手のひらを返す前後で補正量を徐々に変えた。尺と入力モーションはv118と共通。[補正したコマと位置合わせ](preview/edits.json) · [1.70秒前後の連続コマ](preview/hand-transition.jpg)

## 検証

Cubism Coreの全567コマを比較した。変更した18コマの手の肌色画素は一致し、1.70秒・1.77秒の指まわりの描線距離も同じだった。1.70秒の手首付近の検査領域では袖側の色が変わった。動作開始前と待機復帰後の描画および足元はv118と全コマ一致した。

| 動作時刻・測定箇所 | v118 | v119 |
| --- | ---: | ---: |
| 0.267秒・ひじ脇の原画との平均描線距離 | 3.23 px | 1.52 px |
| 1.700秒・袖口を基準に揃えた前腕袖の面積の重なり（共通部分／和集合） | 78.2% | 86.4% |
| 1.700秒・袖口を基準に揃えたしわの平均描線距離 | 1.38 px | 0.13 px |

元の全身画角で測った袖の広い範囲には、原画の手首位置と輪郭の差が残る。0.20〜0.37秒の髪と袖のつながりは[腕の上げ始めの前後コマ](preview/elbow-transition.jpg)で確認できる。

比較動画は3.50秒。映像と採用済み波音リツ音声を同じ0秒から再生し、音声の時間差は照合した3区間とも0サンプル。VTube Studio実機での再生は未確認。

[描画・手首・音声の測定記録](preview/verification.json)

## 再生成

1. [v118の再生成手順](../nagi-fullbody-new-art-v3-tracking-v118/#再生成)で編集用素材、ランタイム、`compare/continuity-v118.rgb` と対応するCSVを用意する。
2. `python source/prepare_v119.py <v118作業先> <v119作業先> <v119成果物先>` で該当する作画の袖と髪を補正する。
3. [共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)を `-BuildDirectory <v119作業先>` で実行する。CMO3はv119作業先に生成される。
4. `python source/verify_v119.py <v118/runtime> <v118作業先> <v119作業先> <v119成果物先> <承認済みWAV> <Cubismのapp>` でランタイム、ZIP、比較資料を生成する。

映像・原画は瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。
