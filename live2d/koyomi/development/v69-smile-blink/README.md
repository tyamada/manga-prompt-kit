# 小坂こよみ v69 左笑い目とまばたきの重なりを調整

[v68](https://github.com/tyamada/koyomi-live2d/blob/1ad702bec5bb0f0c501e5c5ed90bf2443b82d40a/development/v68-introduction-rig/README.md)を基に、左笑い目の専用線を閉眼付近だけで表示するよう調整しました。左目の開きが0.22以上では専用線を隠し、半目へ戻る途中で通常のまぶたの線と重なって見える時間を短くしました。閉眼かつ左笑い目1では専用線だけが表示されます。閉眼付近で左笑い目が中間値のときは、既存の閉眼線と専用線を短い範囲で補間します。

[実行用モデル一式](https://github.com/tyamada/koyomi-live2d/tree/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v69-smile-blink/runtime) · [モデル設定](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v69-smile-blink/runtime/koyomi-v69.model3.json) · [編集用CMO3](koyomi-v69.cmo3) · [同じ画角・音声の比較試写](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v69-smile-blink/preview/koyomi-v68-v69-comparison.mp4) · [正面と左右の比較画像](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v69-smile-blink/preview/combination-check.jpg) · [Coreの確認結果](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v69-smile-blink/verification.json)

再生には、新公開元の `runtime` フォルダーを階層ごと取得し、フォルダー内の `koyomi-v69.model3.json` を開いてください。

Cubism Coreで顔X 0・±8度と両目の開閉、笑顔、視線、発話口、呼吸、体の傾きを重ねた540通りを確認しました。左目の完全閉眼時に白目・虹彩・瞳孔が非表示になります。右目、口、頭部輪郭、胴体のメッシュの頂点と不透明度は照合した組み合わせでv68と一致しました。右45度、中間、右80度の専用補正も頂点を比較しました。既存のパラメータID・既定値・範囲を維持しています。

比較試写は左v68・右v69で、同一の音声と口の開閉値を使った12秒間の確認です。Viewerや配信アプリでの再生は未検証です。

独自素材と試写の映像は権利の存在と保有の範囲で [CC BY 4.0](../../LICENSE.md) を適用します。試写の音声は **VOICEVOX:春日部つむぎ**（ノーマル）で、CC BY 4.0の対象外です。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)・[春日部つむぎ公式規約](https://tsumugi-official.studio.site/rule)
