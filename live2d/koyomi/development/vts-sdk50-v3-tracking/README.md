# 小坂こよみ VTube Studio用開発版 v3

> [この版の移行済みファイル](https://github.com/tyamada/koyomi-live2d/tree/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/vts-sdk50-v3-tracking) · [制作時の配置を復元する手順](../../../koyomi-legacy.md#restore-koyomi-688)
> 以下の相対パスや制作コマンドは復元した作業フォルダーを基準にしています。旧版の動画・配布ZIP・編集原本・利用条件は、このページの個別リンクも確認してください。

[SDK 5.0の配布ZIP](koyomi-vts-v3-sdk50.zip) · [ランタイム入口](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/vts-sdk50-v3-tracking/koyomi-vts-v3/koyomi-vts-v3.model3.json) · [編集用CMO3](koyomi-vts-v3.cmo3) · [公式API計測](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/vts-sdk50-v3-tracking/vts-api-check.json) · [Cubism Core描画比較](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/vts-sdk50-v3-tracking/cubism-core-check.csv) · [130 ms閉眼のAPI出力](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/vts-sdk50-v3-tracking/vts-blink-check.csv)

基準は[公開済みのVTube Studio用v2](https://github.com/tyamada/manga-prompt-kit/tree/06e4fdb976c8ca0d6bb948e4a055758dc6216c28/live2d/koyomi/development/vts-sdk50-v2-short-blink)（`06e4fdb976c8ca0d6bb948e4a055758dc6216c28`）です。v2が引き継いだv1の編集データ（`f533b45b583de1fd9cebf75b1e8e8acc36e4365b`）から、Cubism Editor 5.3.05でSDK 5.0として書き出しました。通常配布v38、Viewer向け公開開発版v70、全身の作業版v72（`fb8b5df8361afe72b16d65d7436503f39c46a58a`）を確認し、VTube Studioで実測済みのv2を選びました。

ZIPを展開し、`koyomi-vts-v3` をVTube Studioの `Live2DModels` に入れて選びます。追従設定を同梱しています。

## 追従の割り当て

| 対象 | VTube Studio入力 | Live2D出力と範囲 |
| --- | --- | --- |
| 顔の上下・傾き | `FaceAngleY` / `FaceAngleZ` | `ParamAngleY` / `ParamAngleZ`、各−30〜30 |
| 縦視線 | `EyeRightY` | `ParamEyeBallY`、−1〜1 |
| 左・右の眉 | `BrowLeftY` / `BrowRightY` | `ParamBrowLAdjustY` / `ParamBrowRAdjustY`、入力0〜1を−1〜1へ、入力0.5で中立 |
| 胴体X・Y・Z | `FaceAngleX` / `FaceAngleY` / `FaceAngleZ` | `ParamBodyAngleX` / `ParamBodyAngleY` / `ParamBodyAngleZ`、入力−30〜30を−10〜10へ |
| 呼吸 | VTube Studioの自動呼吸 | `ParamBreath`、0〜1 |

胴体を動かす襟より下のメッシュを分割し、X/Yはワープデフォーマ、Zと呼吸はその子の胸元メッシュで制御しました。顎・首の境界付近の頂点と髪は胴体操作から外しています。左右の眉は既存の独立リグを使用しています。6表情・髪物理・自己紹介モーションの開口カーブはv2のデータを使用しています。

Steam版VTube Studio 1.35.10で、カメラなしに公式APIの合成入力を使ってv2を27条件、v3を33条件で計測しました。正面、顔X −8°、+8°で眉の片側入力、顔の上下・傾き、縦視線、胴体XYZ、閉眼・発話の重ね合わせを確認しました。代表値は左眉約+0.69／右0.00、右眉約−0.69／左+0.01です。自動呼吸は0.001〜0.999を観測しました。130 msの両目・片目閉じは9条件で閉じる側が0.000に達し、片目閉じでは反対側が1.000を保ちました。Coreの閉眼描画で白目・虹彩の不透明度が0になることも確認しました。

## 比較動画と採用音声Iの通し再生

- [v2・v3の比較動画（16秒）](../../../../docs/media/koyomi-v2-v3-brow-body-comparison.mp4) — 左v2、右v3。0秒から左眉、4秒から右眉、8秒から胴体X、12秒から胴体Yです。VTube Studioの割り当てを踏まえ、比較では胴体以外の顔入力を中立に固定して変形を分離しています。
- [採用音声I付きの通し再生（約9秒）](../../../../docs/media/koyomi-v3-voice-i-combined.mp4) — 既存の自己紹介に眉・胸元・縦視線・呼吸を重ねました。2.8秒と8.4秒で発話中の顎・首、4.8秒でまばたきと発話の重なり、5.6秒と6.8秒で傾いたときの髪と肩を確認できます。

動画はCubism Coreの固定画角で描画しました。採用音声Iと口パク曲線は元の時間軸で使用しています。実カメラ・マイク追従と、v3のVTube Studio内での実音声同時再生の遅延は未計測です。

独自のモデル・映像・検証資料は権利の存在と保有の範囲で [CC BY 4.0](koyomi-vts-v3/LICENSE.md) です。通し再生の合成音声は **VOICEVOX:春日部つむぎ（ノーマル／採用音声I）** で、CC BY 4.0の適用対象外です。ZIPに単体WAV・全画面録画は含めていません。
