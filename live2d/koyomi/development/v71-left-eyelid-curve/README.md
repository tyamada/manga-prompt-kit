# 小坂こよみ v71 左の閉眼線の太さとカーブ

[v70](../v70-single-left-eyelid/README.md)の一本の閉眼線を使い、笑顔の強さに応じて中央の線を太くし、端へ向けて細くつなぎました。中央を持ち上げ、右の笑い目と並べたときの弧を近づけています。表情の途中では左右の線にわずかな差が残ります。

[実行用モデル一式](https://github.com/tyamada/koyomi-live2d/tree/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v71-left-eyelid-curve/runtime) · [モデル設定](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v71-left-eyelid-curve/runtime/koyomi-v71.model3.json) · [Cubism編集データ](koyomi-v71.cmo3) · [Viewer比較動画](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v71-left-eyelid-curve/preview/koyomi-v70-v71-viewer-comparison.mp4) · [閉眼時の比較画像](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v71-left-eyelid-curve/preview/viewer-blink-comparison.jpg)

再生には、新公開元の `runtime` フォルダーを階層ごと取得し、フォルダー内の `koyomi-v71.model3.json` を開いてください。

Cubism Coreで1,080通りを比較しました。変更は左閉眼線の形状だけです。左笑い目の別素材は表示されず、右目、口、胴体を含む他のメッシュの頂点と全メッシュの不透明度は一致しました。呼吸と確認モーションはv70と同じファイルです。[Coreの測定結果](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v71-left-eyelid-curve/verification.json)

比較動画の左はv70、右はv71です。両方とも音声スレッドの起動順を修正したCubism Viewer 5.3.05の実録画を使用しました。両テイクの冒頭を比較用にそろえ、右側のViewerが再生した音声を収録しています。各テイクで映像と音声の間の補正は行っていません。口の動きの遅れはv70が約0.036秒、v71が約0.040秒で、v71で発話途中に遅れが増える現象は確認されませんでした。[Viewerの測定結果](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v71-left-eyelid-curve/viewer-comparison.json)

独自素材と比較動画の映像は、権利の存在と保有の範囲で [CC BY 4.0](../../LICENSE.md) を適用します。比較動画の音声は **VOICEVOX:春日部つむぎ**（ノーマル）で、CC BY 4.0の対象外です。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)・[春日部つむぎ公式規約](https://tsumugi-official.studio.site/rule)
