# 瀬尾凪 全身原画v3 フェーズ2.5 開発版 v182

[通しの比較動画](preview/v181-v182-turn-continuity.mp4) ／ [単体の比較動画](preview/v181-v182-turn.mp4) ／ [全6モーション](preview/continuity-v182-ritsu.mp4) ／ [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v182-VTS.zip)

[v181の原画比較](../nagi-fullbody-new-art-v3-tracking-v181/preview/turn-audit/README.md)を受け、左右それぞれの目の高さを正面待機時に合わせた。単体と通しの確認モーションで ParamNagiLevelR（画面左）と ParamNagiLevelL（画面右）を個別に設定。白目、瞳、まつ毛、閉眼線をまとめて移動する。通しでは考える表情の影響を開眼度に合わせて相殺。F23〜25では画面左の目に追加補正を入れた。視線・まばたきの入力、鼻、頬、顎の設定は維持。鼻の線が二重になる箇所は残る。

## 検証結果

[通しのコマ比較](preview/continuity-eyes.png) ／ [単体のコマ比較](preview/turn-eyes.png) ／ [全コマの計測](preview/eye-height.csv)

青い目印は待機時のY277。640×768の胸上表示で、待機時の目の周囲に最も近い位置を画像照合で推定。下表はMP4での待機時からの最大絶対差。向き、目の形や圧縮による推定誤差を含む。小数値は計算上の目安。

| 動画 | 計測コマ | 画面左 v181 → v182 | 画面右 v181 → v182 |
|---|---:|---:|---:|
| 単体 | 97 | 2.89 → 0.19 px | 2.03 → 0.27 px |
| 通し | 84 | 8.01 → 0.74 px | 13.55 → 0.24 px |

通しのF44〜51とF92〜96は開閉動作のため高さの集計から除外。単体と通しの数値はそれぞれの映像から測定。区間F0は通しF398。

[Cubism Coreの描画比較](preview/verification.json)では単体97・通し567コマを検査。補正がゼロの通し193コマにも、目の親デフォーマ追加後に各1〜4画素の差が生じた（RGB各成分の差は最大38/255）。単体の始点と終点は互いに一致。全コマのY242以降はv181と画素一致。ZIPはruntimeと全ファイルを照合済み。VTube Studio実機・カメラ・マイクは未確認。通常追従時に高さを固定する設定は加えていない。

## 再作成


v181の編集用素材と比較用RGB、JDK 17以降、Cubism 5.3、Python、NumPy、OpenCV、Pillow、FFmpegを使用。

1. `python source/prepare.py <v181作業先> <新規作業先>` を実行し、[共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)に `-BuildDirectory <新規作業先> -Javac <javac.exe>` を指定。
2. `python source/verify.py <v181作業先> <新規作業先> <Cubismのapp>`、PowerShellで `./source/compare.ps1 <v181作業先> <新規作業先>` を実行。
3. `python source/continuity.py <新規作業先>/compare/continuity-v182.rgb <採用音声WAV>` で全編を書き出し、`python source/measure.py <v181作業先> <新規作業先>` で計測する。

瀬尾凪 ／ こまいろ日和 ／ [CC BY 4.0](../../LICENSE.md)。全編の音声は **VOICEVOX:波音リツ**。[アクセント試聴版3](../nagi-angle-xyz-v30/narration-v2-accent-preview-3-query.json)を0秒から使用し1・5・10秒から各1秒を照合。時間差は各0サンプル。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用される。区間動画は無音。
