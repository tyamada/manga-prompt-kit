# v37：右80度の専用原画と開閉試作

再生するには、新公開元の[実行モデル一式](https://github.com/tyamada/koyomi-live2d/tree/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v37-right80-study/runtime)をフォルダー構成を保ったまま取得し、`koyomi-v37-right80-study.model3.json` を開いてください。

**制作途中の独立試作です。v36への接続や、自然なまばたき・音声同期・6表情が完成した80度モデルではありません。** v36の編集原本・実行モデル・発話データは変更していません。

![Viewerの4状態](https://raw.githubusercontent.com/tyamada/koyomi-live2d/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v37-right80-study/viewer-states.jpg)

[Viewer確認動画（無音）](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v37-right80-study/right80-states-check.mp4)・[原画の4状態](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v37-right80-study/right80-states.jpg)

元の正面デザインを参照し、画面右へ大きく向いた頭部、顔の下塗り、閉眼・発話口を作成。後髪／顔・耳・首／前髪・髪留め／眉／開眼／閉じ口／閉眼／開き口の8層へ分けました。角度は作画上の目安で計測値ではありません。

- [Cubism編集原本](source/koyomi-v37-right80-study.cmo3)
- [8層PSD](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v37-right80-study/source/koyomi-v37-right80-study.psd)
- [実行用試作](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v37-right80-study/runtime/koyomi-v37-right80-study.model3.json)
- [素材の検査](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v37-right80-study/source-verification.json)・[実行モデルの検査](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v37-right80-study/runtime-verification.json)

Cubism Editorで取り込み、2048×2048の1枚へ100%で配置してMOC3を書き出しました。Viewerの`StateCheck`は通常→閉眼→発話口→閉眼＋発話口を各3秒表示します。これは0/1の終点だけを切り替える検査で、滑らかなまばたきの実演とは扱いません。

## 確認範囲と残作業

再編集するときは新公開元の[右80度の原画・下塗りと分割PNG](https://github.com/tyamada/koyomi-live2d/tree/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v37-right80-study/source)から必要なファイルを取得し、この版の作業用コピーの `source/` 以下に同じ階層で配置してください。 [分割8枚](https://github.com/tyamada/koyomi-live2d/tree/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v37-right80-study/source/right80-parts)のうち眉・目・口の5枚はPSDと完全透明部分の色が異なるため、元PNGを使ってください。

目は`ParamEyeROpen`、口は`ParamMouthOpenY`へ設定。終点では閉眼時に開眼画像が消え、最大開口時に閉じ口画像が消えることを実行データで確認しました。**中間値は表示率による重なりが残るため未合格**です。細い切替範囲への調整試行は最終データに採用していません。次は、まぶたの形状変形と唇の輪郭変形を作ります。

髪・顔の接合部は同じ原画の不透明な画素を3px重ねる構成に変更しました。毛束を動かすための隠れた領域の描き足しと、生成原画の透明輪郭の最終仕上げは残作業です。PSDの再合成には最大1階調の丸め差があります。

正面〜45度〜80度の途中形状、左80度、80度での視線・6表情・音声同期は未実装です。全身・手の演技・VTube Studio追従も残っています。既存の音声同期済みモデルはv36、安定版とReleasesはv31を維持します。

## 利用条件

独自画像・モデル・文書は、権利の存在と保有の範囲でCC BY 4.0です。[利用条件](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v37-right80-study/LICENSE.md)・[生成方針とクレジット](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v37-right80-study/generation-notes.md)。音声は同梱しません。既存のVOICEVOX:春日部つむぎ音声の例外は継続し、単体WAVや個人パスのある全画面録画は公開しません。SDK・アプリ本体は含みません。

再インポートする場合は、新公開元から差し替え用PSDを取得し、この版の作業用コピーの `source/` に元の名前で保存してください。Cubism Editorでは、取得したPSDと同名の既存原画を選んで差し替えてください。

## 生成方針・原画加工・クレジット

- キャラクター：『ためし部』小坂こよみ／こまいろ日和（Komairo Hiyori）。
- 新しい3枚は組み込み画像生成ツールで作成。外部の有料APIやCLIによる生成は使用していません。
- 正面の採用デザインとv32の横顔候補を参照。元画像は変更せず、生成結果を専用ファイルとして保存しました。
- PSD化では位置を合わせた顔の下塗りを目・眉・口の下へ使用し、髪・顔・表情部品を分割。髪と顔は3px重ね、生成画像の内部alpha約253も対象にしています。生成された3枚のRGBA原本は変更していません。
- 使用ソフト：Live2D Cubism Editor / Viewer 5.3.05。SDK・Core・アプリ本体は配布しません。
- 制作環境のデフォルトモデルが設計・修正・統合確認を担当。認証・料金枠の未確認なAntigravity/Gemini APIへ依頼したとは扱いません。

### 画像生成に渡した指示の要点

#### 1. 右80度の通常顔

正面を顔立ちと色の基準、v32の右端の横顔を方向だけの参考とする。画面右向き約80度の頭部と短い首を1体、透明背景で描く。丸い栗色ボブ、コーラルの四角い中抜き髪留め1個を本人の右側、茶色の目、細く明瞭な線とセル影、元の暖色パレットを保持。遠い目は完全に隠す。小さい鼻、穏やかな閉じた口、若々しい丸い顔。耳飾り・肩・文字・複数ビュー・白い縁・地面影を追加しない。

#### 2. 顔の下塗り

通常顔と同じキャンバス・同じ位置を維持。目全体・眉・閉じ口の線だけを取り除き、周囲と連続する肌で埋める。鼻・唇・顎の外輪郭、耳、髪、髪留め、頬、首は保持する。別の目や閉じ目は描かない。透明背景を保持する。

#### 3. 閉眼と発話口

通常顔と同じ位置・寸法のまま、見えている目だけを自然に閉じ、滑らかな一本のまつげ線とし、虹彩・白目を残さない。既存の口の位置に、小さな暗い赤系の口内と小さい舌を持つ発話口を描き、閉じ口線を残さない。鼻・顎・髪・髪留め・耳・首・色・線幅は保持する。頭の傾き・サイズ・位置を変えない。

生成は画素完全一致を保証しないため、目・眉・口の局所領域を採用して原画を組み立てています。髪や口の外輪郭の最終的な整合、透明輪郭、隠れた領域、途中の開閉形状は引き続き調整が必要です。

### 利用条件

[CC BY 4.0](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v37-right80-study/LICENSE.md)を権利の存在と保有の範囲で適用します。AI生成部分の著作権成立を保証せず、第三者ソフトウェアの権利は含みません。音声は同梱せず、既存動画のVOICEVOX:春日部つむぎ音声の例外は継続します。

## Creative Commons Attribution 4.0 International

SPDX-License-Identifier: CC-BY-4.0

© 2026 こまいろ日和（Komairo Hiyori）／校内くらし試作部

この配布物の独自のモデル、編集素材、画像、モーション、文書、検証記録、動画の映像部分を、権利の存在と保有の範囲でCC BY 4.0により提供します。商用利用・改変・再配布ができます。作者・出典・ライセンスへのリンクと、改変した場合はその旨を示してください。追加の用途制限・再配布禁止は設けません。

[ライセンスの説明](https://creativecommons.org/licenses/by/4.0/deed.ja) · [正式なリーガルコード](https://creativecommons.org/licenses/by/4.0/legalcode.ja)

既存素材のAI生成・補完部分を含みます。著作権が成立しない部分について排他的な権利を主張せず、第三者の商標・ソフトウェア・音声ライブラリの権利を許諾するものではありません。

### 音声・第三者ソフトウェア

本フォルダーには音声を含みません。既存のVOICEVOX:春日部つむぎ合成音声の例外は継続し、音声への利用許諾を本ライセンスで追加するものではありません。Live2DのSDK・Core・Editor・Viewerの権利も対象外です。

クレジット例：『ためし部』小坂こよみ Live2D 右80度原画試作 v37／©こまいろ日和（Komairo Hiyori）／校内くらし試作部／出典 https://github.com/tyamada/manga-prompt-kit/tree/main/live2d/koyomi ／CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ ／改変内容（改変した場合）。
