# 瀬尾凪 新規正面モデルの目・眉リグ v1

[編集用CMO3](nagi-new-front-eye-brow-v1.cmo3) · [目・眉と下地の追加レイヤーPSD](nagi-eye-brow-layers.psd) · [Viewer用モデル](runtime/nagi-new-front-eye-brow-v1.model3.json) · [口パク v5](../nagi-new-front-ritsu-lipsync-v5/)

新しい正面モデルの口リグ v2 に、左右独立のまばたき、視線の上下左右、眉の上下と傾きを加えました。開き目・白目・虹彩・閉じ線を分け、閉じると虹彩がまぶたの内側に隠れるよう、白目で虹彩をマスクしています。眉は前髪の下に置き、眉を動かしたときに見える元の描画位置の肌をならしました。

| 動き | パラメータ |
|---|---|
| 右目・左目の開閉 | `ParamEyeROpen` / `ParamEyeLOpen`。0で閉じ、0.5で半開き、1で開く |
| 右目・左目それぞれの視線 | `ParamEyeBallRX` / `ParamEyeBallRY`、`ParamEyeBallLX` / `ParamEyeBallLY` |
| 右眉・左眉の上下 | `ParamBrowRY` / `ParamBrowLY` |
| 右眉・左眉の傾き | `ParamBrowRAngle` / `ParamBrowLAngle` |

Cubism Viewer 5.3.05でモデルを開き、motions → **Narration** で約13秒の通常モーション、**IndependenceCheck** で左右の片目閉じ・半開き・視線・眉を重ねた確認用モーションを再生できます。両方に口パク v5 の開閉・口幅カーブを収録しています。音声を合わせる際は、モーションの音声欄にローカルのアクセント試聴版3のWAVを指定してください。

Viewerで波音リツの音声を割り当てた両モーションを通し再生し、左右それぞれの閉じ目、半開きでの虹彩の収まり、視線と眉が動く間の口形、終端の閉口を目視確認しました。眉を大きく動かしたときは、前髪に接する一部に細い跡が見えます。Cubism Coreでは、左右のパラメータが反対側を動かさないことと、開閉・口幅25通りで口の4パーツの頂点と不透明度が口パク v5 と一致することを確認しました。

確認時の音声は **VOICEVOX:波音リツ** です。[波音リツの音声利用規約](https://voicevox.hiroshiba.jp/product/namine_ritsu/) · [モデル素材の利用条件](../../LICENSE.md)
