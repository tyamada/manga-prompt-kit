# v44：奥側の目と肌の下塗りの修正試作

再生するには、新公開元の[実行モデル一式](https://github.com/tyamada/koyomi-live2d/tree/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v44-eye-skin-study/runtime)をフォルダー構成を保ったまま取得し、`koyomi.model3.json` を開いてください。

**右80度の完成版ではありません。** v43の連続変形試作を基に、奥側の目の表示切り替えと肌の下塗りを修正しました。v42の中間向きのリグは未統合です。鼻の突出・近い目と口の配置・顎と首・遠い耳と輪郭の仕上げが残っています。通常配布とReleasesは[v38](../../README.md)を維持します。

## 保存物

肌の編集元は新公開元の[v34の頭部PNG](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v34-depth-study/source/03_Skin_Head.png)です。[肌の位置合わせ記録](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v44-eye-skin-study/source/skin-registration.json) の `source_sha256` と照合できます。[生成条件](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v44-eye-skin-study/source/generation.json)と[生成指示](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v44-eye-skin-study/source/generation-prompt.txt)も新公開元にあります。生成直後の `skin-underpaint-generated.png` は同梱していません。

- [向きの往復・採用音声I・開閉・6表情（30秒）](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v44-eye-skin-study/preview/study-turn-30s.mp4)／[無音版](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v44-eye-skin-study/preview/study-turn-30s-silent.mp4)
- [中間向きの音声同期・6表情（30秒）](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v44-eye-skin-study/preview/study-voice-30s.mp4)／[無音版](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v44-eye-skin-study/preview/study-voice-30s-silent.mp4)
- [向きの途中フレーム](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v44-eye-skin-study/preview/turn-states.jpg)／[6表情比較](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v44-eye-skin-study/preview/study-turn-six-expressions.jpg)
- 編集原本：`source/koyomi-v44.cmo3`、実行モデル：[`runtime/koyomi.model3.json`](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v44-eye-skin-study/runtime/koyomi.model3.json)
- [横向き用の肌のPNG（新公開元）](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v44-eye-skin-study/source/R44_SkinClean.png)・[読み込み用PSD](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v44-eye-skin-study/source/skin-clean-add.psd)
- [編集箇所と残る作業](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v44-eye-skin-study/source/editing-notes.json)

## 今回の変更

奥側の白目・まぶた・閉じ目・笑顔目と虹彩を、既存の視線移動や開閉の階層を残したまま連動させました。`ParamProfileR80` の0.4から0.85で透明度を下げ、0.85以降は隠します。画像を透明にする補正であり、鼻による立体的な遮蔽の完成を意味しません。

肌に描き込まれていた前髪の線を除いた下塗り画像を用意し、元の193頂点の肌を複製して適用しました。通常は元画像、横向きでは新画像を表示します。新画像が十分に表示されてから元画像を隠し、肌に穴が空かない順序にしています。肌の追加親枠で形状差が出た試行は不採用とし、元メッシュを復元したうえで透明度を直接設定しました。

元の50パーツのUVとテクスチャ参照は完全一致、既存の参照画像領域の変更は0画素です。[画像参照の照合](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v44-eye-skin-study/verification/atlas-verification.json)。通常状態・正面〜45度・閉眼・開口・6表情の頂点位置はv38との差1e-6未満、101段階×3通りの開閉で新たな表示面の反転は0でした。[Core検証](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v44-eye-skin-study/verification/core-verification.json)。[肌と奥側の目の切り替え](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v44-eye-skin-study/verification/visibility-verification.json)。これらは右80度の作画・自然さの合格を意味しません。

## 再生と音声

Viewerの `StudyTurn` は最初の約10秒で往復し、後半で中間形状の6表情を表示します。`StudyVoice` は中間形状を保持します。`ParamProfileR45=1`、`ParamProfileR80Visible=0` を保ち、`ParamProfileR80` を0〜1へ動かす試作です。値1を右80度の完成形として扱わないでください。

**音声：VOICEVOX:春日部つむぎ**（採用音声I）。既存の目・口・表情・傾き・髪の動作曲線と6表情JSON・髪物理を保持しています。[動作曲線照合](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v44-eye-skin-study/verification/motion-preservation.json)。映像と音声を同じ時間だけ切り出し、音声単独の同期補正は行っていません。[録画の同期測定](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v44-eye-skin-study/verification/video-sync.json)。30fpsでの測定限界があります。

公開モデルには単体WAVとSound参照を含めません。[音声の利用案内](https://github.com/tyamada/koyomi-live2d/blob/bd3376b02a7b0ff1bca86903e3ba0b891ed6aff1/audio/README.md)に従って各自の環境で組み合わせてください。個人パスが映る全画面・ウィンドウ録画、アプリ・SDKも公開物に含めません。

## 利用条件

独自モデル・素材・モーション・文書・検証記録・映像部分は、権利の存在と保有の範囲で **CC BY 4.0**。**合成音声は適用対象外**で、VOICEVOXと春日部つむぎの利用条件に従います。[利用条件](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v44-eye-skin-study/LICENSE.md)・[クレジット](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v44-eye-skin-study/CREDITS.md)。AIで編集した肌の下塗りも、権利の存在と保有の範囲で同じ条件とします。第三者の権利を許諾するものではありません。

再インポートする場合は、新公開元から差し替え用PSDを取得し、この版の作業用コピーの `source/` に元の名前で保存してください。Cubism Editorでは、取得したPSDと同名の既存原画を選んで差し替えてください。

## クレジット

- キャラクター・作品：『ためし部』小坂こよみ／こまいろ日和（Komairo Hiyori）
- 音声：**VOICEVOX:春日部つむぎ**
- 制作・書き出し・実行確認：Live2D Cubism Editor / Viewer 5.3.05
- v44はv38由来の顔と動作を保ち、奥側の目の切り替えと肌の下塗りを修正した開発試作です。肌の下塗り画像はChatGPT画像生成で編集し、元画像の透明境界・座標へ登録しました。右80度は未完成、v42リグは未統合です。

独自素材は[CC BY 4.0](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v44-eye-skin-study/LICENSE.md)、合成音声は例外です。VOICEVOXと春日部つむぎの規約を別途確認してください。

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

[`preview/study-voice-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v44-eye-skin-study/preview/study-voice-30s.mp4) と [`preview/study-turn-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v44-eye-skin-study/preview/study-turn-30s.mp4) の合成音声はCC BY 4.0対象外で、VOICEVOXおよび春日部つむぎの規約に従います。音声を含めた動画全体をCC BY 4.0のみで利用できると解釈しないでください。各動画の無音版も新公開元に収録しています。この公開用配布物には単体WAVを含みません。[クレジット](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v44-eye-skin-study/CREDITS.md)を確認してください。

クレジット例：『ためし部』小坂こよみ Live2D v44開発試作・採用音声I／©こまいろ日和／校内くらし試作部／出典 https://github.com/tyamada/manga-prompt-kit/tree/main/live2d/koyomi ／CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ ／改変内容（改変した場合）。
