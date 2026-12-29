# v41：連続モーフ用の中間原画・準備版

**これは原画と仮分割PSDの準備版です。Cubismへの組み込み、まばたき・口のリグ、連続モーフの実行確認は未完了です。実行モデルの完成版ではありません。** [v40の確認モデル](../v40-right80-switching/README.md)と[通常配布v38](../../README.md)は変更していません。

![向きの比較](https://raw.githubusercontent.com/tyamada/koyomi-live2d/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v41-intermediate-art/preview/angle-reference-sheet.jpg)

45度側と右80度側の間をつなぐため、遠い目と頬が少し見える中間原画候補Cを作成しました。「約60度」は作画上の呼称で、物理角度の計測値ではありません。髪留め1個・栗色のボブ・茶色の瞳・丸い顔立ちを参照しています。頭の大きさ・首位置・細部の顔立ちはモデルへ合わせる調整が必要です。

## 新公開元の制作資料

[原画・仮分割PSD・配置記録](https://github.com/tyamada/koyomi-live2d/tree/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v41-intermediate-art/source)をまとめて使う場合は、作業用コピーの `source/` に元のファイル名で配置してください。

- [中間原画候補C](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v41-intermediate-art/source/right60-candidate-C.png)
- [目・眉・口を外した下塗り](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v41-intermediate-art/source/right60-underpaint.png)
- [仮分割PSD](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v41-intermediate-art/source/right60-parts-draft.psd)：**8表示パーツ＋非表示の下塗り1層**。後ろ髪、顔・耳・首、前髪・髪留め、近い目、遠い目、近い眉、遠い眉、閉じ口を仮分割しています。
- [パーツと確認結果](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v41-intermediate-art/source/parts.json)・[仮分割マスク](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v41-intermediate-art/source/extraction-masks.json)・[目鼻口等の仮対応点](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v41-intermediate-art/source/landmarks-draft.json)
- [仮分割した9枚のPNG（新公開元）](https://github.com/tyamada/koyomi-live2d/tree/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v41-intermediate-art/source/right60-parts-draft)
- [生成条件とプロンプト](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v41-intermediate-art/source/generation-prompts.json)

原画候補と下塗りは、既存画像を参照した画像生成で作成しました。分割では元の画素を抽出し、下塗りを別の非表示レイヤーに保管しています。通常の重ね合わせで原画を再構成したとき、PNGの差は0、PSDを開き直した差は色が最大1/255・透明度0でした。[検証記録](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v41-intermediate-art/verification/source-check.json)。

## 未完了事項

仮分割の境界は未仕上げです。内部の透明度が主に253/255となっていること、透明境界に微小な独立画素7個があることも記録しています。近い目・遠い目はまだ全体を一つずつ切り出した段階で、白目・虹彩・まぶた・閉じ線の分離、口内・上下唇・舌の開閉用分離はこれからです。仮対応点は画像座標であり、Cubismの座標ではありません。

次に境界と透明度を仕上げ、45度・中間・80度の輪郭とパーツの隠れ方を合わせ、Cubismで連続変形を作成します。採用音声I・既存6表情・v39の開閉の保持は、組み込み後に改めて確認します。**この静止画比較を、連続モーフや音声同期の確認動画として扱わないでください。**

## 出典と利用条件

© 2026 こまいろ日和（Komairo Hiyori）／校内くらし試作部。『ためし部』小坂こよみの45度と右80度の素材を参考に、中間原画候補Cと顔の下塗りを画像生成で作成しました。仮分割には元画像から抽出したパーツを使っています。

独自原画・編集素材・文書・検証記録は、権利を保有する範囲で **CC BY 4.0** で提供します。再利用の際は作者・出典・ライセンスへのリンクを示し、改変した場合はその旨を明記してください。新公開元の[v41の利用条件](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v41-intermediate-art/LICENSE.md)と[制作クレジット](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v41-intermediate-art/CREDITS.md)もご覧ください。

この準備版には音声、単体WAV、録画、アプリ、SDKを含みません。既存版の合成音声（VOICEVOX:春日部つむぎ）はCC BY 4.0の対象外です。[旧公開元の利用条件](../../LICENSE.md)も引き続き適用されます。
