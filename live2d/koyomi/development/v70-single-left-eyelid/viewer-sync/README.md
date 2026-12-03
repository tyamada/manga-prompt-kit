# Cubism Viewer 5.3.05 音声同期の確認

既存のv70に付属する12秒の `SmileBlinkCheck` と、そのモーション作成に使った春日部つむぎの音声を再生します。次のコマンドをこのフォルダーで実行し、開いたViewerで `motions → SmileBlinkCheck → smile-blink-check.motion3.json` を再生してください。

```bash
bash start-viewer.sh /path/to/narration.wav
```

起動にはCubism Viewer 5.3.05、Java 17以降のJDK、FFmpeg、Python 3が必要です。スクリプトはv70のモデルを一時フォルダーへコピーし、指定した音声の最初の12秒を関連付けます。同じ音声が必要です。録画後に音声を差し替えると同期の検証には使えません。

標準のBasicPlayerは再生状態を確定する前に音声スレッドを開始し、スレッドがその間に起動すると、再生状態に切り替わるまで最大1秒の待機に入ることがあります。ここでは起動順を入れ替え、音声出力を開始して再生状態を確定してからスレッドを開始します。同梱BasicPlayerのハッシュが確認版と一致するときだけ、起動したViewerのメモリ内で変更します。適用結果は一時フォルダーの `agent.log` で確認できます。配布済みViewer本体や設定、実行モデルのファイルに変更はありません。

録画した標準版では音声の途中で約0.33秒の遅れの増加も見られました。修正版の12秒の録画ではこの増加は検出されませんでした。増加の発生箇所は個別に特定できていません。

[同期確認動画](../preview/viewer-v70-synchronized.mp4) · [測定結果](../viewer-sync-fixed.json)
