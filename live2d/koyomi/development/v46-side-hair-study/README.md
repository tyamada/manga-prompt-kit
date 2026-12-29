# v46 横向きの横髪と頬の重なり調整

再生するには、新公開元の[実行モデル一式](https://github.com/tyamada/koyomi-live2d/tree/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v46-side-hair-study/runtime)をフォルダー構成を保ったまま取得し、`koyomi.model3.json` を開いてください。

v45を基に、画面右の横髪の内縁を、横を向くにつれて外へ移動するよう調整しました。45度の位置で頂点の差はなく、既存の髪揺れ設定を保っています。右80度の鼻・顎・首の形状とv42中間向きリグの組み込みは制作中です。

- [採用音声I・顔向き・開閉・6表情のViewer確認動画](preview/study-turn-30s.mp4)
- [6表情の比較](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v46-side-hair-study/preview/study-turn-six-expressions.jpg)
- [Cubism編集データ](source/koyomi-v46.cmo3)
- [Viewer用モデル](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v46-side-hair-study/runtime/koyomi.model3.json)

101段階の向きと3通りの開閉で新たな表示面の反転は0件でした。v45との比較で、位置が変わる描画パーツは対象の横髪1点です。モーション・表情・髪の物理設定は同一です。[検証記録（新公開元）](https://github.com/tyamada/koyomi-live2d/tree/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v46-side-hair-study/verification)

確認動画の音声は **VOICEVOX:春日部つむぎ**（採用音声I）です。映像と音声はViewerで同時に収録し、同じ時刻で切り出しました。再生環境で音声と組み合わせる方法は[採用音声Iの案内](../../audio/README.md)を参照してください。

独自モデル・編集素材・モーション・文書・映像部分は、権利の保有範囲でCC BY 4.0です。合成音声にはVOICEVOXと春日部つむぎの利用条件が適用されます。[利用条件](LICENSE.md)・[クレジット](CREDITS.md)
