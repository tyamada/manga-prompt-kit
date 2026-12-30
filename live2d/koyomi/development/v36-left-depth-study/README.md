# こよみ v36：左斜めの目・鼻・耳の調整

再生するには、新公開元の[実行モデル一式](https://github.com/tyamada/koyomi-live2d/tree/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v36-left-depth-study/runtime)をフォルダー構成を保ったまま取得し、`koyomi-v36.model3.json` を開いてください。

v35の左右向きを基に、左向きで遠くなる目の幅、鼻筋側の隠れ方、耳を覆う髪を追加調整した開発版です。元の顔立ち・音声の発話曲線・6表情・毛束物理演算を保ちながら、Viewerで実再生を確認しました。

![左向き5段階](https://raw.githubusercontent.com/tyamada/koyomi-live2d/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v36-left-depth-study/preview/smooth-left-comparison.jpg)

[左右連続・音声付き30秒](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v36-left-depth-study/preview/showcase-both-30s.mp4) · [無音版](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v36-left-depth-study/preview/showcase-both-30s-silent.mp4) · [途中角度の低速確認](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v36-left-depth-study/preview/smooth-left-check.mp4)

![v35との比較](https://raw.githubusercontent.com/tyamada/koyomi-live2d/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v36-left-depth-study/preview/v35-v36-left-comparison.jpg)

![左向きの6表情](https://raw.githubusercontent.com/tyamada/koyomi-live2d/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v36-left-depth-study/preview/profile-l45-six-expressions.jpg)

[左終点・音声付き30秒](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v36-left-depth-study/preview/showcase-l45-30s.mp4) · [無音版](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v36-left-depth-study/preview/showcase-l45-30s-silent.mp4)

![閉眼と口の確認](https://raw.githubusercontent.com/tyamada/koyomi-live2d/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v36-left-depth-study/preview/blink-mouth-check.jpg)

音声：**VOICEVOX:春日部つむぎ**。Viewerでの実再生を録画し、動画と音声を別々にずらす補正・収録後の音声差し替えは使っていません。待ち時間は映像と音声を一緒にカットしています。口の遅れは測定上、左右連続約0.008秒、左終点約0.014秒（30fpsの測定分解能は約0.033秒）。[連続向き](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v36-left-depth-study/verification/both-video-verification.json)・[左終点](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v36-left-depth-study/verification/l45-video-verification.json)。録画中はViewerを1画面だけ動かし、重い動画変換を止めています。

## 調整内容

- 左向きで遠くなる通常目・笑顔目・閉じ目・まぶたを専用の枠にまとめ、控えめに細めました。瞳・虹彩・ハイライトは元の視線移動の親設定を保つ別枠で合わせています。
- 元の小さな鼻の描き方を保ち、左向きでの位置・幅を調整。鼻筋側は元の肌の画素を切り出した小さな覆いを追加しました。左右の原画が非対称なので、右用素材の単純な画像反転は使っていません。
- 遠い耳は元の横髪の画素を使った覆いで隠し、対応する毛束の揺れへ追従します。新しい2層は左終点で表示、正面・右向きでは非表示です。
- 閉じ目の画像に広い透明余白があったため、左の遠い目になる閉じ目 `50_Eye_R_Closed / ArtMesh0` のメッシュを4頂点から31頂点へ変更。線が欠けた粗い試行を修正し、分割間隔20・境界余白30で線を覆いました。元の画像と開閉の表示率は保持しています。
- 元のWAV、既存モーション、6表情、物理設定を保持し、口の表示切替（0.049まで閉じ口、0.05以上で閉じ口線を非表示）も継続しています。単体WAVは配布しません。

## 開く・再生する

1. Cubism Viewer（SDK5.3対応）で [`runtime/koyomi-v36.model3.json`](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v36-left-depth-study/runtime/koyomi-v36.model3.json) を開きます。
2. 自動目パチ・カーソル追従・呼吸・アイドリング・手動表情をオフにし、パラメータを初期値に戻します。
3. `ShowcaseBoth` が左右連続、`ShowcaseL45` が左終点です。髪の物理演算はオンで再生します。
4. `SmoothLeftCheck` は物理演算オフで、途中5段階の口とまばたきを確認します。`ShowcaseTurn`・`ShowcaseR45` は従来の右向きシーンです。
5. 配布モデルは無音です。音声付き確認は動画を使用してください。

既存ID `ParamProfileR45` は-1〜1。0は正面、正は右、負は左です。45度は作画上の目標で、物理的な角度を測定したものではありません。

## 編集原本と検証

再編集するときは新公開元の[左向きの鼻筋と耳のPNG・SVG](https://github.com/tyamada/koyomi-live2d/tree/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v36-left-depth-study/source)から必要なファイルを取得し、この版の作業用コピーの `source/` 以下に同じ階層で配置してください。

[CMO3](source/koyomi-v36.cmo3)はこの版に収録しています。[39層PSD](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v36-left-depth-study/source/koyomi-v36.psd)は新公開元から取得してください。元の37層は画素・位置・表示状態を保持し、新しい2層は初期非表示です。正面のPSD合成画素はv35と同一。[原画の照合](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v36-left-depth-study/source/left-overlap-source.json)・[設定記録](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v36-left-depth-study/source/rig-notes-v36.json)。追加用2層PSDは [`left-overlap-add.psd`](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v36-left-depth-study/source/left-overlap-add.psd) です。

正面・右向き2,160条件では、頂点数の変わらないパーツの最大形状差は約4.052原画px、表示率差0。元の30秒901フレームでは最大約0.353原画px、通常の正面は約0.046原画pxです。完全な形状一致とは扱いません。閉じ目は頂点数が変わるため点ごとの比較から除外し、画像の被覆と録画で確認しています。[形状照合](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v36-left-depth-study/verification/motion-preservation.json)。

左向き2,160条件と、表情・視線・髪1,620条件で表示中の三角形反転0。非表示状態の三角形の符号変化は96件で、表示中の形状と区別して記録。口切替は2,000条件で確認しました。[実行モデル](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v36-left-depth-study/verification/core.json)・[組合せ検査](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v36-left-depth-study/verification/invariants.json)。

追加素材は100%で空き領域へ配置。既存の見える画素と透明度は保持し、透明部分のRGBの変化は別記録しています。[アトラス照合](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v36-left-depth-study/verification/atlas-preservation.json)。閉じ目の被覆では画素境界の丸めによる6画素が1テクスチャpx以内にあり、それを超える欠けは0。[閉じ目の検査](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v36-left-depth-study/verification/closed-mesh-coverage.json)。保存した編集原本を開き直し、同一のMOC3・テクスチャ・物理JSONを再出力できることも確認しています。[再出力照合](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v36-left-depth-study/verification/editor-roundtrip.json)。

左右80度の専用横顔、全身・手の演技、VTube Studio追従は残作業です。安定版とReleasesはv31を維持し、この版は開発版として追加しています。

## 利用条件

独自のモデル・原画・文書・映像部分は **CC BY 4.0**、合成音声は例外です。[利用条件](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v36-left-depth-study/LICENSE.md)・[クレジット](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v36-left-depth-study/CREDITS.md)。単体WAV、個人パスが映る全画面録画、SDK・アプリ本体は配布しません。

制作時の機能参照：[Live2D公式・ワープデフォーマ](https://docs.live2d.com/cubism-editor-manual/making-and-placement-of-warp-deformer/)。

再インポートする場合は、新公開元から差し替え用PSDを取得し、この版の作業用コピーの `source/` に元の名前で保存してください。Cubism Editorでは、取得したPSDと同名の既存原画を選んで差し替えてください。

## クレジット

- キャラクター・作品：『ためし部』小坂こよみ／こまいろ日和（Komairo Hiyori）
- 音声：**VOICEVOX:春日部つむぎ**
- 制作・書き出し・実行確認：Live2D Cubism Editor / Viewer 5.3.05
- v36は元の37層を保持し、肌・横髪の画素から切り出した2層と左向きの目・鼻の調整を加えました。新規画像生成はありません。基礎素材には過去のAI生成・補完部分を含みます。

独自素材は[CC BY 4.0](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v36-left-depth-study/LICENSE.md)、合成音声は例外です。VOICEVOXと春日部つむぎの規約を別途確認してください。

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

[`preview/showcase-both-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v36-left-depth-study/preview/showcase-both-30s.mp4) と [`preview/showcase-l45-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v36-left-depth-study/preview/showcase-l45-30s.mp4) の合成音声はCC BY 4.0対象外で、VOICEVOXおよび春日部つむぎの規約に従います。音声を含めた動画全体をCC BY 4.0のみで利用できると解釈しないでください。各動画の無音版も新公開元に収録しています。単体WAVは配布しません。[クレジット](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v36-left-depth-study/CREDITS.md)を確認してください。

クレジット例：『ためし部』小坂こよみ Live2D v36左斜め細部／©こまいろ日和／校内くらし試作部／出典 https://github.com/tyamada/manga-prompt-kit/tree/main/live2d/koyomi ／CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ ／改変内容（改変した場合）。
