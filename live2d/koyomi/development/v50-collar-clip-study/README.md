# v50 中間向きの襟元マスク

再生するには、新公開元の[実行モデル一式](https://github.com/tyamada/koyomi-live2d/tree/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v50-collar-clip-study/runtime)をフォルダー構成を保ったまま取得し、`koyomi.model3.json` を開いてください。

v49のv42中間向きリグに、首の下側を徐々に透過させる反転マスクを追加しました。衣装側の首へなじませ、首を横切っていた線を目立ちにくくしています。襟の端には短い線が残ります。編集用のマスク素材は新公開元からPSDで取得できます。

- [顔向きの往復・まばたき・口・6表情の音声付き動画](preview/study-turn-30s.mp4)
- [中間向き固定の音声付き動画](preview/study-voice-30s.mp4)
- [Cubism編集原本](source/koyomi-v50.cmo3)・[実行用モデル](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v50-collar-clip-study/runtime/koyomi.model3.json)
- [マスク素材](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v50-collar-clip-study/source/collar-clip.psd)・[検証記録（新公開元）](https://github.com/tyamada/koyomi-live2d/tree/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v50-collar-clip-study/verification)

101段階の向きと3通りの開閉で、既存パーツの形状と設定上の透明度はv49と一致しました。左右の目のマスク、前版の眉、モーションと6表情の設定を保持しています。動画後半の6表情は45度側で確認できます。二重輪郭、右80度の鼻先と顎・首、移植側の6表情の仕上げは制作中です。

音声は **VOICEVOX:春日部つむぎ**（採用音声I）です。Viewerを内蔵スピーカー経由で再生し、映像と音声を同じ時刻で切り出しました。動画側で音声の同期は補正していません。[採用音声Iの利用案内](../../audio/README.md)

独自モデル・編集素材・モーション・文書・映像部分は権利の保有範囲でCC BY 4.0です。合成音声は対象外で、VOICEVOXと春日部つむぎの利用条件に従います。単体WAVと全画面録画は公開物から除外しています。[利用条件](LICENSE.md)・[クレジット](CREDITS.md)

再インポートする場合は、新公開元から差し替え用PSDを取得し、この版の作業用コピーの `source/` に元の名前で保存してください。Cubism Editorでは、取得したPSDと同名の既存原画を選んで差し替えてください。
