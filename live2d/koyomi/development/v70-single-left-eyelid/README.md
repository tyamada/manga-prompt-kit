# 小坂こよみ v70 左目の閉眼線

[v69](../v69-smile-blink/README.md) をCubism Viewer 5.3.05で再生し、閉眼直前の左目に通常線と笑い目の線が重なることを確認しました。v70は閉眼線のメッシュを細分化し、同じ一本の線を `ParamEyeLSmile` に応じて曲げます。左目は右の専用笑い目より細い線に見えます。既存のパラメータID、既定値、範囲は維持しました。

[実行用モデル一式（新公開元・7件）](https://github.com/tyamada/koyomi-live2d/tree/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v70-single-left-eyelid/runtime) · [Cubism編集データ](koyomi-v70.cmo3) · [Viewerでの閉眼直前の比較](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v70-single-left-eyelid/preview/viewer-closure.jpg) · [音声付きの比較試写](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v70-single-left-eyelid/preview/koyomi-v69-v70-comparison.mp4)

Viewerで両版に同じ姿勢を適用しました。左目の開き0.008、左笑い目0.65、呼吸1、体Z＋2、開口0.45です。v70では左目が一本の線で表示されました。実行用モデルの `SmileBlinkCheck` には、呼吸、体の傾き、開口とまばたきを重ねた12秒の確認モーションを登録しています。

比較試写はCubism Coreで同じ画角・モーションと音源を使って描画したもので、左がv69、右がv70です。音声から求めた開口値と音声トラックは同じ時間軸を使います。Viewerでの音声同期は下記の実録画で検証しました。Cubism Coreで1,080通りを検査し、左閉眼線と左笑い目素材以外の頂点・不透明度は一致しました。[検証記録](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v70-single-left-eyelid/verification.json)

独自素材と映像は権利の存在と保有の範囲で [CC BY 4.0](../../LICENSE.md) を適用します。試写の音声は **VOICEVOX:春日部つむぎ**（ノーマル）で、CC BY 4.0の対象外です。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)・[春日部つむぎ公式規約](https://tsumugi-official.studio.site/rule)

## Viewerでの音声同期

新公開元の `runtime` を階層ごと取得してください。単体で開く場合は `koyomi-v70.model3.json` を選びます。音声付きで再生する場合は[起動手順](viewer-sync/README.md)に従い、取得したフォルダーを指定してください。

[同期修正前のViewer実録画](https://github.com/tyamada/koyomi-live2d/blob/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/development/v70-single-left-eyelid/preview/viewer-v70-audio-check.mp4) · [同期の測定結果](https://github.com/tyamada/koyomi-live2d/blob/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/development/v70-single-left-eyelid/viewer-sync-check.json)

Cubism Viewer 5.3.05で、作業用のv70に春日部つむぎの音声を関連付け、まばたき・呼吸・体の傾き・口の動きを同時に再生しました。口の動きは発話より冒頭で約0.93秒、その後は約1.26秒先行しました。録画音声を元の波形と照合すると、音声側の遅れが途中で約0.33秒増えていました。映像はモデル部分に切り出し、映像・音声に同じトリミングを適用しました。個別のタイミング補正や音声の差し替えは行っていません。

[起動順を修正したViewerでの実録画](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v70-single-left-eyelid/preview/viewer-v70-synchronized.mp4) · [再現手順](viewer-sync/README.md) · [修正後の測定結果](https://github.com/tyamada/koyomi-live2d/blob/b6579a6473d4221860dbc00c72d5c66301212275/development/v70-single-left-eyelid/viewer-sync-fixed.json)

Viewer 5.3.05の音声スレッドが再生状態の確定より先に動くと、最大1秒の待機に入る経路を確認しました。今回のViewerプロセスでだけ、この起動順を修正しました。音声に対する口の遅れは独立した2回の試験で約0.056秒と約0.036秒でした。標準版で見られた途中の約0.33秒の増加は再現しませんでしたが、その増加の発生箇所は個別に特定できていません。確認動画には2回目のViewer実録画を使用し、映像と音声の間の時間補正や音声差し替えは行っていません。

## 移行先のファイル照合

[新公開元の固定版](https://github.com/tyamada/koyomi-live2d/blob/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/development/v70-single-left-eyelid/README.md)から取得した2件を[版別照合表](migration-SHA256SUMS)で確認できます。表のパスは新公開元のルートを基準とします。表を手元に保存し、固定版のルートで `shasum -a 256 -c /path/to/migration-SHA256SUMS` を実行してください。表の保存先に合わせてパスを変更してください。
