# 折原すみれ 全身モデルの動作紹介

[VTube Studio用モデルZIP（SDK 5.0）](https://github.com/tyamada/manga-prompt-kit/raw/refs/heads/main/live2d/sumire/development/illustration-fullbody-v14/sumire-illustration-v14-sdk50.zip) · [音声付き横長動画（MP4）](sumire-v14-motion-showcase.mp4) · [YouTubeで視聴](https://www.youtube.com/watch?v=OaK0H5299e0) · [GitHub Pages](https://tyamada.github.io/manga-prompt-kit/#sumire-v14-motion-showcase) · [日本語字幕](sumire-v14-motion-showcase.vtt) · [Cubismモーション](sumire-v14-motion-showcase.motion3.json) · [VOICEVOX合成クエリ](sumire-introduction-audio-queries.json)

## 参照したYouTube通常動画

- 小坂こよみv9。19.4秒。名乗り、手振り、手のひらを返す説明、お礼のおじぎ、まばたき・口の動き・重心移動の順。左の全身を保ち、右は上半身から顔の拡大に切り替える。[YouTube](https://www.youtube.com/watch?v=JOkXqrRgss0) · [公開版の字幕](../../../koyomi/development/illustration-fullbody-v9/introduction/koyomi-v9-introduction-tsumugi.vtt)
- 瀬尾凪v17。18.6秒。名乗り、あいさつ、説明、お礼の後、顔の向き・視線・まばたきを拡大して見せる。[YouTube](https://www.youtube.com/watch?v=HYbDvDUssds) · [公開版と時刻表](../../../nagi/development/nagi-fullbody-temple-v17/README.md)

YouTubeで通常の視聴ページと公開説明を照合し、リポジトリにある同じ公開版の映像で画面と台詞の構成を確認した。

## すみれ版の台詞と画面

| 章 | 台詞 | 動き |
| --- | --- | --- |
| 自己紹介 | こんにちは、折原すみれです。 | 全身と上半身を並べ、正面で名乗る |
| あいさつ | あいさつでは、顔の横で右手を振ります。 | 右手を上げ、手のひらを見せて振る |
| 説明 | 説明するときは、手のひらを上に返します。 | 右腕を伸ばし、手のひらを返して正面へ戻す |
| お礼 | お礼は、腰からゆっくりおじぎを。 | 発話を終えてから深い礼へ入り、頭頂を見せて正面へ戻る |
| 表情・視線 | 顔の向きや、視線、まばたきも見てください。 | 左側の全身を残し、右側を顔の拡大へ切り替える |

[全身原画版v14](../illustration-fullbody-v14/README.md)（`a11d9d7422a7f6c094b3da1bf9db8181df1c42a6`）を使用した。VOICEVOX 0.26.2の雨晴はう（ノーマル、話速0.94、音高−0.04、抑揚1.07）で5台詞を合成した。発話中の口は合成クエリの音素と音量に合わせた。おじぎは閉口してから開始し、顔の拡大に移る前に正面へ戻す。右側の拡大は各時刻で左側と同じ描画を使う。

1280×720、30 fps、653フレーム、21.77秒。Cubism Coreで描画し、両方の画角で3動作と最後の顔の拡大を確認した。MP4の映像と音声を全尺でデコードした。今回のモーションの確認環境はCubism Core。YouTubeの通常動画として2026年12月8日に公開し、再生と概要欄の台詞・音声クレジットを確認した。

『ためし部』折原すみれ © こまいろ日和／校内くらし試作部。音声は **VOICEVOX:雨晴はう**。映像・台本・モーションは権利を保有する範囲で [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.ja)。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/) · [雨晴はう利用規約](https://amehau.com/rules/amehare-hau-rule)
