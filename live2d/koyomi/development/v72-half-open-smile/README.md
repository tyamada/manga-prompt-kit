# 小坂こよみ v72 半目から閉眼までの左笑い目

[v71](../v71-left-eyelid-curve/README.md)を基準に、左の笑い目が半目でもまぶたと白目のクリッピングに効くようにしました。開きが小さくなるにつれてまぶたの変形量を減らし、閉眼付近ではv71と同じ一本の線につなぎます。既定値とパラメータ範囲は同じです。

[実行用モデル一式](https://github.com/tyamada/koyomi-live2d/tree/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v72-half-open-smile/runtime) · [モデル設定](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v72-half-open-smile/runtime/koyomi-v72.model3.json) · [Cubism編集データ](koyomi-v72.cmo3) · [音声付き比較動画](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v72-half-open-smile/preview/koyomi-v71-v72-smile-comparison.mp4) · [静止画比較](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v72-half-open-smile/preview/comparison.jpg) · [測定結果](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v72-half-open-smile/verification.json)

再生には、新公開元の `runtime` フォルダーを階層ごと取得し、フォルダー内の `koyomi-v72.model3.json` を開いてください。

Cubism Coreで正面と顔X±8度を含む864通りを比較しました。開き0.45、笑い目0から1で、左のまぶた・白目の頂点は正面で最大約7.2 px（原画座標）動きました。v71の同条件では0 pxでした。変形の対象は左の上下まぶたと白目のメッシュです。閉眼時の一本線、左右の虹彩と瞳孔、右目、口、呼吸、体の傾きは照合した条件で維持されています。

比較動画では同じ画角・音声・開口カーブを使用し、正面、顔X −8度、＋8度の順で、半目から閉眼へまばたきする様子を並べています。左がv71、右がv72です。Cubism Coreで描画しました。Cubism Viewerでのv72の再生・音声同期は未検証です。

独自素材と動画の映像には、権利の存在と保有の範囲で [CC BY 4.0](../../LICENSE.md) を適用します。比較動画の音声は **VOICEVOX:春日部つむぎ**（ノーマル）で、CC BY 4.0の対象外です。
