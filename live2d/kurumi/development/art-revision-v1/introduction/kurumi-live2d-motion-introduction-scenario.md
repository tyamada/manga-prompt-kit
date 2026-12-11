# 三輪くるみ Live2D 動作紹介

全身と動作の拡大を同時に映す29.5秒の横長動画です。自己紹介、あいさつ、説明、お礼、顔の動きという流れに、指差しと左右の重心移動を加えました。

| 開始 | 内容 | ナレーション |
| --- | --- | --- |
| 0.00秒 | 自己紹介 | こんにちは。ためし部の、三輪くるみです。 |
| 3.20秒 | あいさつ | まずは、手を振ってごあいさつ。 |
| 6.80秒 | 指差し | 注目してほしいところは、指で示します。 |
| 10.40秒 | 説明 | 説明するときは、手のひらを上に向けます。 |
| 14.80秒 | お礼 | お礼は、軽くおじぎ。 |
| 18.70秒 | 重心移動 | 両足はそのまま。左右に重心を移して、真ん中へ。 |
| 23.70秒 | 顔と表情 | 顔の向き、まばたき、口の動きも。 次は、何を作ろっか？ |

こよみv9は自己紹介、あいさつ、説明、お礼のあとにまばたきと口の動き、待機中の重心移動を見せます。凪v17も自己紹介からお礼まで同じ順で、最後に顔の向き・視線・まばたきを拡大します。[こよみv9の字幕](https://github.com/tyamada/manga-prompt-kit/blob/main/live2d/koyomi/development/illustration-fullbody-v9/introduction/koyomi-v9-introduction-tsumugi.vtt) · [凪v17の制作記録](https://github.com/tyamada/manga-prompt-kit/blob/main/live2d/nagi/development/nagi-fullbody-temple-v17/README.md#動作紹介動画)

くるみの映像は、左右の重心移動の待機復帰を修正したモデルをCubism Coreで描画しました。口の開きはナレーションの音量に合わせ、全身原画が表示される区間は原画の口形が優先されます。

『ためし部』三輪くるみ ／ こまいろ日和

音声は **VOICEVOX:四国めたん（ノーマル）** で新規に合成しました。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/) · [四国めたんの利用ガイドライン](https://zunko.jp/guideline.html)
