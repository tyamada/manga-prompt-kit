現在の配布は[通常版 v38](https://github.com/tyamada/koyomi-live2d)です。[開発版一覧](https://github.com/tyamada/koyomi-live2d/blob/main/development/README.md)から各版のモデルと検証記録を参照できます。以下は各試作時点の履歴です。

# こよみLive2D 開発中の資料

v22・v32〜v34・v36・v37・v39・v40・v42・v44・v50の編集原本は新公開元にあります。各版のCMO3と対象PSDを、リンク先の `development/` 以下と同じ配置で作業用に複製してください。各版のREADMEに差し替える原画名と検証結果を記載しています。[v21・v25・v26・v38の手順](https://github.com/tyamada/koyomi-live2d/blob/548f99212fa9c3fa79290d3ba61c3a7e579da3f5/README.md#旧編集原本にpsdを再インポートする)も参照できます。

v35とv43のCMO3は、各版のリンクから取得し、各版のREADMEと同じ階層にある `source/` に保存してください。両版とも原画の再インポート後の保存・再読み込みは未検証です。

v31は当時の安定配布版です。以下は初期計画の残作業を進めるための試作・資料で、完成版の機能とは区別します。

- [全体計画・完了条件](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/guides/roadmap.md)
- [v22 毛束と横顔の作業資料・再インポート手順](https://github.com/tyamada/koyomi-live2d/blob/548f99212fa9c3fa79290d3ba61c3a7e579da3f5/development/v22-hair-profile/README.md) · [横顔の下絵](https://github.com/tyamada/koyomi-live2d/blob/f75b762a0747fb94fc5b3f8cd7120c4af7885f2f/development/v22-hair-profile/reference/profile-drawing-draft.png)
  - 復元先は作業用コピーの `v22-hair-profile/` です。[検証記録](https://github.com/tyamada/koyomi-live2d/blob/f75b762a0747fb94fc5b3f8cd7120c4af7885f2f/development/v22-hair-profile/source-check.json)を直下に `source-check.json` として保存し、`native_model` が指す `source/koyomi-v22-work.cmo3` に[新公開元の編集原本](https://github.com/tyamada/koyomi-live2d/blob/548f99212fa9c3fa79290d3ba61c3a7e579da3f5/development/v22-hair-profile/source/koyomi-v22-work.cmo3)のコピーを置きます。
  - [7層PSD](https://github.com/tyamada/koyomi-live2d/blob/f75b762a0747fb94fc5b3f8cd7120c4af7885f2f/development/v22-hair-profile/source/hair-seven-layers.psd)は `source/hair-seven-layers.psd` に、[分割PNGと境界SVG](https://github.com/tyamada/koyomi-live2d/tree/f75b762a0747fb94fc5b3f8cd7120c4af7885f2f/development/v22-hair-profile/source/hair-parts)は `source/hair-parts/` に配置します。Cubism Editorで再インポートするときは、既存の原画 `こよみ_毛束7枚_v22_追加用.psd` を選んで差し替えてください。
- [v23：6表情・30秒シーンの実機試作](https://github.com/tyamada/koyomi-live2d/blob/b6579a6473d4221860dbc00c72d5c66301212275/development/v23-expression-study/README.md)。再生には[実行モデル一式](https://github.com/tyamada/koyomi-live2d/tree/b6579a6473d4221860dbc00c72d5c66301212275/development/v23-expression-study/runtime)をフォルダー構成ごと取得し、`koyomi.model3.json` を開きます。編集する場合は[新公開元のv21編集原本](https://github.com/tyamada/koyomi-live2d/blob/548f99212fa9c3fa79290d3ba61c3a7e579da3f5/source/koyomi-v21.cmo3)を基に、v23の表情とモーションを再設定してください。
- [v32：45〜80度の横顔専用原画候補（未分割・未リグ）](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v32-profile-art/README.md) · [画像と確認資料](https://github.com/tyamada/koyomi-live2d/tree/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v32-profile-art)
- [v32：右45度のCubism組込み試作・音声付き確認動画](https://github.com/tyamada/koyomi-live2d/blob/548f99212fa9c3fa79290d3ba61c3a7e579da3f5/development/v32-profile-rig/README.md) · [CMO3](https://github.com/tyamada/koyomi-live2d/blob/548f99212fa9c3fa79290d3ba61c3a7e579da3f5/development/v32-profile-rig/source/koyomi-v32.cmo3)
- [全身・手3ポーズの作画資料](https://github.com/tyamada/koyomi-live2d/blob/b6579a6473d4221860dbc00c72d5c66301212275/development/full-body-hands/README.md)

単体WAV・個人パスが映る全画面録画は含めません。[CC BY 4.0の範囲と音声の例外](../LICENSE.md)を維持します。


- [v33：v31の顔立ちを保つ連続右向き・確認動画・編集データ](https://github.com/tyamada/koyomi-live2d/blob/548f99212fa9c3fa79290d3ba61c3a7e579da3f5/development/v33-smooth-turn/README.md) · [CMO3](https://github.com/tyamada/koyomi-live2d/blob/548f99212fa9c3fa79290d3ba61c3a7e579da3f5/development/v33-smooth-turn/source/koyomi-v33.cmo3)


- [v34：鼻筋・遠い目・耳の重なりと口線の表示切替](https://github.com/tyamada/koyomi-live2d/blob/548f99212fa9c3fa79290d3ba61c3a7e579da3f5/development/v34-depth-study/README.md) · [CMO3](https://github.com/tyamada/koyomi-live2d/blob/548f99212fa9c3fa79290d3ba61c3a7e579da3f5/development/v34-depth-study/source/koyomi-v34.cmo3)

- [v35：左斜め向きの土台と左右連続確認](https://github.com/tyamada/koyomi-live2d/blob/873fec964f6649a83d6ac357025384ccaa1ae4f9/development/v35-left-turn-study/README.md) · [CMO3](https://github.com/tyamada/koyomi-live2d/blob/873fec964f6649a83d6ac357025384ccaa1ae4f9/development/v35-left-turn-study/source/koyomi-v35.cmo3)

- [v36：左向きの目・鼻・耳と閉眼の仕上げ](https://github.com/tyamada/koyomi-live2d/blob/548f99212fa9c3fa79290d3ba61c3a7e579da3f5/development/v36-left-depth-study/README.md) · [CMO3](https://github.com/tyamada/koyomi-live2d/blob/548f99212fa9c3fa79290d3ba61c3a7e579da3f5/development/v36-left-depth-study/source/koyomi-v36.cmo3)

- [v37：右80度の専用原画・開閉終点の独立試作](https://github.com/tyamada/koyomi-live2d/blob/548f99212fa9c3fa79290d3ba61c3a7e579da3f5/development/v37-right80-study/README.md) · [CMO3](https://github.com/tyamada/koyomi-live2d/blob/548f99212fa9c3fa79290d3ba61c3a7e579da3f5/development/v37-right80-study/source/koyomi-v37-right80-study.cmo3)

- [v39：右80度の連続まばたき・口リグ（移行は未完成）](https://github.com/tyamada/koyomi-live2d/blob/548f99212fa9c3fa79290d3ba61c3a7e579da3f5/development/v39-right80-continuous/README.md) · [CMO3](https://github.com/tyamada/koyomi-live2d/blob/548f99212fa9c3fa79290d3ba61c3a7e579da3f5/development/v39-right80-continuous/source/koyomi-v39.cmo3)

- [v40：閉眼中の排他的な表示切り替えで二重輪郭を解消した確認モデル](https://github.com/tyamada/koyomi-live2d/blob/548f99212fa9c3fa79290d3ba61c3a7e579da3f5/development/v40-right80-switching/README.md) · [CMO3](https://github.com/tyamada/koyomi-live2d/blob/548f99212fa9c3fa79290d3ba61c3a7e579da3f5/development/v40-right80-switching/source/koyomi-v40.cmo3)（連続モーフではありません）

- [v41：連続モーフ用の中間原画候補と仮分割PSD](https://github.com/tyamada/koyomi-live2d/blob/f75b762a0747fb94fc5b3f8cd7120c4af7885f2f/development/v41-intermediate-art/README.md)（Cubism未組み込み、動作確認未完了）。作業用コピーでは、原画・仮分割PSD・配置記録を新公開元の `source/` 以下と同じファイル名・フォルダー構成で配置してください。

- [v42：固定中間向きのまばたき・口・採用音声Iの確認モデル](https://github.com/tyamada/koyomi-live2d/blob/548f99212fa9c3fa79290d3ba61c3a7e579da3f5/development/v42-mid60-rig/README.md) · [CMO3](https://github.com/tyamada/koyomi-live2d/blob/548f99212fa9c3fa79290d3ba61c3a7e579da3f5/development/v42-mid60-rig/source/koyomi-v42-mid60.cmo3)（連続モーフ・6表情は未統合）

- [v43：v38の顔を使った連続変形の検証試作](https://github.com/tyamada/koyomi-live2d/blob/873fec964f6649a83d6ac357025384ccaa1ae4f9/development/v43-face-turn-study/README.md) · [CMO3](https://github.com/tyamada/koyomi-live2d/blob/873fec964f6649a83d6ac357025384ccaa1ae4f9/development/v43-face-turn-study/source/koyomi-v43.cmo3)（80度未合格・v42リグ未統合）

- [v44：奥側の目と肌の下塗りの修正試作](https://github.com/tyamada/koyomi-live2d/blob/548f99212fa9c3fa79290d3ba61c3a7e579da3f5/development/v44-eye-skin-study/README.md) · [CMO3](https://github.com/tyamada/koyomi-live2d/blob/548f99212fa9c3fa79290d3ba61c3a7e579da3f5/development/v44-eye-skin-study/source/koyomi-v44.cmo3)（80度未合格・v42リグ未統合）

- [v45 横向きの鼻先側の輪郭調整](https://github.com/tyamada/koyomi-live2d/blob/d3608bd1f453d9197b8a44edb63130842e20f374/development/v45-nose-contour-study/README.md)（右80度とv42統合は制作中）

- [v46 横髪と頬の重なり調整](https://github.com/tyamada/koyomi-live2d/blob/d3608bd1f453d9197b8a44edb63130842e20f374/development/v46-side-hair-study/README.md)（右80度とv42統合は制作中）

- [v47 中間輪郭と顎の調整](https://github.com/tyamada/koyomi-live2d/blob/d3608bd1f453d9197b8a44edb63130842e20f374/development/v47-intermediate-contour-study/README.md)

- [v48 v42中間リグの移植](https://github.com/tyamada/koyomi-live2d/blob/d3608bd1f453d9197b8a44edb63130842e20f374/development/v48-v42-rig-transfer-study/README.md)

- [v49 中間リグの眉調整](https://github.com/tyamada/koyomi-live2d/blob/d3608bd1f453d9197b8a44edb63130842e20f374/development/v49-mid-rig-expression-study/README.md)

- [v50 中間向きの襟元調整](https://github.com/tyamada/koyomi-live2d/blob/548f99212fa9c3fa79290d3ba61c3a7e579da3f5/development/v50-collar-clip-study/README.md) · [CMO3](https://github.com/tyamada/koyomi-live2d/blob/548f99212fa9c3fa79290d3ba61c3a7e579da3f5/development/v50-collar-clip-study/source/koyomi-v50.cmo3)
