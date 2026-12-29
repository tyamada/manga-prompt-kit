# 折原すみれ Live2D

> **折原すみれの公開先が変わりました。** [紹介映像と配布](https://tyamada.github.io/sumire-live2d/) · [新しいリポジトリ](https://github.com/tyamada/sumire-live2d)
> このページでは移行前の資料と旧リンクを引き続き参照できます。

[Live2Dの制作依頼原文（Qiita「マンガ制作シリーズ」第12回の参照資料）](handoff-prompts.md)

**新規全身モデル v1**の音声付き動作紹介では、手振り、手のひらを返す説明、おじぎ、左右の重心移動を全身と上半身で見せます。終盤は顔の向き、視線、まばたきを拡大します。[GitHub Pages](https://tyamada.github.io/manga-prompt-kit/#sumire-independent-fullbody-v1-introduction) · [MP4](development/independent-fullbody-v1/preview/sumire-independent-fullbody-v1-introduction.mp4) · [VTube Studio用モデルZIP（SDK 5.0）](https://github.com/tyamada/manga-prompt-kit/raw/refs/heads/main/live2d/sumire/development/independent-fullbody-v1/sumire-independent-fullbody-v1-sdk50.zip) · [YouTubeで視聴](https://www.youtube.com/watch?v=V6-wctwDzqw) · [台本と実機検証](development/independent-fullbody-v1/README.md)

**全身原画版 v14**の音声付き動作紹介では、手振り、手のひらを返す説明、深いおじぎ、顔の向きと視線を全身と拡大で紹介します。[VTube Studio用モデルZIP（SDK 5.0）](https://github.com/tyamada/manga-prompt-kit/raw/refs/heads/main/live2d/sumire/development/illustration-fullbody-v14/sumire-illustration-v14-sdk50.zip) · [GitHub Pages](https://tyamada.github.io/manga-prompt-kit/#sumire-v14-motion-showcase) · [MP4](development/illustration-fullbody-v14-motion-showcase/sumire-v14-motion-showcase.mp4) · [YouTubeで視聴](https://www.youtube.com/watch?v=OaK0H5299e0) · [台本と制作記録](development/illustration-fullbody-v14-motion-showcase/README.md)

[全身原画版 v13](development/illustration-fullbody-v13/README.md)に、20姿勢の原画、あいさつ・紹介・おじぎのモーション、編集データ、VTube Studio用モデル、実機録画をまとめました。

[v11 VTube Studio開発版](v11-vtube-studio/README.md) · [モデルZIP](v11-vtube-studio/sumire-v11-vtube-studio-sdk50.zip) · [導入手順](v11-vtube-studio/VTube-Studio.md)

WindowsのSteam版で読み込み・紹介再生・合成入力を確認し、短いまばたきに合わせて開閉設定を調整しました。[測定CSV](v11-vtube-studio/vts-api-short-blinks-smoothing2.csv)

## v01 開発版

『ためし部』折原すみれの冬の室内制服を使った正面モデルです。眼鏡のブリッジを左右のリムの間に配置し、口は1枚のメッシュで開閉します。

![閉じ口、半開き、全開の比較](sumire-v01-mouth-check.png)

| ファイル | 内容 |
| --- | --- |
| [Viewer用ZIP](sumire-v01-runtime-mouth-fix.zip) | SDK 5.3形式のモデル、テクスチャ、6表情のプリセット、4モーション |
| [Cubism Editor用CMO3](sumire-v01-rig-mouth-fix.cmo3)・[分割PSD](sumire-v01-face-parts-mouth-fix.psd) | 編集原本と13層の作画素材 |
| [無音デモ](sumire-v01-showcase-silent.mp4)・[音声付きデモ](sumire-v01-showcase-voice.mp4) | 修正版モデルの30秒の試験動画 |
| [VOICEVOX調声プロジェクト](sumire-v01-voice.vvproj) | デモの台詞2本 |
| [SHA-256](SHA256SUMS) | 配布ファイルの照合用 |

## 再生と確認

1. ZIP全体を展開し、Cubism Viewer 5.3.05で `runtime-v01-mouth-fix/sumire-v01-rig-mouth-fix.model3.json` を開きます。
2. `RigCheck` モーションで口と目の開閉、頭部の移動・傾きを確認できます。`Showcase` は表情切り替えの試験用です。
3. 手動で確認する場合は `ParamMouthOpenY` を 0（閉じ口）から1（全開）まで動かします。Coreで0、0.05、0.25、0.5、0.75、1を検証し、旧閉じ口メッシュの不透明度が0のまま、口の高さが増えることを確認しました。

両動画は540 × 720、30 fps、30秒です。音声付きデモでは、AACを復号した音声の有音区間と口開閉の設定が、2台詞の開始・終了でいずれも同じフレームでした。音量に合わせた口開閉の試験で、母音ごとの口形は検証範囲に含まれません。

頭部X・Yは小幅の平行移動で、斜め向きの立体変形は制作中です。半目での開閉パーツの重なり、独立した視線・眉・髪揺れ、表情ごとの描き分け、配信アプリでの追従は今後の確認・制作項目です。

## クレジットと利用条件

『ためし部』と折原すみれ © こまいろ日和／校内くらし試作部。採用プロフィールと冬服・室内設定を参照してLive2D用に描き起こし、レイヤー分割と可動化を行いました。[採用プロフィール](https://github.com/tyamada/manga-prompt-kit/releases/tag/pixiv-tameshibu-characters-20261109-v1) · [衣装設定](../../series/tameshibu/wardrobe-20261118/README.md)

モデル・編集素材・確認画像・試験動画の映像部分・調声設定・本文は、権利を保有する範囲で [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.ja) です。再配布や改変の際は作者、出典、ライセンス、改変の有無を示してください。[リポジトリの利用条件](../../LICENSE.md)

音声は **VOICEVOX:雨晴はう**（ノーマル）。合成音声には個別の利用条件が適用されます。動画を再利用する際は音声クレジットを表示し、各音声の利用条件に従ってください。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/) · [雨晴はう利用規約](https://amehau.com/rules/amehare-hau-rule)
