# v42：中間向きのまばたき・口開閉の実行試作

再生するには、新公開元の[実行モデル一式](https://github.com/tyamada/koyomi-live2d/tree/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v42-mid60-rig/runtime)をフォルダー構成を保ったまま取得し、`koyomi.model3.json` を開いてください。

v41の中間原画候補Cを17パーツに分け、Cubismで目と口を動かせる単独モデルにしました。**向きは約60度の固定です。45度から80度への連続モーフ、および既存6表情・顔向き・髪揺れの統合は未完了です。** 約60度は作画上の呼称で、物理角度の計測値ではありません。通常配布[v38](../../README.md)と[v40](../v40-right80-switching/README.md)は保全しています。

![開閉の確認](https://raw.githubusercontent.com/tyamada/koyomi-live2d/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v42-mid60-rig/preview/blink-mouth-states.jpg)

## 確認動画

- [採用音声I・まばたき・口の同期確認（30秒）](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v42-mid60-rig/preview/mid60-voice-30s.mp4)／[無音版](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v42-mid60-rig/preview/mid60-voice-30s-silent.mp4)
- [目と口の低速開閉・途中形状（12秒・無音）](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v42-mid60-rig/preview/mid60-states-12s.mp4)

音声：**VOICEVOX:春日部つむぎ**。既存v40の両目開閉と口開閉の動作曲線3本を、時刻・値・補間ごと変更せず使用しました。音声は採用音声Iです。動画は映像と音声を同じ時間だけ切り出し、音声単独の同期補正はしていません。収録音声と原音の相関は0.996、口内面積と動作曲線から求めた音声に対する口の差は約12msでした。30fpsと面積測定による限界があります。[同期測定](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v42-mid60-rig/verification/video-sync.json)・[収録記録](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v42-mid60-rig/verification/audio-capture.json)。

## モデルと編集素材

分割前の画像はv41の[中間原画候補C](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v41-intermediate-art/source/right60-candidate-C.png)と[下塗り](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v41-intermediate-art/source/right60-underpaint.png)です。新公開元から取得し、下記の素材情報にある照合値で確認してください。

- 実行：[`runtime/koyomi.model3.json`](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v42-mid60-rig/runtime/koyomi.model3.json)
- Cubism編集原本：`source/koyomi-v42-mid60.cmo3`
- 読み込み用PSD：[`source/right60-rig-parts.psd`](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v42-mid60-rig/source/right60-rig-parts.psd)（17層）
- [各パーツのPNG・作画用SVG（新公開元）](https://github.com/tyamada/koyomi-live2d/tree/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v42-mid60-rig/source)・[素材情報](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v42-mid60-rig/source/parts.json)

Viewerで `Mid60States` を再生すると低速開閉、`Mid60Voice` を再生すると音声に合わせた開閉を確認できます。公開モデルは無音です。単体WAVとSound参照は含めません。手元で音声を組み合わせる場合は[採用音声Iの案内](https://github.com/tyamada/koyomi-live2d/blob/bd3376b02a7b0ff1bca86903e3ba0b891ed6aff1/audio/README.md)を参照してください。

原画内部の透明度と微小な独立画素は、元画像を保持した別コピーで調整しました。残した画素のRGBは変更していません。白目・虹彩の画像は固定し、変形する開口マスクで隠します。上下まぶたと閉じ線は別パーツです。両目の開度0で虹彩と開口の不透明度が0、専用閉じ線が1になること、途中形状で開口が単調に広がることを実行用Coreで確認しました。口内・舌・上下唇は一つのワープで開閉し、閉じ口が消えない厚さに調整しました。開閉中も頭部の頂点は変わりません。[検証記録](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v42-mid60-rig/verification/core-verification.json)。

## 残る作業

この原画は候補であり、v38との顔立ち一致を完了した版ではありません。頭・髪・耳・首は一枚の固定下塗りです。角度ごとの輪郭・鼻・耳・遠い目の対応を整え、45→中間→80度を単一の形状としてつなぐ作業、6表情・毛束・体への統合と再検証が残っています。表情名だけを登録した完成版としては扱いません。30秒動画の後半も6表情の比較ではありません。

## 利用条件

独自モデル・編集素材・画像・モーション・文書・検証記録・映像部分は、権利の存在と保有の範囲で **CC BY 4.0**。**合成音声は対象外**で、VOICEVOXと春日部つむぎの規約に従います。[利用条件](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v42-mid60-rig/LICENSE.md)・[クレジット](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v42-mid60-rig/CREDITS.md)。単体WAV、全画面録画、アプリ・SDKは含みません。

再インポートする場合は、新公開元から差し替え用PSDを取得し、この版の作業用コピーの `source/` に元の名前で保存してください。Cubism Editorでは、取得したPSDと同名の既存原画を選んで差し替えてください。

## クレジット

- キャラクター・作品：『ためし部』小坂こよみ／こまいろ日和（Komairo Hiyori）
- 音声：**VOICEVOX:春日部つむぎ**
- 制作・書き出し・実行確認：Live2D Cubism Editor / Viewer 5.3.05
- v42はv41のAI生成原画候補Cと下塗りを基に、透明境界・目と口の分割・Cubismリグを追加した固定中間向きの試作です。既存モデルとの連続モーフ・6表情統合は未完了です。v42での新規画像生成はありません。

独自素材は[CC BY 4.0](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v42-mid60-rig/LICENSE.md)、合成音声は例外です。VOICEVOXと春日部つむぎの規約を別途確認してください。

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

[`preview/mid60-voice-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v42-mid60-rig/preview/mid60-voice-30s.mp4) の合成音声はCC BY 4.0対象外で、VOICEVOXおよび春日部つむぎの規約に従います。音声を含めた動画全体をCC BY 4.0のみで利用できると解釈しないでください。音声付き動画の無音版も新公開元に収録しています。この公開用配布物には単体WAVを含みません。[クレジット](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v42-mid60-rig/CREDITS.md)を確認してください。

クレジット例：『ためし部』小坂こよみ Live2D v42・採用音声I／©こまいろ日和／校内くらし試作部／出典 https://github.com/tyamada/manga-prompt-kit/tree/main/live2d/koyomi ／CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ ／改変内容（改変した場合）。
