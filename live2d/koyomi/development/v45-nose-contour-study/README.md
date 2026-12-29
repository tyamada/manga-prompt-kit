# v45 横向きの鼻先側の輪郭調整

再生するには、新公開元の[実行モデル一式](https://github.com/tyamada/koyomi-live2d/tree/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v45-nose-contour-study/runtime)をフォルダー構成を保ったまま取得し、`koyomi.model3.json` を開いてください。

v44を基に、横向きの終点で肌の輪郭を作る4頂点を調整しました。45度とそこから少し進んだ位置までは同じ形を保ち、その先で少しずつ輪郭を変えます。右80度の顔としては鼻先が髪に隠れる部分があり、顎と首の形状調整、v42中間向きリグの統合が残っています。通常配布版はv38です。

- [採用音声Iと顔向き・開閉・6表情の確認動画](preview/study-turn-30s.mp4)
- [6表情の比較](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v45-nose-contour-study/preview/study-turn-six-expressions.jpg)
- [Cubism編集データ](source/koyomi-v45.cmo3)
- [Viewer用モデル](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v45-nose-contour-study/runtime/koyomi.model3.json)

通常〜45度・開閉・6表情の頂点位置はv38との差が1e-6未満です。101段階の向きと3通りの開閉で、新たな表示面の反転は0件でした。口・目・表情のモーション、6表情設定、髪の物理設定はv44と同一です。[検証記録（新公開元）](https://github.com/tyamada/koyomi-live2d/tree/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v45-nose-contour-study/verification)

確認動画の音声は **VOICEVOX:春日部つむぎ**（採用音声I）です。音声と映像を同時に収録し、同じ位置で切り出しました。公開モデルでの音声の組み合わせ方は[採用音声Iの案内](../../audio/README.md)を参照してください。

独自モデル・編集素材・モーション・文書・映像部分には、権利の保有範囲でCC BY 4.0を適用します。合成音声は適用対象外で、VOICEVOXと春日部つむぎの利用条件に従います。[利用条件](LICENSE.md)・[クレジット](CREDITS.md)
