# Folimeld macOS Homebrew版ショートの制作記録

2026年11月29日（JST）公開。Folimeld 0.3.11で『ためし部』第4話の日本語版PDFを開き、2ページ目の90度右回転、空白ページの挿入、別名保存を紹介しました。案内役は小坂こよみ Live2D v38、音声は VOICEVOX:春日部つむぎです。

- [YouTube Shorts](https://www.youtube.com/shorts/GsnVpJhtrBo)
- [Xの案内投稿](https://x.com/tyamada22/status/2126881165495922785)
- [画面テキストとナレーションの構成](script_ja.md)
- [カット割り（TSV）](timeline.tsv)
- [確認記録](review.md)
- [使用素材とクレジット](assets.md)

## 制作手順

1. **操作画面を作る。** Mac上でFolimeldのソースをHomebrew配布モードとして起動しました。日本語UIのウィンドウを1080×700に設定し、QtでPDFを開いた直後と各操作後の静止画を取得しました。縦画面ではウィンドウ全体と拡大した部分を併記しています。Homebrewの導入コマンドは最後のカードに掲載しました。導入・起動の検証は[別途実施したFolimeldの検証記録](https://github.com/tyamada/Folimeld/blob/de4b1589dd70b155625fd70acc2f965b2f7ce696/documentation/macos-homebrew-0311-verification.txt)を参照してください。
2. **音声と表情を作る。** 新規のナレーションをVOICEVOXで合成しました。音声の短い区間（約56 ms）のRMS振幅から口の開き量を求め、Live2Dの `ParamMouthOpenY` を動かしました。表情にはまばたきと小さな顔の傾きを加え、透過PNGを毎秒12枚出力しました。
3. **縦画面に合成する。** 音声をFFmpegで0.8倍速にし、開始を550 ms遅らせました。口パクも同じ時間軸を使い、動画時刻を `(時刻 − 0.55秒) × 0.8` で音声素材の時刻へ変換しています。画面キャプチャ、テロップ、こよみを720×1280で合成し、1080×1920、24 fps、35秒のMP4（H.264/AAC）に書き出しました。
