# こよみ v39：右80度の開閉改善・開発版

再生するには、新公開元の[実行モデル一式](https://github.com/tyamada/koyomi-live2d/tree/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v39-right80-continuous/runtime)をフォルダー構成を保ったまま取得し、`koyomi.model3.json` を開いてください。

**45度→80度の自然な移行は未完成です。** 通常配布は[v38](../../README.md)を維持します。

v38のモデルへ、v37の右80度素材から分割した13パーツを追加しました。目は虹彩を薄くする方式から、まぶたとマスクを動かして虹彩を隠す方式へ変更。口は上下の唇・口内・舌を分けて連続変形させ、開きかけで閉じ口の線が残らない構成にしました。顔の傾きにも追従します。

## 確認動画

- [右80度で音声・開閉を確認、後半に既存6表情](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v39-right80-continuous/preview/right80-voice-30s.mp4)／[無音版](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v39-right80-continuous/preview/right80-voice-30s-silent.mp4)
- [45度→80度の接続試行：二重輪郭が残る](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v39-right80-continuous/preview/right80-turn-refined-30s.mp4)／[無音版](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v39-right80-continuous/preview/right80-turn-refined-30s-silent.mp4)
- [開眼・半眼・閉眼と口の途中形状](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v39-right80-continuous/preview/blink-mouth-states.jpg)
- [6表情](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v39-right80-continuous/preview/right80-turn-refined-six-expressions.jpg)／[接続の未解決フレーム](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v39-right80-continuous/preview/transition-known-issue.jpg)

音声：VOICEVOX:春日部つむぎ。採用音声Iの元データは変更していません。収録映像と音声を同じ時間だけ切り出し、音声単独の時間補正は行っていません。元音声との録音相関は約0.994です。この数値は口との遅延測定ではありません。

## 編集と実行

`source/koyomi-v39.cmo3` はCubism編集原本、[`runtime/koyomi.model3.json`](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v39-right80-continuous/runtime/koyomi.model3.json) は実行用モデルです。右80度の[追加PSD](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v39-right80-continuous/source/right80/right80-continuous-add.psd)は新公開元から取得してください。個別のPNG・SVGと[パーツの配置記録](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v39-right80-continuous/source/right80/parts.json)は[新公開元](https://github.com/tyamada/koyomi-live2d/tree/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v39-right80-continuous/source/right80)から取得できます。基礎の正面PSDは[通常配布の原画](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/source/koyomi-v38.psd)を参照します。追加素材のPSDだけで全モデル原画を置換しないでください。

`ParamProfileR45=1` を保持し、`ParamProfileR80` を0→1へ動かすと、45度→右80度の試行を確認できます。まばたきは `ParamEyeROpen`、口開閉は `ParamMouthOpenY`。`Right80States` は開閉の低速確認、`Right80Voice` は80度を保持した音声想定、`Right80Turn` は未完成の移行確認です。配布データにWAVとSound参照は含みません。音声再生成と再生設定は[採用音声Iの案内](https://github.com/tyamada/koyomi-live2d/blob/bd3376b02a7b0ff1bca86903e3ba0b891ed6aff1/audio/README.md)を参照してください。

## 残る問題

45度と80度は顔・髪の投影が異なり、中間角度で輪郭や目・口が二重に見えます。表示率の調整だけでは自然な接続にならず、55〜70度の形状・隠れ方を作り直す必要があります。右80度専用の6表情は未完成です。既存6表情は正面〜45度側で保持しています。正面〜45度の既存37描画パーツは検証条件下でv38と頂点差1e-6未満。既存の補完4パーツはアトラスの格納密度が65%になっており、完全な画素同一ではありません。

この版を安定版の置き換えや、自然な移行の完成確認として扱わないでください。[照合記録](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v39-right80-continuous/verification/preservation.json)。

## 利用条件

独自モデル・編集素材・映像等は権利の存在と保有の範囲で **CC BY 4.0**。**合成音声は例外**で、VOICEVOXと春日部つむぎの規約に従います。[LICENSE.md](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v39-right80-continuous/LICENSE.md)・[CREDITS.md](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v39-right80-continuous/CREDITS.md)。単体WAV、全画面録画、アプリ・SDK本体は含めません。


後継の[v40](../v40-right80-switching/README.md)では、閉眼中の排他的な切り替え方式で確認モーションの二重輪郭を解消しています。全角度の連続モーフは今後の課題です。本ページはv39時点の記録です。

再インポートする場合は、新公開元から差し替え用PSDを取得し、この版の作業用コピーの `source/right80/` に元の名前で保存してください。Cubism Editorでは、取得したPSDと同名の既存原画を選んで差し替えてください。

## クレジット

- キャラクター・作品：『ためし部』小坂こよみ／こまいろ日和（Komairo Hiyori）
- 音声：**VOICEVOX:春日部つむぎ**
- 制作・書き出し・実行確認：Live2D Cubism Editor / Viewer 5.3.05
- v39はv38の顔立ち・採用音声I・既存6表情を保持し、v37の右80度素材を分割して開閉を改善した開発版です。移行は未完成です。新規画像生成はありません。基礎素材には過去のAI生成・補完部分を含みます。

独自素材は[CC BY 4.0](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v39-right80-continuous/LICENSE.md)、合成音声は例外です。VOICEVOXと春日部つむぎの規約を別途確認してください。

- [VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)
- [VOICEVOX Q&A](https://voicevox.hiroshiba.jp/qa/)
- [春日部つむぎ公式規約案内](https://tsumugi-official.studio.site/rule)

音声を含む場合のクレジット例：`音声：VOICEVOX:春日部つむぎ`。音声を素材として取り出して配布する許可を、本ライセンスで与えるものではありません。独自映像の再利用には無音版も利用できます。

Live2DのSDK・Core・Editor・Viewerおよび改変Viewerの実行ファイルは含みません。各ソフトウェアや商標にCC BY 4.0を適用するものではありません。こよみの外見は春日部つむぎの公式キャラクター画像ではありません。

- [Cubism Editor使用許諾契約](https://www.live2d.com/eula/live2D-editor-software-license-agreement_jp.html)
- [Cubism Core使用許諾契約](https://www.live2d.com/eula/live2d-proprietary-software-license-agreement_jp.html)

## Creative Commons Attribution 4.0 International

SPDX-License-Identifier: CC-BY-4.0

© 2026 こまいろ日和（Komairo Hiyori）／校内くらし試作部

この配布物の独自のモデル、編集素材、画像、モーション、文書、検証記録、動画の映像部分を、権利の存在と保有の範囲でCC BY 4.0により提供します。商用利用・改変・再配布ができます。作者・出典・ライセンスへのリンクと、改変した場合はその旨を示してください。追加の用途制限・再配布禁止は設けません。

[ライセンスの説明](https://creativecommons.org/licenses/by/4.0/deed.ja) · [正式なリーガルコード](https://creativecommons.org/licenses/by/4.0/legalcode.ja)

既存素材のAI生成・補完部分を含みます。著作権が成立しない部分について排他的な権利を主張せず、第三者の商標・ソフトウェア・音声ライブラリの権利を許諾するものではありません。

### 音声の例外

[`preview/right80-voice-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v39-right80-continuous/preview/right80-voice-30s.mp4) と [`preview/right80-turn-refined-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v39-right80-continuous/preview/right80-turn-refined-30s.mp4) の合成音声はCC BY 4.0対象外で、VOICEVOXおよび春日部つむぎの規約に従います。音声を含めた動画全体をCC BY 4.0のみで利用できると解釈しないでください。各動画の無音版も新公開元に収録しています。この公開用配布物には単体WAVを含みません。[クレジット](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v39-right80-continuous/CREDITS.md)を確認してください。

クレジット例：『ためし部』小坂こよみ Live2D v39開発版・採用音声I／©こまいろ日和／校内くらし試作部／出典 https://github.com/tyamada/manga-prompt-kit/tree/main/live2d/koyomi ／CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ ／改変内容（改変した場合）。
