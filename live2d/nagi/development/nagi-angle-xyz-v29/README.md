# 瀬尾凪 顔角度XYZ v29（発話中の微笑み）

[組み込み用 model3.json](runtime/nagi-angle-xyz-v29.model3.json) · [編集用 CMO3](nagi-angle-xyz-v29.cmo3) · [音声付き通し比較](nagi-v28-v29-spoken-smile-comparison.mp4) · [口元の拡大比較](nagi-v28-v29-spoken-smile-detail.png) · [顔角度XYZ v28](../nagi-angle-xyz-v28/)

v28では閉口から開口へ移ると口角の上がり方が弱まり、口幅を決める ParamMouthForm だけでは微笑みを保てませんでした。既存の開口輪郭・口内・舌を共有のデフォーマで動かし、ParamMouthSmile に半開口と全開口の口角のキーを追加しました。半開口では口角を持ち上げ、全開口では丸い口形に合わせて効果を控えめにしています。

閉口・半開口・全開口と口幅の組み合わせを Cubism Core で確認しました。ParamMouthSmile の既定値は 0、範囲は 0〜1 です。紹介ショートでは既存のカーブに従い最大約 0.62 で動きます。v28のテクスチャと全モーションを引き継ぎ、通し動画の781フレームの描画差分は口元の範囲に収まりました。

比較は左がv28、右がv29です。同じ画角・波音リツの音声と既存の紹介ショート用モーションで約13秒の動画を作りました。約10.9〜11.0秒と12.0〜12.3秒で発話中の口角を比較できます。拡大画像の時刻は左上から10.70、10.98、11.15、12.02、12.30、12.55秒です。


## VTube Studio向け SDK 5.0 書き出し

[SDK 5.0版 model3.json](runtime-vts-sdk50/nagi-v29-sdk50.model3.json)を含むフォルダー一式を、VTube Studioの `Live2DModels` に配置します。Cubism Editorの「SDK 5.0 / Cubism5.0 対応」で書き出しました。既存の編集用CMO3とショート向け `runtime/` は引き続き利用できます。[VTube Studio公式の読み込み手順](https://github.com/DenchiSoft/VTubeStudio/wiki/Loading-your-own-Models)

Auto-Setup後、顔角度 `FaceAngleX/Y/Z` が `ParamAngleX/Y/Z`、左右の目の開閉 `EyeOpenLeft/Right` が `ParamEyeLOpen/ParamEyeROpen`、視線が `ParamEyeBallX/Y` に割り当てられていることを確認します。口の開閉は `MouthOpen → ParamMouthOpenY`、微笑みは `MouthSmile → ParamMouthSmile`（出力0〜1）を使用します。凪の `ParamMouthForm` は口幅の調整用です。[VTube Studio公式のパラメータ設定](https://github.com/DenchiSoft/VTubeStudio/wiki/VTS-Model-Settings)

Cubism Coreで、顔の角度Xが0・±8・±30度の向き、左右独立のまばたき、視線移動、閉口・半開口・全開口での微笑みを含む111通りを比較し、既存ランタイムと描画が一致しました。Steam版 VTube Studio 1.35.10 でモデルを読み込み、既存の紹介ショート用モーションを再生して、顔の向き・視線・口の開閉と微笑みの描画を確認しました。自動セットアップの微笑み出力は `ParamMouthForm` に割り当てられたため、試験機のモデル設定で `ParamMouthSmile` に切り替えました。試験機ではカメラ選択一覧に機器が表示されず、顔の向き・まばたき・視線・微笑みながら話す際のリアルタイム追従は未確認です。

音声クレジットは **VOICEVOX:波音リツ** です。[音声合成クエリ](narration-v2-accent-preview-3-query.json) · [VOICEVOX](https://voicevox.hiroshiba.jp/product/namine_ritsu/) · [波音リツの利用規約](https://www.canon-voice.com/terms/) · [モデル素材と動画の利用条件](../../LICENSE.md)
