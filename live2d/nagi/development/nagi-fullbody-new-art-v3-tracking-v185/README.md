# 瀬尾凪 全身原画v3 フェーズ2.5 開発版 v185

[半速で3版比較](preview/v184-v185-alpha44.mp4) ／ [等速で変更前後を比較](preview/v184-v185-turn-continuity.mp4) ／ [単体比較](preview/v184-v185-turn.mp4) ／ [全6モーション](preview/continuity-v185-ritsu.mp4) ／ [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v185-VTS.zip)

[1コマずつ比較](preview/face-audit/index.html) ／ [輪郭の重ね合わせ・1/4倍速](preview/face-audit/face-slow.mp4) ／ [代表8コマ](preview/comparison.jpg) ／ [顔の位置](preview/face-audit/face.csv) ／ [頬](preview/face-audit/cheek.csv) ／ [下顎](preview/face-audit/jaw.csv)

## 顔の左右往復

[v184の比較](../nagi-fullbody-new-art-v3-tracking-v184/preview/face-audit/README.md)を基に単体と通し用の確認モーションを調整。通常の顔追従時には追加の補正をかけない。目の高さの制御と鼻の線の素材は維持した。鼻先と下地は顔の横移動に合わせて別々に調整。

- 2.133→2.167→2.200秒の顎先Xは371.5→380.5→378.0から366.0→369.5→372.0に変わり、逆行を解消。2.700→2.733秒の戻りは8.5から3.0 pxになった。VRは3.1 px。
- 左向きの往路と復路の横移動を調整。0.400秒と1.167秒の両目中心の横ずれは11.8、11.4から1.7、2.0 pxへ縮小。
- 2.000秒と2.800秒の口の横ずれは6.5、11.5から1.0、0.5 pxへ縮小。顎先は両時刻で1 px以内。
- 正面付近を中心に下顎を広げ、口と顎先を少し下げた。1.867秒と2.933秒の下顎幅の差は13.7、13.3から5.7、6.3 pxへ縮小。待機への接続と原画の短めの顎を残した。

## 計測と確認範囲

[鼻の移動幅を合わせたVR alpha44](../nagi-fullbody-new-art-v3-tracking-v183/preview/nagi-vr/README.md)と通しF398〜494を30 fpsで照合。横髪の動きは評価外。圧縮前の640×960映像を顔部分で2倍に拡大した座標。幅は目から顎までの76%の高さ。輪郭は肌の境界とVRの投影メッシュで測るため概算。目はまばたきを除いた84コマで比較。v184に対する目の高さの推定差は左最大0.26、右最大0.30 px。

| VRとの差の絶対値の平均（px） | v184 | v185 |
|---|---:|---:|
| 両目中心X | 4.11 | 1.60 |
| 鼻X | 2.55 | 0.88 |
| 口X | 5.47 | 1.40 |
| 口Y | 9.02 | 5.97 |
| 顎先X | 4.56 | 1.78 |
| 顎先Y | 13.05 | 10.34 |
| 下顎幅 | 6.43 | 3.92 |

[集計](preview/summary.json) ／ [Cubism Core検証](preview/verification.json) ／ [通しの音声同期](preview/continuity-check.json)

単体97コマと通し567コマを確認。鼻先の暗線は両方の各97コマで1成分。単体の始終は完全一致。通しの変更はF399〜493のみで、ほかのコマはv184と画素単位で一致。モデルの参照、ZIP内の全ファイルを検証。VTube Studio実機と実カメラは未確認。

再作成は[v184](../nagi-fullbody-new-art-v3-tracking-v184/README.md)の手順で版を1つ進め、source/continuity.py まで実行。preview/face-audit/audit.py にv183、v185の作業先を渡す。source/reference.py は同じ引数の後にv184作業先、source/check.py はv185作業先を指定。v183のVR比較用連番とscreen.npzを使用。

瀬尾凪 ／ こまいろ日和・校内くらし試作部 ／ [CC BY 4.0](../../LICENSE.md)。VRM作者 こまいろ日和 / Komairo Hiyori。[VRoid素材と利用条件](https://github.com/tyamada/manga-prompt-kit/blob/b32999823311a5f5da168e681ef71d47b7fc43f9/vrmodel/nagi/README.md)。比較用に切り出し・拡大・計測線を追加。区間動画は無音。全編は VOICEVOX:波音リツ（アクセント試聴版3）。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)を参照。
