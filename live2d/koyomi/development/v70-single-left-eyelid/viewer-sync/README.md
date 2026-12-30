# Cubism Viewer 5.3.05 音声同期の確認

[新公開元のv70実行用モデル](https://github.com/tyamada/koyomi-live2d/tree/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v70-single-left-eyelid/runtime)を、テクスチャのサブフォルダーを含めて7件すべて取得してください。旧公開元には実行用モデルを同梱していません。音声は12秒の `SmileBlinkCheck` の制作に使用したもの（VOICEVOX:春日部つむぎ）を別途用意します。

このフォルダーで次のコマンドを実行します。両リポジトリが同じ親フォルダーにあり、新公開元の名前が `koyomi-live2d` の場合は、隣のリポジトリの `development/v70-single-left-eyelid/runtime` を自動で参照します。

```bash
bash start-viewer.sh /path/to/narration.wav
```

別の場所に取得した場合は、モデル定義があるフォルダーを直接指定してください。

```bash
KOYOMI_V70_RUNTIME="/path/to/v70-single-left-eyelid/runtime" bash start-viewer.sh /path/to/narration.wav
```

7件の不足やSHA-256の不一致があれば、Viewerを起動せずに停止します。上記リンクの固定版とフォルダーの階層を確認してください。起動後は `motions → SmileBlinkCheck → smile-blink-check.motion3.json` を再生します。Viewerを閉じた後は、起動時に表示された一時フォルダーを削除できます。

起動にはCubism Viewer 5.3.05、Java 17以降のJDK、FFmpeg、Python 3が必要です。スクリプトはv70のモデルを一時フォルダーへコピーし、指定した音声の最初の12秒を関連付けます。同じ音声が必要です。録画後に音声を差し替えると同期の検証には使えません。

標準のBasicPlayerは再生状態を確定する前に音声スレッドを開始し、スレッドがその間に起動すると、再生状態に切り替わるまで最大1秒の待機に入ることがあります。ここでは起動順を入れ替え、音声出力を開始して再生状態を確定してからスレッドを開始します。同梱BasicPlayerのハッシュが確認版と一致するときだけ、起動したViewerのメモリ内で変更します。適用結果は一時フォルダーの `agent.log` で確認できます。配布済みViewer本体や設定、実行モデルのファイルに変更はありません。

録画した標準版では音声の途中で約0.33秒の遅れの増加も見られました。修正版の12秒の録画ではこの増加は検出されませんでした。増加の発生箇所は個別に特定できていません。

[同期確認動画](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v70-single-left-eyelid/preview/viewer-v70-synchronized.mp4) · [測定結果](https://github.com/tyamada/koyomi-live2d/blob/b6579a6473d4221860dbc00c72d5c66301212275/development/v70-single-left-eyelid/viewer-sync-fixed.json)
