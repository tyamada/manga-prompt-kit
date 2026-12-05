# 瀬尾凪 顔角度XYZ v32（立ち姿と手の演技）

[VTube Studio用SDK 5.0 ZIP](nagi-v32-vtube-studio-sdk50.zip) · [ランタイム入口](nagi-v32-gestures/nagi-v32-gestures.model3.json) · [編集用CMO3](nagi-angle-xyz-v32.cmo3) · [基準のv31](../nagi-angle-xyz-v31/)

v31から派生した開発版です。足元を保ちながら、胸元、腕、腰、スカート、脚が小さく連動する待機モーションを追加しました。右手と袖を既存の作画で連動させています。

ZIP内の `nagi-v32-gestures` フォルダーをVTube Studioの `Live2DModels` に入れ、同名のモデルを選んでください。設定とホットキーを同梱しています。

| 画面ボタン | 演技 | 動き |
| --- | --- | --- |
| 1 | 右手であいさつ | 手を上げて小さく2回振り、戻す |
| 2 | 右手を添えて説明 | 手を横に差し出して戻す |
| 3 | お礼の仕草 | 右手を体の横に寄せ、重心をゆっくり移して戻す |

物理キーは `N1`・`N2`・`N3` をアプリ内用に設定しています。演技は専用パラメータ `ParamGestureArmR` と `ParamWeightShift` を使用します。既定値はともに0、リグ範囲は−1〜+1です。胸に手を添える試作では袖がスカートに隠れるため、今回のお礼は体側の動きに調整しました。

## 試写と検証

- [v31・v32の固定画角比較](nagi-v31-v32-gesture-comparison.mp4) · [v32の音声付き通し再生](nagi-v32-ritsu-gesture-preview.mp4)（約13秒）
- Cubism Coreで、あいさつの約0.9〜2秒、説明の約4.6〜5.4秒、お礼の約8.6〜9.1秒に、袖と手首、髪と肩、顎と首の重なりを確認しました。重心移動の両端で、プレビュー下端の靴の描画が中立と一致しました。
- WindowsのSteam版VTube Studio 1.35.10 でモデルを読み込み、Public API経由で3つのホットキー、あいさつの再トリガー、あいさつから説明への切り替えを試しました。239点の計測で、腕を動かしながらも合成入力による口の開閉とまばたきへの応答が続き、各試行の終点で腕の値が0に戻りました。[API実測記録](vts-hotkey-check.json)
- 実カメラ・実マイクの追従と物理キーボードでの起動は未検証です。

動画の音声は **VOICEVOX:波音リツ** です。[モデル素材の利用条件](../../LICENSE.md) · [VOICEVOX](https://voicevox.hiroshiba.jp/product/namine_ritsu/) · [波音リツの利用規約](https://www.canon-voice.com/terms/)
