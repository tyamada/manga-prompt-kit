# 瀬尾凪 全身原画v3 表情・追従 v127

[v126](../nagi-fullbody-new-art-v3-tracking-v126/)を保全し、「あいさつ」の1.70秒付近で袖口の縫い目の画面右側に残った微細な濃淡を調整した開発版です。

[波音リツ音声付き通し比較（左 v126、右 v127）](preview/v126-v127-wave-ritsu.mp4) · [同じ画角での全身原画重ね合わせ](preview/full-body-overlay.jpg) · [右側の原寸画素を拡大した比較](preview/seam-pixels.png) · [前後のコマ](preview/hand-transition.jpg) · [SDK 5.0ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v127.model3.json) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v127-VTS.zip)

## 調整

[1.70秒の途中原画](../nagi-fullbody-new-art-v3-v114-intermediate-art-v1/art/f066.png)を、これまでと同じ全身キャンバスの位置で照合した。右側の縫い目に残った明暗差を、元のテクスチャ上で1階調ずつ調整した。1.70秒の補正対象はテクスチャ上の21画素。縫い目全体の平均の濃さに加え、袖の透過、輪郭と形を保ち、原画の移動・拡縮は加えていない。

補正は動作1.60〜1.77秒の前後のコマに配分した。袖の外縁、指と手首、0.27秒のひじ脇はv126の描画を使用した。[補正コマと濃淡の照合条件](preview/edits.json)

## 検証

Cubism Coreで567コマを比較した。描画差が出たのは「あいさつ」の1.633〜1.733秒の4コマ。1.70秒の縫い目右側では原画との明暗差（8ビット階調の平均絶対差）が1.454から0.299に減少し、縫い目全体の平均コントラストの差はv126比で0.025階調だった。袖の外縁、手の肌色、手首との境目、0.27秒のひじ脇の描画が一致した。

比較動画は待機から待機復帰までの3.50秒で、左右に同じ採用済み音声を使用した。音声の追加オフセットは0秒。VTube Studioでの再生は未確認。 [全コマ比較、縫い目の明暗差、音声の同期](preview/verification.json)

## 再生成

1. [v126の再生成手順](../nagi-fullbody-new-art-v3-tracking-v126/#再生成)で編集用素材、ランタイム、`compare/continuity-v126.rgb` と対応するCSVを用意する。
2. `python source/prepare_v127.py <v126作業先> <v127作業先> <v127成果物先>` で縫い目の濃淡を補正する。
3. [共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)を `-BuildDirectory <v127作業先>` で実行する。CMO3はv127作業先に生成される。
4. `python source/verify_v127.py <v126/runtime> <v126作業先> <v127作業先> <v127成果物先> <承認済みWAV> <Cubismのapp>` でランタイム、ZIP、原画比較、音声付き比較を生成する。

映像・原画は瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。
