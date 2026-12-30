# 小坂こよみ Live2D v53 奥側の目の調整

再生するには、新公開元の[実行モデル一式](https://github.com/tyamada/koyomi-live2d/tree/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v53-far-eye-study/runtime)をフォルダー構成を保ったまま取得し、`koyomi-v53.model3.json` を開いてください。

斜め横向きで奥側に見える目を、v52に対して90%の大きさに調整した開発版です。目のクリッピングとテクスチャ画像は維持しています。右80度までの連続変形と鼻先・顎から首の仕上げは開発中です。

- [Cubism編集用モデル](source/koyomi-v53.cmo3)
- [実行用モデル](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v53-far-eye-study/runtime/koyomi-v53.model3.json)
- [採用音声I付き確認動画](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v53-far-eye-study/preview/study-voice-30s.mp4)と[無音版](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v53-far-eye-study/preview/study-voice-30s-silent.mp4)
- [修正前後の比較](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v53-far-eye-study/preview/far-eye-before-after.jpg)と[中間向きの6表情](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v53-far-eye-study/preview/six-expressions.jpg)
- [まばたきとマスクの検証記録](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v53-far-eye-study/verification/far-eye.json)と[口の動きと音声の同期記録](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v53-far-eye-study/verification/video-sync.json)

Cubism Viewerで実行用モデルを開くと、モーションと6表情を確認できます。音声は確認動画で聴けます。Viewerでも音を出す場合は[採用音声Iの再生成手順](https://github.com/tyamada/koyomi-live2d/blob/bd3376b02a7b0ff1bca86903e3ba0b891ed6aff1/audio/README.md)を参照し、再生成したWAVをローカルのみに保存して、発話モーションの `Sound` にその相対パスを設定してください。

独自素材と動画の映像部分には、権利の存在と保有の範囲で[CC BY 4.0](#creative-commons-attribution-40-international)を適用します。合成音声は適用範囲外です。[音声クレジットと利用条件](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v53-far-eye-study/CREDITS.md)を確認してください。音声：VOICEVOX:春日部つむぎ。

## クレジット

- キャラクター・作品：『ためし部』小坂こよみ／こまいろ日和（Komairo Hiyori）
- 音声：**VOICEVOX:春日部つむぎ**
- 制作・書き出し・実行確認：Live2D Cubism Editor / Viewer 5.3.05
- v53は中間向きで奥側に見える目の大きさを調整した試作です。

独自素材は[CC BY 4.0](#creative-commons-attribution-40-international)、合成音声は例外です。VOICEVOXと春日部つむぎの規約を別途確認してください。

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

採用音声Iなどの合成音声はCC BY 4.0対象外で、VOICEVOXおよび春日部つむぎの規約に従います。[採用音声I付き確認動画](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v53-far-eye-study/preview/study-voice-30s.mp4)の音声トラックに同じ例外が適用されます。この公開用配布物には単体WAVを含みません。[クレジット](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v53-far-eye-study/CREDITS.md)を確認してください。

クレジット例：『ためし部』小坂こよみ Live2D v53開発試作・採用音声I／©こまいろ日和／校内くらし試作部／出典 https://github.com/tyamada/manga-prompt-kit/tree/main/live2d/koyomi ／CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ ／改変内容（改変した場合）。
