# v47 右向きの中間輪郭と顎の調整

再生するには、新公開元の[実行モデル一式](https://github.com/tyamada/koyomi-live2d/tree/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v47-intermediate-contour-study/runtime)をフォルダー構成を保ったまま取得し、`koyomi.model3.json` を開いてください。

v46を基に、既存の肌パーツにv42の中間向きの輪郭を参照したキーを追加し、鼻先側と顎を調整しました。深く向いた終点では鼻先側の2頂点を調整し、顎はv46の形へ戻しました。顎を寄せた試行では段差が見つかりました。v42のリグ自体の移植、鼻先の突出と首の描画の仕上げは制作中です。

- [採用音声I付きのViewer確認動画](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v47-intermediate-contour-study/preview/study-turn-speaker-30s.mp4)
- [顔向き・まばたき・口・6表情のViewer確認動画（無音）](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v47-intermediate-contour-study/preview/study-turn-30s-silent.mp4)
- [6表情の比較](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v47-intermediate-contour-study/preview/study-turn-six-expressions.jpg)
- [Cubism編集データ](source/koyomi-v47.cmo3)
- [実行用モデル](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v47-intermediate-contour-study/runtime/koyomi.model3.json)
- [検証記録（新公開元）](https://github.com/tyamada/koyomi-live2d/tree/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v47-intermediate-contour-study/verification)

45度では元の形を保ち、その先で中間の形を経由します。101段階の向きと3通りの開閉で新しい面の反転はありませんでした。モーション、6表情、髪の物理設定はv46と同一です。

音声は **VOICEVOX:春日部つむぎ**（採用音声I）です。Bluetooth出力での録画では発話途中に約0.32秒のずれが再現しました。ViewerだけをMacの内蔵スピーカー経由に設定すると、収録音の途中でのずれは観測されず、音声と口の動きの測定差は約0.014秒でした（30fps）。映像と音声は同じ位置で切り出し、音声単独の補正は行っていません。[出力経路の比較](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v47-intermediate-contour-study/verification/audio-route-comparison.json)・[同期測定](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v47-intermediate-contour-study/verification/video-sync-speaker.json)・[採用音声Iの案内](https://github.com/tyamada/koyomi-live2d/blob/bd3376b02a7b0ff1bca86903e3ba0b891ed6aff1/audio/README.md)

独自モデル・素材・モーション・文書・映像部分には権利の保有範囲でCC BY 4.0を適用します。合成音声は対象外で、VOICEVOXと春日部つむぎの利用条件に従います。単体WAVと全画面録画は公開物から除外しています。[利用条件](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v47-intermediate-contour-study/LICENSE.md)・[クレジット](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v47-intermediate-contour-study/CREDITS.md)

## クレジット

- キャラクター・作品：『ためし部』小坂こよみ／こまいろ日和（Komairo Hiyori）
- 音声：**VOICEVOX:春日部つむぎ**
- 制作・書き出し・実行確認：Live2D Cubism Editor / Viewer 5.3.05
- v47はv44の肌と目を継承し、v42の輪郭を参照し既存の肌に中間キーを追加した試作です。

独自素材は[CC BY 4.0](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v47-intermediate-contour-study/LICENSE.md)、合成音声は例外です。VOICEVOXと春日部つむぎの規約を別途確認してください。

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

採用音声Iなどの合成音声はCC BY 4.0対象外で、VOICEVOXおよび春日部つむぎの規約に従います。採用音声I付き動画の合成音声にもこの例外が適用されます。この公開用配布物には単体WAVを含みません。[クレジット](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v47-intermediate-contour-study/CREDITS.md)を確認してください。

クレジット例：『ためし部』小坂こよみ Live2D v47開発試作・採用音声I／©こまいろ日和／校内くらし試作部／出典 https://github.com/tyamada/manga-prompt-kit/tree/main/live2d/koyomi ／CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ ／改変内容（改変した場合）。
