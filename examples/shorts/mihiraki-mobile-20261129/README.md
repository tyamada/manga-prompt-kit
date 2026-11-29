# Mihiraki iOS・Android紹介ショートの制作記録

2026年11月29日（JST）に公開した3本の制作記録です。『ためし部』第4話の日本語版PDFを使い、小坂こよみ Live2D v38が操作を案内します。音声は各動画用に合成した VOICEVOX:春日部つむぎです。

| 動画 | 収録環境 | 紹介した操作 | 公開先 |
| --- | --- | --- | --- |
| Mihiraki 見開きPDFビューア（iOS） | iPhone 18 Pro Simulator | PDFを開く、右から左へのページ送り、横向きで見開き表示 | [YouTube](https://www.youtube.com/shorts/DH8CT4rh-ks)・[X](https://x.com/tyamada22/status/2126858140142682209) |
| Mihiraki 見開きPDFビューア（Android） | Pixel 10 エミュレーター | PDFを開く、表紙を表示、左から右へのスワイプでページを送る、横向きで見開き表示 | [YouTube](https://www.youtube.com/shorts/BedonRQvysc)・[X](https://x.com/tyamada22/status/2126866152198635893) |
| Mihiraki PDF Utility（iOS） | iPhone 18 Pro Simulator | 2ページ目を右に90°回転、回転したページを複製、9ページのPDFとして保存 | [YouTube](https://www.youtube.com/shorts/YJtCUdoUc1g)・[X](https://x.com/tyamada22/status/2126872137692831919) |

## 制作手順

1. アプリを操作しながら画面を収録しました。ビューアでは縦向きの操作と横向きの見開きを切り出しました。Android版の読み込み場面は冒頭のフレームを保持してから表紙に切り替えています。Utility版では、回転と複製のメニューから静止画を取り出して操作項目を枠で強調しました。
2. ナレーションの約56 msごとのRMS振幅を小坂こよみの `ParamMouthOpenY` に反映し、まばたきと小さな顔の動きを加えて毎秒12枚の透過フレームを出力しました。FFmpegでナレーションの速度と開始位置を調整し、口パクの素材時刻にも同じ変換を適用しました。
3. 操作画面、テロップ、Live2Dを縦画面に合成し、35秒、1080×1920、30 fpsのMP4（H.264/AAC）に書き出しました。

- [画面テキストとナレーションの構成](script_ja.md)
- [カット割り（TSV）](timeline.tsv)
- [確認記録](review.md)
- [使用素材とクレジット](assets.md)
