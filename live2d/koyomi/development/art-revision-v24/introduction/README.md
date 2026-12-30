# 小坂こよみ Live2D 音声付き紹介動画 v24

[紹介動画](https://raw.githubusercontent.com/tyamada/koyomi-live2d/45b1724c029d682c75918399cc0f0813c18f3201/development/art-revision-v24/introduction/koyomi-v24-introduction-voice-i.mp4)は15.7秒、1280×720、60 fpsです。『ためし部』の発案係・小坂こよみの全身と、表情や手元の拡大を並べました。日本語字幕を画面内に表示します。

| 時刻 | 内容 |
| --- | --- |
| 0.00〜9.55秒 | 春日部つむぎの採用音声Iで自己紹介。既存のまばたきと口パクに、手振り・指差し・ガッツポーズを重ねます。 |
| 9.65〜12.35秒 | 手のひらを返す説明の動き。 |
| 12.65〜14.75秒 | 前腕と手の描画順を直したv24のおじぎ。 |

[全身原画修正版v24](../README.md)（`2211796b132cb0fd81a9b266e74dfa9991908464`）をCubism Coreで描画しています。モーションファイルの曲線をそのまま再生し、採用音声Iと口パクを同じ時刻0秒から開始しました。音声に時間補正を加えていません。書き出し後の音声を3区間で原音と照合し、いずれも時間差は0 msでした。口の開閉入力と描画した口の高さの相関は、同じフレームで最大でした。[検証結果](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/art-revision-v24/introduction/verification.json)

[v24の紹介動画の再生成手順](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/art-revision-v24/introduction/README.md#制作環境で紹介動画を再生成する)に、旧公開元の固定版から描画スクリプトを取得する方法と、採用記録・音声の照合方法をまとめています。再生成には別途、制作時の `art-revision-v1/source/check_core.py`、採用音声Iの単体WAV、Cubism Coreなどが必要です。

© 2026 こまいろ日和／校内くらし試作部。映像部分には権利を有する範囲でCC BY 4.0を適用します。音声クレジットは **VOICEVOX:春日部つむぎ** です。音声はCC BY 4.0の適用範囲外で、音声提供元の規約が適用されます。[モデルと映像の利用条件](../runtime/koyomi-art-revision-v24/LICENSE.md) · [VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/) · [春日部つむぎ公式規約](https://tsumugi-official.studio.site/rule)

## 公開記録

2026-12-11 21:08 JST、Takuma Yamada Appsでの一般公開と、視聴ページでの再生を確認しました。説明欄に映像のCC BY 4.0適用範囲と音声の利用条件を記載しています。[YouTube](https://www.youtube.com/watch?v=9oYV-6olwFk)

同時刻に公開案内を確認しました。[@tyamada22の投稿](https://x.com/tyamada22/status/2131360432380412015)

> 【ためし部】小坂こよみのLive2D全身原画修正版v24を動画で紹介します。手振りや、深くおじぎしても両手が見えるようにした動きを収録しました。
> 音声：VOICEVOX:春日部つむぎ
> https://youtu.be/9oYV-6olwFk
> #ためし部 #Live2D
