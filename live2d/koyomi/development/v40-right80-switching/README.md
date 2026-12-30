# こよみ v40：まばたき中に切り替える右80度モデル

再生するには、新公開元の[実行モデル一式](https://github.com/tyamada/koyomi-live2d/tree/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v40-right80-switching/runtime)をフォルダー構成を保ったまま取得し、`koyomi.model3.json` を開いてください。

v39で発生していた、45度側と右80度側が半透明で重なる二重輪郭を、**表示する側を一つに限定する方式**で解消しました。形状を動かすパラメータと表示の切り替えを分離し、閉眼中に切り替えます。**全角度を一続きに変形する連続モーフではありません。** 通常配布の[v38](../../README.md)は維持します。

v38の正面〜45度の顔立ち・採用音声I・既存6表情と、v39で改善した右80度のクリッピングによるまばたき・口の連続開閉を保持しています。

## 確認動画

- [45度→右80度の切り替え・音声・まばたき・口・後半の6表情](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v40-right80-switching/preview/right80-turn-30s.mp4)／[無音版](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v40-right80-switching/preview/right80-turn-30s-silent.mp4)
- [右80度を保持した音声同期確認・後半の既存6表情](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v40-right80-switching/preview/right80-voice-30s.mp4)／[無音版](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v40-right80-switching/preview/right80-voice-30s-silent.mp4)
- [4回の切り替え前後のフレーム](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v40-right80-switching/preview/transition-frames.jpg)／[6表情](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v40-right80-switching/preview/right80-turn-six-expressions.jpg)
- [v39から保持した開閉形状](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v40-right80-switching/preview/blink-mouth-states.jpg)

音声：**VOICEVOX:春日部つむぎ**（採用音声I）。音声付き動画では、映像と音声を同じ時間だけ切り出しており、音声単独の時間補正はありません。口内面積と動作曲線を合わせた測定では、音声に対する口の差は約12ms（30fps・面積測定の限界あり）、肩4領域の移動は0pxでした。[同期の測定](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v40-right80-switching/verification/video-sync.json)。

## 実行と編集

[`runtime/koyomi.model3.json`](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v40-right80-switching/runtime/koyomi.model3.json) が実行モデル、`source/koyomi-v40.cmo3` がCubism編集原本です。右80度の[追加PSD](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v40-right80-switching/source/right80/right80-continuous-add.psd)は新公開元から取得してください。個別のPNG・SVGと[パーツの配置記録](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v40-right80-switching/source/right80/parts.json)は[新公開元](https://github.com/tyamada/koyomi-live2d/tree/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v40-right80-switching/source/right80)から取得できます。基礎の正面PSDは[通常配布の原画](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/source/koyomi-v38.psd)を参照してください。

Viewerでは `Right80Turn` の `showcase-r80.motion3.json` を再生すると移行を確認できます。`Right80Voice` は右80度の音声確認、`Right80States` は低速の開閉確認です。動画の後半には既存の6表情が入っています。右80度専用の6表情を新たに完成させた版ではありません。

配布物にWAVとSound参照は含みません。音声を再生成して自分の環境で組み合わせる場合は、[採用音声Iの案内](https://github.com/tyamada/koyomi-live2d/blob/bd3376b02a7b0ff1bca86903e3ba0b891ed6aff1/audio/README.md)を参照し、対象モーションへSoundを設定してください。

### 表示切り替えの条件

- `ParamProfileR45=1` と `ParamProfileR80` で右向きの形状を操作します。
- `ParamProfileR80Visible` は **0または1だけ**を設定します。0は従来側、1は右80度側です。0.5などの中間値にすると再び半透明で重なるため、スライダーによる連続補間やフェードに使わないでください。
- 同梱モーションは表示パラメータにステップ補間を使用し、フェードを0に設定しています。独自の実行環境でも、他のモーションを混ぜた後に0/1を直接設定し、切り替えは閉眼中に行ってください。[設定値](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v40-right80-switching/runtime/switching-guide.json)。
- 通常側の既定状態は `ParamProfileR80=0, ParamProfileR80Visible=0`、右80度の終点は `ParamProfileR45=1, ParamProfileR80=1, ParamProfileR80Visible=1` です。

## 確認範囲と今後

2本の確認モーションを各120Hz・3,601時点で照合し、従来側と右80度側の顔が同時に表示される状態・両方消える状態は0でした。[照合記録](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v40-right80-switching/verification/exclusive-timeline.json)。顔の既存37描画パーツはv38と頂点差1e-6未満、右80度の見える形状はv39と126通りの開閉・傾きで保持を確認。6表情JSON・髪物理JSON・口の動作曲線・採用音声Iも保持しました。[モデル保持の記録](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v40-right80-switching/verification/model-preservation.json)。

切り替え時には投影と口幅の変化が残ります。55〜70度の専用形状を作って全角度を連続変形させる作業、右80度専用6表情、全身・手・実際の顔追跡は今後の課題です。v39からの既存4補完パーツのアトラス密度65%は継続しています。

## 利用条件

独自モデル・編集素材・文書・検証記録・動画の映像部分は、権利の存在と保有の範囲で **CC BY 4.0**。**合成音声は例外**で、VOICEVOXと春日部つむぎの規約に従います。[利用条件](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v40-right80-switching/LICENSE.md)・[クレジット](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v40-right80-switching/CREDITS.md)。単体WAV・全画面録画・アプリやSDK本体は公開に含みません。


連続モーフに向けた次工程の[v41の中間原画候補と仮分割PSD](https://github.com/tyamada/koyomi-live2d/blob/f75b762a0747fb94fc5b3f8cd7120c4af7885f2f/development/v41-intermediate-art/README.md)は新公開元にあります。v41は原画準備版で、Cubismへの組み込みと動作確認は未完了です。本v40の実行モデルは変更していません。

再インポートする場合は、新公開元から差し替え用PSDを取得し、この版の作業用コピーの `source/right80/` に元の名前で保存してください。Cubism Editorでは、取得したPSDと同名の既存原画を選んで差し替えてください。

## クレジット

- キャラクター・作品：『ためし部』小坂こよみ／こまいろ日和（Komairo Hiyori）
- 音声：**VOICEVOX:春日部つむぎ**
- 制作・書き出し・実行確認：Live2D Cubism Editor / Viewer 5.3.05
- v40はv38の顔立ち・採用音声I・既存6表情とv39の右80度開閉を保持し、閉眼中の排他的な表示切り替えを追加しました。連続モーフではありません。新規画像生成はありません。基礎素材には過去のAI生成・補完部分を含みます。

独自素材は[CC BY 4.0](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v40-right80-switching/LICENSE.md)、合成音声は例外です。VOICEVOXと春日部つむぎの規約を別途確認してください。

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

[`preview/right80-voice-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v40-right80-switching/preview/right80-voice-30s.mp4) と [`preview/right80-turn-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v40-right80-switching/preview/right80-turn-30s.mp4) の合成音声はCC BY 4.0対象外で、VOICEVOXおよび春日部つむぎの規約に従います。音声を含めた動画全体をCC BY 4.0のみで利用できると解釈しないでください。各動画の無音版も新公開元に収録しています。この公開用配布物には単体WAVを含みません。[クレジット](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v40-right80-switching/CREDITS.md)を確認してください。

クレジット例：『ためし部』小坂こよみ Live2D v40・採用音声I／©こまいろ日和／校内くらし試作部／出典 https://github.com/tyamada/manga-prompt-kit/tree/main/live2d/koyomi ／CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ ／改変内容（改変した場合）。
