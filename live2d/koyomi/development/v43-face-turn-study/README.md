# v43：v38の顔を使う連続変形の検証試作（80度は未完成）

再生するには、新公開元の[実行モデル一式](https://github.com/tyamada/koyomi-live2d/tree/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v43-face-turn-study/runtime)をフォルダー構成を保ったまま取得し、`koyomi.model3.json` を開いてください。

**45度から右80度までを完成させたモデルではありません。** v38の顔と既存の開閉・6表情の階層を使い、v42の中間向きの比率を参考に、同じ描画パーツを連続変形させる試作を行いました。v42の17パーツのリグそのものは未統合です。鼻の突出・遠い目の隠れ方・顎と首の接続が右80度の条件を満たさず、終点は未合格です。通常配布[v38](../../README.md)・[v40](https://github.com/tyamada/koyomi-live2d/blob/bb2f1a41f7bd31dd85da2e14f41106979e22f098/development/v40-right80-switching/README.md)・[v42](https://github.com/tyamada/koyomi-live2d/blob/bb2f1a41f7bd31dd85da2e14f41106979e22f098/development/v42-mid60-rig/README.md)は保持します。完成版のReleaseは更新していません。

## 確認動画と編集原本

- [顔向きの連続変形試作・採用音声I・開閉・6表情（30秒）](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v43-face-turn-study/preview/study-turn-30s.mp4)／[無音版](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v43-face-turn-study/preview/study-turn-30s-silent.mp4)
- [中間形状の音声同期確認・後半の6表情（30秒）](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v43-face-turn-study/preview/study-voice-30s.mp4)／[無音版](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v43-face-turn-study/preview/study-voice-30s-silent.mp4)
- [向きの途中フレーム](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v43-face-turn-study/preview/turn-states.jpg)／[6表情の比較](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v43-face-turn-study/preview/study-turn-six-expressions.jpg)
- Cubism編集原本：`source/koyomi-v43.cmo3`
- 実行モデル：[`runtime/koyomi.model3.json`](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v43-face-turn-study/runtime/koyomi.model3.json)
- [編集箇所・未合格理由](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v43-face-turn-study/source/editing-notes.json)

音声：**VOICEVOX:春日部つむぎ**（採用音声I）。映像と音声を同じ時間だけ切り出し、音声単独の同期補正は行っていません。単体WAVとSound参照は公開物に含めません。音声の再生成・自分の環境での組み合わせは[採用音声Iの案内](https://github.com/tyamada/koyomi-live2d/blob/bd3376b02a7b0ff1bca86903e3ba0b891ed6aff1/audio/README.md)を参照してください。

## 操作と検証範囲

Viewerの `StudyTurn` は最初の約10秒で45度基準と試作の終点を往復し、後半で中間形状の6表情を確認します。`StudyVoice` は中間形状を保持します。既存の名前 `ParamProfileR80` を使っていますが、値1を右80度の完成形として扱わないでください。`ParamProfileR45=1`、`ParamProfileR80Visible=0` を保持して `ParamProfileR80` を0〜1へ動かします。別の顔への表示切り替えはしません。

変更したモーションは顔向き3曲線だけです。目・口・表情・傾き・髪の動作曲線、6表情JSON、髪物理JSON、採用音声Iを保持しました。[動作曲線の照合](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v43-face-turn-study/verification/motion-preservation.json)。顔向き追加を使わない通常状態・正面〜45度・閉眼・開口・6表情は、v38と頂点差1e-6未満でした。101段階×3通りの開閉で、既存状態に対する表示中の面の反転は0です。[Coreの検証](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v43-face-turn-study/verification/core-verification.json)。これらの検査を、80度の作画や自然さの合格根拠にはしていません。

原画の再描画・新規画像生成はしていません。基礎PSDは[通常配布](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/source/koyomi-v38.psd)、中間原画と分割素材は[v42](https://github.com/tyamada/koyomi-live2d/blob/bb2f1a41f7bd31dd85da2e14f41106979e22f098/development/v42-mid60-rig/README.md)、右80度の素材は[v39](https://github.com/tyamada/koyomi-live2d/blob/bb2f1a41f7bd31dd85da2e14f41106979e22f098/development/v39-right80-continuous/README.md)を参照してください。首補正用の `R43_NeckFollow` は恒等変形の補助枠のみで、首の仕上げが完了したことを意味しません。

## 残る作業

v42の顔・目・鼻・耳・髪をv38の基準へ合わせ、45度・中間・80度のパーツ対応と隠れ方を作り直す必要があります。親変形だけの圧縮では正しい横顔にならないため、この試作を完成版へ置き換えません。80度の専用輪郭・遠い目の遮蔽・顎と首の局所形状、全角度での6表情と開閉の再検証が残っています。

## 利用条件

独自モデル・編集素材・モーション・文書・検証記録・映像部分は、権利の存在と保有の範囲で **CC BY 4.0**。**合成音声は対象外**でVOICEVOXと春日部つむぎの規約に従います。[利用条件](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v43-face-turn-study/LICENSE.md)・[クレジット](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v43-face-turn-study/CREDITS.md)。単体WAV・全画面録画・アプリ・SDKは含めません。

## クレジット

- キャラクター・作品：『ためし部』小坂こよみ／こまいろ日和（Komairo Hiyori）
- 音声：**VOICEVOX:春日部つむぎ**
- 制作・書き出し・実行確認：Live2D Cubism Editor / Viewer 5.3.05
- v43はv38の顔を使い、v42を中間向きの比率の参照として行った連続変形の検証試作です。右80度は未完成で、v42のリグは未統合です。新規画像生成はありません。

独自素材は[CC BY 4.0](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v43-face-turn-study/LICENSE.md)、合成音声は例外です。VOICEVOXと春日部つむぎの規約を別途確認してください。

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

[`preview/study-voice-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v43-face-turn-study/preview/study-voice-30s.mp4) と [`preview/study-turn-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v43-face-turn-study/preview/study-turn-30s.mp4) の合成音声はCC BY 4.0対象外で、VOICEVOXおよび春日部つむぎの規約に従います。音声を含めた動画全体をCC BY 4.0のみで利用できると解釈しないでください。各動画の無音版も新公開元に収録しています。この公開用配布物には単体WAVを含みません。[クレジット](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v43-face-turn-study/CREDITS.md)を確認してください。

クレジット例：『ためし部』小坂こよみ Live2D v43検証試作・採用音声I／©こまいろ日和／校内くらし試作部／出典 https://github.com/tyamada/manga-prompt-kit/tree/main/live2d/koyomi ／CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ ／改変内容（改変した場合）。
