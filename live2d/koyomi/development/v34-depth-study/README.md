# こよみ v34：右斜め向きの遠近調整

再生するには、新公開元の[実行モデル一式](https://github.com/tyamada/koyomi-live2d/tree/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v34-depth-study/runtime)をフォルダー構成を保ったまま取得し、`koyomi-v34.model3.json` を開いてください。 [モーションの維持を確認した記録](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v34-depth-study/verification/motion-preservation.json)

v33の同じ原画と連続変形を基に、遠い目の幅、鼻の位置・幅、鼻筋側の目の隠れ方と耳が髪から出る範囲を調整した開発版です。頭部画像の切替は使いません。45度は作画上の目標で、実角度を測定したものではありません。

![5段階の顔向き](https://raw.githubusercontent.com/tyamada/koyomi-live2d/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v34-depth-study/preview/smooth-turn-comparison.jpg)

[音声付き・連続向き30秒](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v34-depth-study/preview/showcase-turn-30s.mp4) · [無音版](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v34-depth-study/preview/showcase-turn-30s-silent.mp4) · [途中角度の低速確認](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v34-depth-study/preview/smooth-turn-check.mp4)

![v33との右向き比較](https://raw.githubusercontent.com/tyamada/koyomi-live2d/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v34-depth-study/preview/v33-v34-right-comparison.jpg)

![右向きの6表情](https://raw.githubusercontent.com/tyamada/koyomi-live2d/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v34-depth-study/preview/profile-r45-six-expressions.jpg)

[音声付き・右向き終点30秒](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v34-depth-study/preview/showcase-r45-30s.mp4) · [無音版](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v34-depth-study/preview/showcase-r45-30s-silent.mp4)

音声：**VOICEVOX:春日部つむぎ**。Viewerの実再生を録画し、音声と映像を別々にずらす補正・録音後の音声差し替えは行っていません。待ち時間は音声と映像を一緒にカットしています。今回の口面積と元モーションの比較では、音声に対する口の遅れは連続向き約0.008秒、右向き終点約0.006秒（30fpsの測定分解能は約0.033秒）でした。録画中はViewerを1画面だけ動かし、動画変換などの重い処理を停止しています。

## 調整内容

- 通常目・閉じ目・笑顔目を同じ枠で遠近変形し、遠い側を控えめに狭めました。虹彩は元の視線移動の親設定を保った別枠で合わせています。
- 鼻は元の小さな描き方を残し、右向きでの位置と幅を調整。耳は元の横髪へ追従する覆いで隠します。元の35層を保持し、元の肌・髪の画素から鼻筋側と遠い耳を覆う小さな2層を追加。正面では非表示、右向きで表示します。肌の試行変形は解除しました。
- 低速確認で見つかった、ごく小さな開口で閉じ口線と口内の線が重なる問題を修正。開口0〜0.049では口内・舌を非表示、0.05以上では閉じ口線を非表示にし、切替区間を0.001へ短縮しています。歯は既存の表示率とクリッピングを保持します。
- 元のWAV、30秒モーション、6表情、物理演算設定を保持。配布物には単体WAVを含めません。

## 開く・再生する

1. Cubism Viewerで [`runtime/koyomi-v34.model3.json`](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v34-depth-study/runtime/koyomi-v34.model3.json) を開きます（SDK5.3対応）。
2. 自動目パチ・カーソル追従・呼吸・アイドリングモーション・手動表情を解除し、パラメータをデフォルトへ戻します。
3. `ShowcaseTurn` は連続向き、`ShowcaseR45` は終点、`Showcase` は通常向きの30秒シーンです。元の毛束物理演算も使うため、物理演算をオンにします。
4. `SmoothTurnCheck` は途中の5段階で口・閉眼を確認する20秒シーンです。この比較動画は物理演算オフです。
5. 配布モデルは無音です。音声付き確認は動画を利用してください。音声を自分で追加する場合は[安定版の案内](https://github.com/tyamada/koyomi-live2d/blob/bd3376b02a7b0ff1bca86903e3ba0b891ed6aff1/audio/README.md)を参照してください。

連続向きは `ParamProfileR45`（0〜1、初期値0）。元の顔向き・傾き・視線・まばたき・口・6表情と併用します。

## 編集原本と検証

再編集するときは新公開元の[鼻筋・耳・首・肌の原画と比較記録](https://github.com/tyamada/koyomi-live2d/tree/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v34-depth-study/source)から必要なファイルを取得し、この版の作業用コピーの `source/` 以下に同じ階層で配置してください。

[`source/koyomi-v34.cmo3`](source/koyomi-v34.cmo3) が編集原本、[`source/koyomi-v34.psd`](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v34-depth-study/source/koyomi-v34.psd) が37層PSDです。元の35層は同一、追加2層は初期非表示で、正面の合成画素はv33と同一です。追加用の2層PSDは [`depth-overlap-add.psd`](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v34-depth-study/source/depth-overlap-add.psd) です。[`neck-update-original-layers.psd`](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v34-depth-study/source/neck-update-original-layers.psd) は元の26層PSDへ差し替える専用素材で、37層PSDとは用途を区別してください。[設定記録](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v34-depth-study/source/rig-notes.json)。

正面の通常顔の形状差はv33に対して約0.00017原画px。追加した目の親変形の補間により、元の30秒901フレームでは最大約2.17原画px、顔X±30等の360条件では最大約4.66原画pxの差があります。完全な形状一致とは扱いません。通常シーンの肌・輪郭・髪の形状差は0です。開き始めの口の表示率は上記の不具合修正のため変更しています。

追加した覆いは135条件で形状反転0。肌の再配置ではUVが最大約0.45テクスチャpx調整され、肌のアトラスを再描画しています。他の既存素材の画素は保持しています。保存済みCMO3を開き直し、同一のMOC3・テクスチャを再現できることも確認しました。

途中値を含む1,800条件で新たな三角形反転0、1,000段階の連続性、6表情と口の24条件、髪揺れ56条件を確認。口の切替は2,000条件で確認しました。[検証記録](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v34-depth-study/verification/runtime.json)。

## 範囲と利用条件

この版は正面原画を使った右斜めの遠近調整です。鼻の描線は元のこよみの小さな表現を保ち、鼻筋側の覆いで遠い目の鼻側を隠します。左向き・80度、VTube Studio追従、全身・手の演技も別の残作業です。v31安定版、v32試作、v33は保持します。

独自のモデル・原画・文書・映像部分は **CC BY 4.0**、合成音声は例外です。[利用条件](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v34-depth-study/LICENSE.md)・[クレジット](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v34-depth-study/CREDITS.md)を確認してください。単体WAV、個人パスが映る全画面録画、SDK・アプリ本体は含みません。

新公開元の[v31との照合記録](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v34-depth-study/source/baseline.json)、[追加原画の記録](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v34-depth-study/source/overlap-source.json)、[制作設定](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v34-depth-study/source/rig-notes.json)と統合PSDを復元する場合は、この版の作業用コピーの `source/` に元の名前で保存してください。照合の基準は[旧公開元のv31編集原本](../../source/koyomi-v31.cmo3)です。

再インポートする場合は、新公開元から差し替え用PSDを取得し、この版の作業用コピーの `source/` に元の名前で保存してください。Cubism Editorでは、取得したPSDと同名の既存原画を選んで差し替えてください。

## クレジット

- キャラクター・作品：『ためし部』小坂こよみ／こまいろ日和（Komairo Hiyori）
- 音声：**VOICEVOX:春日部つむぎ**
- 制作・書き出し・実行確認：Live2D Cubism Editor / Viewer 5.3.05
- v34はv33の原画と連続向きを基に、遠い目・鼻の変形と、元の肌・髪を切り出した2層による局所的な覆いを追加しました。今回の新規画像生成はありません。基礎素材には過去のAI生成・補完部分を含みます。

独自素材は[CC BY 4.0](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v34-depth-study/LICENSE.md)、合成音声は例外です。VOICEVOXと春日部つむぎの規約を別途確認してください。

- [VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)
- [VOICEVOX Q&A](https://voicevox.hiroshiba.jp/qa/)
- [春日部つむぎ公式規約案内](https://tsumugi-official.studio.site/rule)

音声を含む場合のクレジット例：`音声：VOICEVOX:春日部つむぎ`。音声を素材として取り出して配布する許可を、本ライセンスで与えるものではありません。独自映像の再利用には無音版も利用できます。

Live2DのSDK・Core・Editor・Viewerおよび改変Viewerの実行ファイルは含みません。各ソフトウェアや商標にCC BY 4.0を適用するものではありません。こよみの外見は春日部つむぎの公式キャラクター画像ではありません。

- [Cubism Editor使用許諾契約](https://www.live2d.com/eula/live2D-editor-software-license-agreement_jp.html)
- [Cubism Core使用許諾契約](https://www.live2d.com/eula/live2d-proprietary-software-license-agreement_jp.html)

今回のv34はv33の原画を保持した遠近変形と口の表示切替の調整です。新規画像生成は行っていません。

## Creative Commons Attribution 4.0 International

SPDX-License-Identifier: CC-BY-4.0

© 2026 こまいろ日和（Komairo Hiyori）／校内くらし試作部

この配布物の独自のモデル、編集素材、画像、モーション、文書、検証記録、動画の映像部分を、権利の存在と保有の範囲でCC BY 4.0により提供します。商用利用・改変・再配布ができます。作者・出典・ライセンスへのリンクと、改変した場合はその旨を示してください。追加の用途制限・再配布禁止は設けません。

[ライセンスの説明](https://creativecommons.org/licenses/by/4.0/deed.ja) · [正式なリーガルコード](https://creativecommons.org/licenses/by/4.0/legalcode.ja)

既存素材のAI生成・補完部分を含みます。著作権が成立しない部分について排他的な権利を主張せず、第三者の商標・ソフトウェア・音声ライブラリの権利を許諾するものではありません。

### 音声の例外

[`preview/showcase-turn-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v34-depth-study/preview/showcase-turn-30s.mp4) と [`preview/showcase-r45-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v34-depth-study/preview/showcase-r45-30s.mp4) の合成音声はCC BY 4.0対象外で、VOICEVOXおよび春日部つむぎの規約に従います。音声を含めた動画全体をCC BY 4.0のみで利用できると解釈しないでください。各動画の無音版も新公開元に収録しています。単体WAVは配布しません。[クレジット](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v34-depth-study/CREDITS.md)を確認してください。

クレジット例：『ためし部』小坂こよみ Live2D v33連続右向き／©こまいろ日和／校内くらし試作部／出典 https://github.com/tyamada/manga-prompt-kit/tree/main/live2d/koyomi ／CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ ／改変内容（改変した場合）。
