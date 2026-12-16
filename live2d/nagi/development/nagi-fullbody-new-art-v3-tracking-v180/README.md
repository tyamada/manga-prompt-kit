# 瀬尾凪 全身原画v3 フェーズ2.5 v180「顔の左右往復」

[通し区間の拡大比較（左v179・右v180）](preview/v179-v180-turn-continuity.mp4) ／ [通し区間のみ](preview/turn-continuity-v180.mp4) ／ [単体版の比較](preview/v179-v180-turn.mp4) ／ [単体版](preview/turn-v180.mp4) ／ [音声付き全6動作](preview/continuity-v180-ritsu.mp4)

[VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v180-VTS.zip) ／ [モデル設定](runtime/nagi-fullbody-new-art-v3-tracking-v180.model3.json) ／ [単体モーション](runtime/motions/TurnCheck.motion3.json) ／ [通しモーション](runtime/motions/ContinuityCheck.motion3.json)

## 調整

[v179の全97コマ比較](../nagi-fullbody-new-art-v3-tracking-v179/preview/turn-audit/README.md)と[中間原画の時刻表](../nagi-fullbody-new-art-v3-turn-midpoints-v1/README.md)を参照。30 fps。区間のFに398を加えると通しFになる。単体版は目を開いたまま、通し版はまばたきと考える表情を含む。

- [頬・顎・目・口の通し版比較](preview/outline-continuity.png) ／ [単体版比較](preview/outline-solo.png)。左から原画、v179、v180。橙は原画、水色はモデルの顎。既存の顔の変形に ParamNagiContour を追加し、頬・顎先の横移動を目・口の位置補正と合わせた。F50〜59、F94だけでなく、前後を含めて調整。通し版のF48〜64は視線も調整した。通常追従では輪郭補正の初期値は0。
- [顎先の移動](preview/speed.png)。F63〜67（2.100〜2.233秒）で右への移動量は7、10、10、0、1から6、7、6、4、3 px。F81〜84（2.700〜2.800秒）の左への移動量は4、12、8、8から6、6、6、7 px。直前のコマからの差を示す。F64は既存の胸上案と全身案で向きが異なるため、前後の流れを優先した。
- [F84の前後](preview/return.png)。2.800秒（通し16.067秒）の顔向き入力を8.008164から8.32へ変更し、顎・耳・前髪が1コマだけ硬くなる絵を避けた。顎周辺の鮮明さの指標はF83→84→85で78→462→101から53→69→87に変化した。
- [F49の前後](preview/blink.png)。1.633秒（通し14.900秒）の開眼入力を両目とも0.103516から0.30に変更。閉眼線を残さず細目を経てF50の半目に戻す。

## 検証範囲

[原画との差](preview/art.csv) ／ [顎先と鮮明さの全97コマ](preview/motion.csv) ／ [Cubism Core検証](preview/verification.json) ／ [音声・通し動画](preview/continuity-check.json)

非圧縮の胸上を640×768に拡大し、v179と同じ手法で再計測。肌色領域の下端を顎先とし、Y330・345で両頬のX座標を比較した。輪郭や薄い口の検出には数pxの誤差がある。前回はMP4を計測したため値に若干の差がある。顎先の横差の絶対値はF50、53、56、59、94で順に11、4、6、5、8から5、0、1、1、4 pxに縮小。原画に急に合わせると動きが反転するため、F50と94には差を残した。通し版のF50と94は半目と閉眼のため瞳の比較を空欄とし、単体版で確認。通し版のF53・56・59では画面右の瞳に5〜6 pxの横差が残る。

単体97コマと通し567コマのうち各41コマで変化。通しの他526コマはv179と画素単位で一致。全コマのY242以降も同一。単体の初終端は一致。モデル・ホットキーの参照とZIP内ファイルを検証し、区間動画4本各97コマと全編567コマを復号した。Windows版VTube Studioでの再生と実カメラ・マイク入力は未確認。

## 再作成

v179の編集用素材と通しRGB、JDK 17以降、Cubism 5.3、Python、NumPy、OpenCV、Pillow、FFmpegを使用。

1. `python source/prepare.py <v179作業先> <新規作業先>` を実行し、[共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)に `-BuildDirectory <新規作業先> -Javac <javac.exe>` を指定。
2. `python source/verify.py <v179作業先> <新規作業先> <Cubismのapp>`、`python source/measure.py <v179作業先> <新規作業先>`、PowerShellで `./source/compare.ps1 <v179作業先> <新規作業先>` を実行。
3. `python source/continuity.py <通しRGB> <採用音声WAV>` で全編を書き出す。

瀬尾凪 ／ こまいろ日和 ／ [CC BY 4.0](../../LICENSE.md)。全編の音声は **VOICEVOX:波音リツ**。[アクセント試聴版3](../nagi-angle-xyz-v30/narration-v2-accent-preview-3-query.json)を0秒から使用し1・5・10秒から各1秒を照合。時間差は各0サンプル。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用される。区間動画は無音。

[顔の輪郭の再比較結果](preview/turn-audit/README.md) ／ [全97コマの原画比較ページ](preview/turn-audit/index.html)
