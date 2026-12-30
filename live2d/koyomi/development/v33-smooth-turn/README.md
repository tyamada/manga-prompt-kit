# こよみ v33：正面から右斜めへの連続向き

再生するには、新公開元の[実行モデル一式](https://github.com/tyamada/koyomi-live2d/tree/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v33-smooth-turn/runtime)をフォルダー構成を保ったまま取得し、`koyomi-v33.model3.json` を開いてください。

v31の顔立ちを保ちながら、v32で二重輪郭が出ていた途中の切替を作り直した検証版です。**同じ原画を連続して変形し、頭部画像の半透明切替を使いません。** 右45度は作画上の目標で、実際の角度を測定したものではありません。

![連続右向きの5段階](https://raw.githubusercontent.com/tyamada/koyomi-live2d/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v33-smooth-turn/preview/smooth-turn-comparison.jpg)

[音声付き・連続右向き30秒](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v33-smooth-turn/preview/showcase-turn-30s.mp4) · [同じ動画の無音版](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v33-smooth-turn/preview/showcase-turn-30s-silent.mp4) · [途中の口・閉眼を低速確認](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v33-smooth-turn/preview/smooth-turn-check.mp4)

![右向きの6表情](https://raw.githubusercontent.com/tyamada/koyomi-live2d/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v33-smooth-turn/preview/profile-r45-six-expressions.jpg)

[音声付き・右向き終点の6表情30秒](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v33-smooth-turn/preview/showcase-r45-30s.mp4) · [終点の無音版](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v33-smooth-turn/preview/showcase-r45-30s-silent.mp4)

音声：**VOICEVOX:春日部つむぎ**。Cubism Viewerの実際の再生を収録しています。動画の音声・映像を別々にずらす補正や、録音後の音声差し替えはしていません。先頭の待ち時間は音声と映像を一緒にカットしています。

## v31の顔立ちと元データ

連続向きの値が0のとき、顔向き・上下・口・閉眼の360条件と、元の30秒モーションの901フレームで、v31との形状差は**0px**、表示率の差も0でした。v32にあった通常シーンで最大約2.18原画pxの形状差を解消しています。

35層PSDのうち33層は描画内容・位置・可視状態が元と同じです。首と肌の2層には、正面で隠れる下描きだけを補完しました。**35層を合成した正面画像はv31と画素単位で同一**です。表情・音声・元の30秒モーション・物理演算設定を保持し、目・眉・口・髪留めの見える原画を描き替えていません。

## 開く・再生する

1. Cubism Viewerで [`runtime/koyomi-v33.model3.json`](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v33-smooth-turn/runtime/koyomi-v33.model3.json) を開きます（SDK 5.3対応）。
2. 自動目パチ・カーソル追従・呼吸・アイドリングモーション・手動表情は解除し、最初にパラメータをデフォルト値へ戻します。
3. `motions > ShowcaseTurn` は正面と右斜めを滑らかに往復する30秒シーンです。口・まばたき・6表情・小さな顔の傾きと、元の髪物理演算を併用するため、**物理演算をオン**にします。
4. `ShowcaseR45` は右向きの終点で同じ音声と6表情を確認します。`Showcase` は通常向きです。各シーンには連続向きの値も含めています。
5. `SmoothTurnCheck` は0・25・50・75・100%の向きで口・閉眼を確認する20秒モーションです。比較用には物理演算をオフにします。上記の低速動画もオフで収録しています。
6. 配布モデルは無音です。音声付き確認は動画を利用してください。自分の環境で音声を用意する場合は[安定版の音声追加手順](https://github.com/tyamada/koyomi-live2d/blob/bd3376b02a7b0ff1bca86903e3ba0b891ed6aff1/audio/README.md)を参照します。単体WAVとSound参照は配布物から除いています。

連続向きは `ParamProfileR45`（0〜1、初期値0）です。途中の値も使用できます。元の `ParamAngleX/Y/Z` による小さな揺れ、まばたき、視線、口、6表情、毛束の制御と併用します。表情設定は口開閉を上書きしません。

## 編集データ

再編集するときは新公開元の[首と肌のSVG・PNGと比較記録](https://github.com/tyamada/koyomi-live2d/tree/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v33-smooth-turn/source)から必要なファイルを取得し、この版の作業用コピーの `source/` 以下に同じ階層で配置してください。

[`source/koyomi-v33.cmo3`](source/koyomi-v33.cmo3) がCubism編集原本、[`source/koyomi-v33.psd`](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v33-smooth-turn/source/koyomi-v33.psd) が35層の統合原画です。首・肌の補完は新公開元のSVG・PNG、構成は [rig-notes.json](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v33-smooth-turn/source/rig-notes.json) に記録しました。

[`neck-update-original-layers.psd`](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v33-smooth-turn/source/neck-update-original-layers.psd) は首・肌の補完を含む**元の26層PSDへの差し替え専用**です。35層の統合PSDを元の26層PSDへ差し替えると、別PSDで追加した毛束や笑顔目を重複させる可能性があるため、用途を区別してください。

## 実行確認と残る範囲

途中値を含む1,800条件で表示中パーツの新たな三角形反転は0。0〜1を1,000段階に分けた検査でも形状は連続し、表示率は変わりません。口開閉0.1以上では閉眼中も閉じ口線は非表示です。6表情と口の24条件、髪揺れ56条件も確認しています。

音声付き2動画では口の遅れをいずれも約16msと推定しました（30fps測定の誤差約33ms）。肩4領域の移動は0pxでした。口面積と曲線の対応による推定で、音素単位の一致を保証するものではありません。[実行記録](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v33-smooth-turn/verification/runtime.json)と[元のモーションの比較](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v33-smooth-turn/verification/motion-preservation.json)を参照してください。

この版は正面原画を使った右斜め向きの連続変形です。専用の鼻・耳・遠い目の隠れ方まで完成させた横顔輪郭、左向き・80度、VTube Studio追従、全身・手の演技は別の残作業です。v32の専用原画・固定角度試作と、安定配布v31は保全しています。

## 利用条件

独自のモデル・原画・文書・動画の映像部分は **CC BY 4.0**、合成音声は対象外です。[LICENSE.md](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v33-smooth-turn/LICENSE.md)と[CREDITS.md](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v33-smooth-turn/CREDITS.md)を確認してください。音声付き2動画を映像も音声も一律にCC BY 4.0として扱わないでください。無音版も新公開元に収録しています。単体WAV、個人パスが映る全画面録画、SDK・アプリ本体は含みません。

## 編集原本の保存差の修正（2026-11-24）

公開当初のCMO3が最終の実行モデルより前の保存状態だったため、最終編集状態へ更新しました。開き直して書き出したMOC3・テクスチャが、確認済みv33とバイト単位で一致しています。実行モデルと確認動画は変更していません。[照合記録](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v33-smooth-turn/verification/editor-recovery.json)。

新公開元の[v31との照合記録](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v33-smooth-turn/source/baseline.json)と統合PSDを復元する場合は、この版の作業用コピーの `source/` に元の名前で保存してください。照合の基準は[旧公開元のv31編集原本](../../source/koyomi-v31.cmo3)です。

再インポートする場合は、新公開元から差し替え用PSDを取得し、この版の作業用コピーの `source/` に元の名前で保存してください。Cubism Editorでは、取得したPSDと同名の既存原画を選んで差し替えてください。

## クレジット

- キャラクター・作品：『ためし部』小坂こよみ／こまいろ日和（Komairo Hiyori）
- 音声：**VOICEVOX:春日部つむぎ**
- 制作・書き出し・実行確認：Live2D Cubism Editor / Viewer 5.3.05
- v33はv31の見える原画・目・眉・口・6表情を再利用し、既存の変形枠へ連続右向きを追加しました。今回の下描き補完は既存SVGの塗りと元の髪素材の再利用によるもので、新しい横顔画像の生成は行っていません。基礎素材には過去のAI生成・補完部分を含みます。

独自素材は[CC BY 4.0](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v33-smooth-turn/LICENSE.md)、合成音声は例外です。VOICEVOXと春日部つむぎの規約を別途確認してください。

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

[`preview/showcase-turn-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v33-smooth-turn/preview/showcase-turn-30s.mp4) と [`preview/showcase-r45-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v33-smooth-turn/preview/showcase-r45-30s.mp4) の合成音声はCC BY 4.0対象外で、VOICEVOXおよび春日部つむぎの規約に従います。音声を含めた動画全体をCC BY 4.0のみで利用できると解釈しないでください。各動画の無音版も新公開元に収録しています。単体WAVは配布しません。[クレジット](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v33-smooth-turn/CREDITS.md)を確認してください。

クレジット例：『ためし部』小坂こよみ Live2D v33連続右向き／©こまいろ日和／校内くらし試作部／出典 https://github.com/tyamada/manga-prompt-kit/tree/main/live2d/koyomi ／CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ ／改変内容（改変した場合）。
