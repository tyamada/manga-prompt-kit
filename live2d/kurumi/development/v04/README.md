# 三輪くるみ Live2D v04 正面リグ開発版

Cubismの編集原本と実行モデルに、左右のまばたきと口の連続変形を組み込みました。左右の目と口はそれぞれ一枚のメッシュで開閉し、v02の閉じ線メッシュは開閉の全域で透明にしています。

| ファイル | 内容 |
| --- | --- |
| [Cubism Editor用CMO3](source/kurumi-v04-front.cmo3) | 正面のまばたきと口のキーフォームを含む編集原本 |
| [Viewer用モデル](runtime/kurumi-v04-front.model3.json) | 同じフォルダーのテクスチャと2モーションを参照 |
| [v02とv04の開閉比較](preview/kurumi-v04-front-comparison.jpg) | 0、25、50、100%での正面表示 |
| [音声付き30秒動画](preview/kurumi-v04-front-speech.mp4) | 四国めたん（ノーマル）の音声と正面のまばたき・発話 |
| [検証記録](verification/rig-check.json) | 3パラメータの開閉検証、実行ファイルのチェックサム、動画の検証 |

## 操作と検証

Cubism Viewer 5.3.05で `runtime` 内の `.model3.json` を開き、ツリーの `motions` から `FrontControls` または `FrontSpeech` のファイルを選んで再生します。手動で確認する場合は `ParamEyeLOpen`、`ParamEyeROpen`、`ParamMouthOpenY` を0〜1で調整します。L/Rはキャラクター本人の左右です。

Viewer 5.3.05でモデルを読み込み、`FrontControls` のループ再生を確認しました。Cubism Coreでは3パラメータを各10段階で個別に確認しました。いずれの値でも従来の閉じ線の不透明度は0で、対応する目または口のメッシュの高さだけが連続して変わります。全開時の頂点とテクスチャはv02と一致します。

30秒動画はCubism Coreで実行モデルを評価したオフライン描画です。映像と音声はともに0秒から書き出し、音声を後からずらす補正は行っていません。合成元と動画から復号した音声の時間差は24 kHzで0サンプルでした。Viewerの音声付き収録経路の遅延は未測定です。

閉眼時はメッシュの縦変形で虹彩も圧縮されます。まぶたで虹彩を隠す方式は[v03の作画試作](../v03/README.md)にあります。v04の閉じ口はv02の通常顔から形が変わっています。編集用の絵素材は[v02のパーツ分けPSD](../v02/source/kurumi-v02-front.psd)を引き継いでいます。右80度までの顔向き、6表情、髪揺れ、手の動作は制作中です。

## クレジットと利用条件

キャラクター・採用原画はこまいろ日和 / Komairo Hiyori。独自のモデル、モーション、文書と動画の映像部分には、権利を保有する範囲で [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.ja) を適用します。合成音声はCC BY 4.0の対象外です。音声クレジットは **VOICEVOX:四国めたん**（ノーマル）です。[利用条件と音声規約](../v01/README.md#利用条件)
