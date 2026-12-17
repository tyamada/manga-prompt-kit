# 瀬尾凪 全身原画v3 フェーズ2.5 開発版 v184

[3版比較・半速](preview/v183-v184-alpha44.mp4) ／ [代表7コマ](preview/comparison.jpg) ／ [等速比較](preview/v183-v184-turn-continuity.mp4) ／ [単体比較](preview/v183-v184-turn.mp4) ／ [全6モーション](preview/continuity-v184-ritsu.mp4) ／ [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v184-VTS.zip)

「顔の左右往復」の単体と通しで左向きの口を左に寄せ、右向きの往路と復路で目・鼻・口・輪郭の横位置を補正。顎先が浮く区間は下に補い、動作中の正面付近で下顎を少し長く広くした。開始・終了は待機の形を維持。通常の顔追従にはこの補正を加えない。

## 比較

左からv183、v184、[VR alpha44の鼻の移動幅を合わせた版](../nagi-fullbody-new-art-v3-tracking-v183/preview/nagi-vr/README.md)。横髪は評価外。時刻は元の30 fps、区間F0は通しF398。通しの顔を2倍に拡大した座標で計測。[97コマの測定表](preview/metrics.csv)では閉眼中の虹彩を除外。口は唇の線、顎先は肌領域の下端、幅は目から顎までの76%の高さを使用。VRは顎の頂点と顔メッシュを使用するため輪郭差は概算。

| 区間秒 | 指標 | v183 | v184 |
|---|---|---:|---:|
| 0.400〜1.200 | 口の横位置のVRとの平均絶対差 | 18.2 px | 5.4 px |
| 2.000 | 両目中心の横ずれ | 13.3 px | 4.6 px |
| 2.800 | 両目中心の横ずれ | 17.0 px | 6.8 px |
| 2.133〜2.233、2.600〜2.667 | 顎先Yの範囲 | 367〜368 px | 372〜373 px |
| 1.600 | 下顎幅 | 78 px | 81 px |

1.600秒のVRは幅88.7 px、顎先Yは387.3 px。v184はY377 pxで、原画の短めの顎を残した。0.800秒の口はv183から左へ10 px移動。前後原画に近かった位置からVR側へ寄せている。2.800秒の口はVRより左に11.5 px残る。

## 確認済みの範囲

Cubism Coreで[単体97コマ](preview/turn-v184.mp4)と[通し567コマ](preview/verification.json)を確認。単体の始終は完全一致。単体と[通し内の区間](preview/turn-continuity-v184.mp4)の各97コマで、鼻先付近の暗線は1成分。ほかのモーションファイルはv183と同一。変形器追加後、対象区間外の通し描画には640×960の1コマあたり最大9画素の差があり、階調差2超は最大3画素。モデル参照、ZIP内容、各動画の全フレームと[通し音声の同期](preview/continuity-check.json)を確認。VTube Studio実機と実カメラは未確認。

再作成はv183の作業データを基に source/prepare.py、[共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)、source/verify.py、source/compare.ps1、source/continuity.py の順。[v183の手順](../nagi-fullbody-new-art-v3-tracking-v183/README.md)の版を1つ進め、最後に source/measure.py にv183とv184の作業先を渡す。v183のnagi-vr作業先にあるalpha44の計測値とmatched連番を使用。

瀬尾凪 ／ こまいろ日和・校内くらし試作部 ／ [CC BY 4.0](../../LICENSE.md)。VRM作者 こまいろ日和 / Komairo Hiyori。[VRoid素材と利用条件](https://github.com/tyamada/manga-prompt-kit/blob/b32999823311a5f5da168e681ef71d47b7fc43f9/vrmodel/nagi/README.md)。比較用に切り出し・拡大。区間動画は無音。全編は VOICEVOX:波音リツ（アクセント試聴版3）。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)を参照。
