# 瀬尾凪 全身原画v3 フェーズ2.5 v179「口の開閉」調整

[単体動画](preview/mouth-v179.mp4) ／ [拡大比較（左v178・右v179）](preview/v178-v179-mouth.mp4) ／ [原画との比較](preview/focus.png) ／ [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v179-VTS.zip) ／ [モデル設定](runtime/nagi-fullbody-new-art-v3-tracking-v179.model3.json)

[v178の全コマ比較](../nagi-fullbody-new-art-v3-tracking-v178/preview/mouth-audit/README.md)に基づき、[通し確認](runtime/motions/ContinuityCheck.motion3.json)末尾の無音区間を修正した。動画は30 fps、F0〜62。通しの時刻は動画秒に16.800を、フレーム番号は504を加える。

## 調整した範囲

- [眉とまばたき](preview/eyes.png)　区間全体で ParamNagiTurnClean を有効にし、原画の眉と重なる追従眉を非表示にした。F14（0.467秒）は[半目の中間原画](../nagi-fullbody-new-art-v3-mouth-midpoints-v1/art/mouth-0500.png)の目を縦に縮めて低めに置き、F13の閉眼とF15の半目の間を一つのまぶたでつないだ。
- [最大開口](preview/maximum.png)　前版はF26の絵をそのまま保っていた。今回は[開口100%原画](../nagi-fullbody-new-art-v3-expression-art-v2/art/mouth-100.png)の輪郭と上側の白い帯を取り入れた。F25〜27で徐々に大きくし、F28〜36（0.933〜1.200秒）で保持、F37〜39で元の中間原画へ戻す。
- [閉じ際](preview/closing.png)　F48（1.600秒）は[開口18%原画](../nagi-fullbody-new-art-v3-expression-art-v2/art/mouth-018.png)に沿った横長の形にし、下中央の突起を除いた。F46〜50で幅・高さ・濃さを変え、F51の細い口につなげた。

## 確認範囲

[Cubism Coreの検証記録](preview/verification.json) ／ [全63コマの口の推移](preview/mouth.csv) ／ [原画との照合](preview/art-check.csv)

通し567コマのうち、先頭504コマはv178と画素単位で一致。眉を除く目の変更はF14のみ、口の変更はF25〜39とF46〜50のみ。非圧縮描画で最大開口F28〜36、閉口F53〜62はそれぞれ保持中に同一。閉口は修正後のF0とも一致。通し以外のモーションは前版と同一。モデル・ホットキーの参照、ZIP内の43ファイルとruntimeの一致、動画2本各63コマの復号を確認した。

測定は単体動画の640×768画面で、x=302〜349、y=326〜360。緑成分185未満の範囲を口の幅・高さの目安にした。前コマ差と原画との差は同じ矩形のRGB平均絶対差（0〜255）。既存原画は右66、下82 pxの固定位置で照合。線の太さや動画圧縮の影響を含む。

今回の補正は通し確認用。通常のカメラ・マイク追従だけでは有効にならない。Windows版VTube Studioでの再生と実カメラ・実マイク入力は未確認。

## 再作成

v178の編集用素材と非圧縮描画、JDK 17以降、Cubism 5.3、Python、NumPy、OpenCV、Pillow、FFmpegを使用。

1. `python source/prepare.py <v178作業先> <新規作業先> <JDKのbin>` を実行し、[共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)に `-BuildDirectory <新規作業先> -Javac <javac.exe>` を渡す。
2. `python source/verify.py <v178作業先> <新規作業先> <Cubismのapp>`、PowerShellで `./source/compare.ps1 <v178作業先> <新規作業先>`、`python source/measure.py` の順に実行する。

瀬尾凪 ／ こまいろ日和（Komairo Hiyori） ／ [CC BY 4.0](../../LICENSE.md)

## 全6モーションの通し確認

[音声付き動画（全身・拡大）](preview/continuity-v179-ritsu.mp4) ／ [検証記録](preview/continuity-check.json) ／ [動画の作成手順を実装したファイル](source/continuity.py)

Cubism Coreで描画した全567コマを1600×960、30 fps、18.900秒で収録。左は全身、右は上半身で、顔の左右往復から顔を拡大。右下は通し時刻と0始まりのフレーム番号。各表示はモーションの開始時刻で切り替わる。

| 開始秒 | 通しF | 表示 |
|---:|---:|---|
| 0.000 | 0 | 待機 |
| 0.500 | 15 | 手を振る |
| 3.500 | 105 | 説明 |
| 6.600 | 198 | お礼 |
| 9.567 | 287 | 左右の重心移動 |
| 13.267 | 398 | 顔の左右往復 |
| 16.800 | 504 | 口の開閉 |

音声は **VOICEVOX:波音リツ**。[アクセント試聴版3の合成設定](../nagi-angle-xyz-v30/narration-v2-accent-preview-3-query.json)による採用音声を0秒から再生し、約13.003秒以降は無音。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用される。

再作成には `python source/continuity.py <通し描画のRGBファイル> <採用音声のWAV>` を使用。全コマを復号して描画と照合し、原音の1・5・10秒から各1秒間の波形を比較して時間差がいずれも0サンプルであることを確認した。モデルとZIPは変更していない。

[通し全567コマの比較所見](preview/continuity-audit/README.md) ／ [動画と原画のコマ別比較](preview/continuity-audit/index.html)

[顔の左右往復・全97コマの輪郭と表情の照合](preview/turn-audit/README.md) ／ [頬・顎先の比較画面](preview/turn-audit/index.html)
