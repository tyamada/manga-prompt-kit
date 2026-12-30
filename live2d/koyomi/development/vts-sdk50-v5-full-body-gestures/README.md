# 小坂こよみ VTube Studio用 v5 全身・右腕3ポーズ

> [この版の移行済みファイル](https://github.com/tyamada/koyomi-live2d/tree/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/vts-sdk50-v5-full-body-gestures) · [制作時の配置を復元する手順](../../../koyomi-legacy.md#restore-koyomi-688)
> 以下の相対パスや制作コマンドは復元した作業フォルダーを基準にしています。旧版の動画・配布ZIP・編集原本・利用条件は、このページの個別リンクも確認してください。

全身開発版v4（`4e13dba4aa6b54331985a2040957350423e10e52`）を基準に、小さなガッツポーズ、ひらめきの指立て、挨拶の手振りを追加しました。腕を上げるときは袖・手と脇の補正を同時に切り替えます。通常姿勢ではv4のテクスチャとメッシュを使います。

- [VTube Studio用SDK 5.0 ZIP](koyomi-vts-v5-full-body-gestures-sdk50.zip)
- [モデル入口](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/vts-sdk50-v5-full-body-gestures/koyomi-vts-v5-full-body-gestures/koyomi-vts-v5-full-body-gestures.model3.json) ・ [Cubism編集データ](https://raw.githubusercontent.com/tyamada/koyomi-live2d/391e752ceae40c38a98fe2301a01b90523bf2bf8/development/vts-sdk50-v5-full-body-gestures/koyomi-vts-v5.cmo3) ・ [配置済み作画PSD](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/vts-sdk50-v5-full-body-gestures/source/koyomi-v5-gesture-parts.psd)

編集原本は[新公開元](https://github.com/tyamada/koyomi-live2d/blob/391e752ceae40c38a98fe2301a01b90523bf2bf8/development/vts-sdk50-v5-full-body-gestures/README.md)に移行しました。Mac版Cubism Editor 5.3.05 FREE版でコピーを開いた際、右腕3ポーズと胴体の原画参照4件、右目の笑顔と体の傾きのパラメータ階層2件が自動復旧されました。FREE版の保存制限により、復旧後の保存と再読み込みは未検証です。制作素材一式は含まれません。原本のSHA-256は[新公開元の照合表](https://github.com/tyamada/koyomi-live2d/blob/391e752ceae40c38a98fe2301a01b90523bf2bf8/SHA256SUMS)で確認できます。

## 導入と操作

ZIPを展開し、`koyomi-vts-v5-full-body-gestures` をVTube Studioの `Live2DModels` にコピーして選びます。MacではVTube Studioを前面にした状態で、キーボード上段の数字キーを使います。全身が見切れる場合はモデルを縮小します。

| キー | 演技 | 長さ |
| --- | --- | --- |
| 7 | 小さなガッツポーズ | 約1.2秒 |
| 8 | ひらめきの指立て | 約1.4秒 |
| 9 | 挨拶の手振り | 約1.8秒 |

腕はポーズ絵を切り替え、手振りの最中は手先側が揺れます。各モーションの末尾で通常姿勢に戻ります。袖の形の切り替えは段階式です。既存の6表情、顔・視線・口・呼吸、自己紹介モーションと髪揺れを引き継いでいます。腕の単独モーションが操作するのは下記の腕パラメータです。

| パラメータ | 既定値 | 使用値 |
| --- | ---: | --- |
| `ParamArmPoseR` | 0 | 0 通常、1 ガッツポーズ、2 指立て、3 手振り |
| `ParamArmRaisedR` | 0 | 0 通常、1 肩・脇を上げた腕に合わせる |
| `ParamArmWaveR` | 0 | −1〜+1、手振り中の手先の揺れ |

## 確認動画と計測

- [v4・v5比較](https://raw.githubusercontent.com/tyamada/koyomi-live2d/45b1724c029d682c75918399cc0f0813c18f3201/development/vts-sdk50-v5-full-body-gestures/preview/koyomi-v4-v5-gestures-comparison.mp4) — 左v4、右v5。同じ全身画角で、0秒から通常、3秒台からガッツポーズ、6秒台から指立て、9秒台から手振りです。
- [採用音声I付き通し再生](https://raw.githubusercontent.com/tyamada/koyomi-live2d/45b1724c029d682c75918399cc0f0813c18f3201/development/vts-sdk50-v5-full-body-gestures/preview/koyomi-v5-voice-i-gestures.mp4) — 約0.9秒で手振り、3.5秒で指立てと発話、6.7秒でガッツポーズを確認できます。開口カーブと音声は元の時間軸で使っています。
- [Cubism Core計測](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/vts-sdk50-v5-full-body-gestures/verification.json) — 正面と顔X ±8°で、胴体の動き・呼吸と、両目・片目のまばたき・発話を重ねた288条件を確認しました。通常姿勢でv4と描画が一致し、腕の切り替えによる顔や靴の頂点移動を検出しませんでした。
- [Mac版VTube Studioのホットキー計測](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/vts-sdk50-v5-full-body-gestures/vts-api.json) ・ [まばたきと6表情](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/vts-sdk50-v5-full-body-gestures/vts-extra.json) — Steam版1.35.10で、数字キーと公式APIの両方から各ポーズを実行しました。カメラなしで、各ポーズでの発話・片目の閉眼と通常姿勢への復帰を確認しました。短い閉眼試験は9条件、実測の入力保持時間は約140〜159 msです。6表情を個別に呼び出し、閉眼・縦視線・開口の出力を記録しました。

確認動画はCubism Coreで描画しています。実カメラ・マイク追従、および採用音声IをVTube Studio内で直接鳴らしたときの遅延は未計測です。

## 利用条件

独自モデル・素材・映像・測定資料は、権利の存在と保有の範囲で [CC BY 4.0](koyomi-vts-v5-full-body-gestures/LICENSE.md) です。音声付き動画の **VOICEVOX:春日部つむぎ（ノーマル／採用音声I）** は適用対象外です。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/) ・ [春日部つむぎ公式規約](https://tsumugi-official.studio.site/rule)。ZIPには単体WAV・全画面録画を含めていません。
