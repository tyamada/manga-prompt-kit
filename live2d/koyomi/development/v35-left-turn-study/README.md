# こよみ v35：左右の顔向きの土台

再生するには、新公開元の[実行モデル一式](https://github.com/tyamada/koyomi-live2d/tree/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v35-left-turn-study/runtime)をフォルダー構成を保ったまま取得し、`koyomi-v35.model3.json` を開いてください。

v34を基に左斜め向きの頭部・髪の追従を追加した開発版です。正面・右向きは保持し、音声同期・まばたき・口・6表情と一緒にViewerで確認しました。左側専用の鼻筋・遠い目・耳の細かな隠れ方は、右側v34より未完成です。左右80度までの完成横顔とは区別してください。

![左向きの5段階](https://raw.githubusercontent.com/tyamada/koyomi-live2d/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v35-left-turn-study/preview/smooth-left-comparison.jpg)

[左右を行き来する音声付き30秒](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v35-left-turn-study/preview/showcase-both-30s.mp4) · [無音版](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v35-left-turn-study/preview/showcase-both-30s-silent.mp4) · [左向きの低速確認](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v35-left-turn-study/preview/smooth-left-check.mp4)

![左向きでの6表情](https://raw.githubusercontent.com/tyamada/koyomi-live2d/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v35-left-turn-study/preview/profile-l45-six-expressions.jpg)

[左斜め終点・音声付き30秒](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v35-left-turn-study/preview/showcase-l45-30s.mp4) · [無音版](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v35-left-turn-study/preview/showcase-l45-30s-silent.mp4)

音声：**VOICEVOX:春日部つむぎ**。Viewerの実再生を録画しています。動画と音声を別々にずらす補正、収録後の音声差し替えは行っていません。待ち時間は映像と音声を一緒にカットしています。録画中は重い動画変換を止め、確認用Viewerを1画面だけ動かしました。測定結果は[連続向き](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v35-left-turn-study/verification/both-video-verification.json)・[左終点](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v35-left-turn-study/verification/l45-video-verification.json)に記録しています。今回の測定では、音声に対する口の遅れは左右の連続向き約0.020秒、左終点約0.012秒でした。30fpsの測定分解能は約0.033秒です。

## 変更内容と再生

- 頭部の左右向きと髪全体の親変形に左側キーを追加しました。髪留めを含む原画全体を反転する方式ではなく、元の37層PSDと6毛束の子設定を保持しています。
- 既存ID `ParamProfileR45` は互換性のため保持し、範囲を **-1〜1** に拡張。0は正面、正は従来の右向き、負は今回の左向きです。角度は作画上の目標で、物理的な45度を測定したものではありません。
- 右向き専用の目・鼻・耳の局所調整は左側で正面基準へ戻します。右用の覆いを左側に誤表示しません。左専用の細部の作り込みは次の工程です。
- v34の口の表示切替（閉口0.049まで、0.05以上で閉じ口線を非表示）、元WAV、元の発話曲線、6表情、物理設定を保持しました。

1. Cubism Viewer（SDK5.3対応）で [`runtime/koyomi-v35.model3.json`](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v35-left-turn-study/runtime/koyomi-v35.model3.json) を開きます。
2. 自動目パチ・カーソル追従・呼吸・アイドリング・手動表情をオフにして、パラメータを初期値へ戻します。
3. `ShowcaseBoth` が左右の連続向き、`ShowcaseL45` が左終点です。髪の物理演算をオンにして再生します。`ShowcaseTurn`・`ShowcaseR45` は従来の右向きシーンです。
4. `SmoothLeftCheck` は物理演算オフで、5段階の向きで口と閉眼を確認します。
5. 配布モデルは無音です。音声付き確認は動画を使用してください。単体WAVは含みません。

## 編集原本と確認範囲

[CMO3編集原本](source/koyomi-v35.cmo3)はこの版に収録しています。[37層PSD](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v35-left-turn-study/source/koyomi-v35.psd)は新公開元から取得してください。PSD・テクスチャ・6表情・物理演算設定はv34と同一です。[保持の照合](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v35-left-turn-study/source/v35-preservation.json)・[制作設定](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v35-left-turn-study/source/rig-notes-v35.json)。

正面・右向き2,160条件ではv34との形状差が最大約0.019原画px、表示率差0です。完全な形状一致とは扱いません。左向き2,160条件で表示中の三角形の反転0。非表示状態の三角形には符号変化12件があり、表示中の形状とは区別して記録しています。[実行モデル検査](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v35-left-turn-study/verification/core.json)。視線・表情・髪・口線の追加検査と、保存したCMO3からの再出力照合も同梱しています。

この版は左斜めの土台です。左側専用の鼻筋・遠い目・耳の隠れ方、左右80度の専用横顔、全身・手、VTube Studio追従は残作業です。安定版とReleasesはv31を維持します。

## 利用条件

独自のモデル・原画・文書・映像部分は **CC BY 4.0**、合成音声は例外です。[利用条件](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v35-left-turn-study/LICENSE.md)・[クレジット](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v35-left-turn-study/CREDITS.md)。単体WAV、個人パスが映る全画面録画、SDK・アプリ本体は公開対象から除外しています。

制作時に参照した機能：[Live2D公式・動きの反転](https://docs.live2d.com/cubism-editor-manual/motion-mirroring/)。反転後に親子の追従と実行モデルの表示を確認しています。

## クレジット

- キャラクター・作品：『ためし部』小坂こよみ／こまいろ日和（Komairo Hiyori）
- 音声：**VOICEVOX:春日部つむぎ**
- 制作・書き出し・実行確認：Live2D Cubism Editor / Viewer 5.3.05
- v35はv34の原画を保持し、頭部と髪の左向き変形を追加した土台版です。新規画像生成はありません。基礎素材には過去のAI生成・補完部分を含みます。

独自素材は[CC BY 4.0](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v35-left-turn-study/LICENSE.md)、合成音声は例外です。VOICEVOXと春日部つむぎの規約を別途確認してください。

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

[`preview/showcase-both-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v35-left-turn-study/preview/showcase-both-30s.mp4) と [`preview/showcase-l45-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v35-left-turn-study/preview/showcase-l45-30s.mp4) の合成音声はCC BY 4.0対象外で、VOICEVOXおよび春日部つむぎの規約に従います。音声を含めた動画全体をCC BY 4.0のみで利用できると解釈しないでください。各動画の無音版も新公開元に収録しています。単体WAVは配布しません。[クレジット](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v35-left-turn-study/CREDITS.md)を確認してください。

クレジット例：『ためし部』小坂こよみ Live2D v35左右向き／©こまいろ日和／校内くらし試作部／出典 https://github.com/tyamada/manga-prompt-kit/tree/main/live2d/koyomi ／CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ ／改変内容（改変した場合）。
