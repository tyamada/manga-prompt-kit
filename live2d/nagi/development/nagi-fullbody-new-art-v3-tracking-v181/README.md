# 瀬尾凪 全身原画v3 フェーズ2.5 開発版 v181

[顔の左右往復の比較動画](preview/v180-v181-turn-continuity.mp4)（左 v180、右 v181） ／ [単体比較](preview/v180-v181-turn.mp4) ／ [全6モーション](preview/continuity-v181-ritsu.mp4) ／ [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v181-VTS.zip)

[v180の輪郭比較](../nagi-fullbody-new-art-v3-tracking-v180/preview/turn-audit/README.md)をもとに、単体と通しの確認モーションを調整した。30 fps、区間の先頭をF0とする。通しでは398コマを加算する。

## 画面右の頬と顎先

[前後5コマ](preview/cheek.png)は上がv180、下がv181。顔と前髪の重なる部分を ParamNagiRightCheek で一緒に動かし、F65では ParamNagiContour も補正した。

| 区間秒 | 通し秒 | 頬X v180 → v181 | 顎先 (X, Y) 両版 |
|---|---|---|---|
| 2.133 | 15.400 | 395 → 395 | (362, 368) |
| 2.167 | 15.433 | 393 → 397 | (368, 367) |
| 2.200 | 15.467 | 399 → 400 | (374, 368) |

[全97コマの計測](preview/contours.csv)。表は全編MP4の上部中央を2倍にした640×768画像での推定位置（px）。頬は高さ324〜350の肌の右端の中央値。顎先は最下端付近の横位置の中央値と最下端の高さ。F63〜67の顎先座標は全編MP4と圧縮前のそれぞれでv180と一致。頬の逆行は単体・区間動画でも見られない。

## 正面との切り替え

[開始と終了の連続画像](preview/endpoints.png)では各組の上がv180、下がv181。正面素材 TurnHead064 の顎と耳を使い、ParamNagiRestEdge でF1〜4とF92〜95に輪郭の切り替えを分散した。戻りでは耳を固定したまま顎の線を正面へ移動する。目や前髪の線質差は今回の対象外。

[前後コマ差](preview/edges.csv)は通しの圧縮前RGBで、顎先・左右の耳の小領域ごとに前コマからの画素値の絶対差を平均した値（0〜255）。位置と線の濃さの両方を反映する。

## 確認範囲

[Cubism Coreでの比較](preview/verification.json)では単体97コマと通し567コマのうち、変更はそれぞれ区間F1〜4、64〜66、92〜95の11コマ。ほかのコマと全コマの画像上端から242行目以降（0起算）はv180と画素一致。単体の先頭と末尾も一致。ZIP内の全ファイルをruntimeと照合。VTube Studio実機、カメラ、マイクでの動作は未確認。

## 再作成

v180の編集用素材と比較用RGB、JDK 17以降、Cubism 5.3、Python、NumPy、OpenCV、Pillow、FFmpegを使用。

1. `python source/prepare.py <v180作業先> <新規作業先>` を実行し、[共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)に `-BuildDirectory <新規作業先> -Javac <javac.exe>` を指定。
2. `python source/verify.py <v180作業先> <新規作業先> <Cubismのapp>`、PowerShellで `./source/compare.ps1 <v180作業先> <新規作業先>` を実行。
3. `python source/continuity.py <新規作業先>/compare/continuity-v181.rgb <採用音声WAV>` で全編を書き出し、`python source/measure.py <v180作業先> <新規作業先>` で計測する。

瀬尾凪 ／ こまいろ日和 ／ [CC BY 4.0](../../LICENSE.md)。全編の音声は **VOICEVOX:波音リツ**。[アクセント試聴版3](../nagi-angle-xyz-v30/narration-v2-accent-preview-3-query.json)を0秒から使用し1・5・10秒から各1秒を照合。時間差は各0サンプル。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用される。区間動画は無音。

[目と鼻の原画比較](preview/turn-audit/README.md)
