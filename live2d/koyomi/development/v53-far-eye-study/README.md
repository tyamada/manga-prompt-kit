# 小坂こよみ Live2D v53 奥側の目の調整

再生するには、新公開元の[実行モデル一式](https://github.com/tyamada/koyomi-live2d/tree/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v53-far-eye-study/runtime)をフォルダー構成を保ったまま取得し、`koyomi-v53.model3.json` を開いてください。

斜め横向きで奥側に見える目を、v52に対して90%の大きさに調整した開発版です。目のクリッピングとテクスチャ画像は維持しています。右80度までの連続変形と鼻先・顎から首の仕上げは開発中です。

- [Cubism編集用モデル](source/koyomi-v53.cmo3)
- [実行用モデル](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v53-far-eye-study/runtime/koyomi-v53.model3.json)
- [採用音声I付き確認動画](preview/study-voice-30s.mp4)と[無音版](preview/study-voice-30s-silent.mp4)
- [修正前後の比較](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v53-far-eye-study/preview/far-eye-before-after.jpg)と[中間向きの6表情](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v53-far-eye-study/preview/six-expressions.jpg)
- [まばたきとマスクの検証記録](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v53-far-eye-study/verification/far-eye.json)と[口の動きと音声の同期記録](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v53-far-eye-study/verification/video-sync.json)

Cubism Viewerで実行用モデルを開くと、モーションと6表情を確認できます。音声は確認動画で聴けます。Viewerでも音を出す場合は[採用音声Iの再生成手順](../../audio/README.md)を参照し、再生成したWAVをローカルのみに保存して、発話モーションの `Sound` にその相対パスを設定してください。

独自素材と動画の映像部分には、権利の存在と保有の範囲で[CC BY 4.0](LICENSE.md)を適用します。合成音声は適用範囲外です。[音声クレジットと利用条件](CREDITS.md)を確認してください。音声：VOICEVOX:春日部つむぎ。
