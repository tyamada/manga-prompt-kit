# 瀬尾凪 全身v17 マイク確認用

[VTube Studio用 SDK 5.0 ZIP](nagi-v17-mic-check-vtube-studio-sdk50.zip) · [runtimeの入口](runtime/nagi-v17-mic-check/nagi-v17-fullbody.model3.json) · [公開版v17](../nagi-fullbody-temple-v17/)

全身v17の口の開閉にマイク音量を割り当てた確認用モデルです。VTube Studioの入力 `VoiceVolume` を `ParamMouthOpenY` に割り当て、入力0.035〜0.60を出力0〜2.1へ対応させています。範囲外は上下限に収めます。顔の向き、まばたき、視線の割り当てと3動作のホットキーは公開版v17と同じです。

1. ZIPを展開し、`nagi-v17-mic-check` フォルダーをVTube Studioの `Live2DModels` に置きます。
2. モデル一覧から `nagi-v17-mic-check` を選びます。
3. VTube Studioのリップシンク設定で使用するマイクを選び、マイク入力を有効にします。無音時と発声時で口の開きが変わるか確認します。[VTube Studio公式のリップシンク設定](https://github.com/DenchiSoft/VTubeStudio/wiki/Lipsync)

Steam版 VTube Studio 1.35.10で両モデルの読み込みを確認済みです。実際の発声に対する反応と音量のしきい値は未検証です。[公開ページのマイク確認用ZIP](https://tyamada.github.io/manga-prompt-kit/#nagi-v17-mic-check)

瀬尾凪／こまいろ日和。[利用条件](../../LICENSE.md)
