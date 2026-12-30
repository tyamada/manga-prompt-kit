# フェーズ2.5 20 pxの中間幅を入れた再調整版の実機確認

> [現在の照合表](https://github.com/tyamada/manga-prompt-kit/blob/main/SHA256SUMS) · [固定版の照合表](https://github.com/tyamada/manga-prompt-kit/blob/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/phase-2-5/expression-bridge-middle-refined/editable/SHA256SUMS)（33件削除直前の版専用）
> 制作処理は[削除前の固定版](https://github.com/tyamada/manga-prompt-kit/tree/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/phase-2-5/expression-bridge-middle-refined)から取得できます。実行前に[制作時の配置と依存関係](../../../../koyomi-legacy.md#restore-koyomi-688)を確認してください。
> [source/ease_middle.py](https://github.com/tyamada/manga-prompt-kit/blob/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/phase-2-5/expression-bridge-middle-refined/source/ease_middle.py)

> [この版の移行済みファイル](https://github.com/tyamada/koyomi-live2d/tree/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/expression-bridge-middle-refined)
> 以下の相対パスや制作コマンドは復元した作業フォルダーを基準にしています。旧版の動画・配布ZIP・編集原本・利用条件は、このページの個別リンクも確認してください。

2026年12月13日 JST。試作版（比較動画の左側）と、20 pxの直後の口幅を抑えた再調整版を比較した。Mac版VTube Studio 1.35.10で画角、0.13秒のフェード、表情の合図、採用音声Iの自己紹介モーションをそろえた。

| 版 | 実機録画でのコマ時刻 | 口幅 |
| --- | --- | --- |
| 試作 | 17.165秒、17.182秒、17.200秒 | 19 → 20 → 22 px |
| 再調整版 | 17.190秒、17.208秒、17.225秒 | 18 → 20 → 21 px |

再調整版の20 pxから次のコマへの広がりは1 pxになった。その手前は18 → 20 pxで、19 → 20 → 21 pxは連続した3コマに現れなかった。17.260〜17.315秒には19 → 20 → 20 → 21 pxの並びがある。時刻は各実機録画のコマ時刻。

16秒台で発話中の驚きの丸口と口内色を確認した。18.572秒の閉眼では白目と虹彩が隠れている。採用音声Iは再調整版の実機録画の音声を使った。AAC 1,145パケットの時刻と内容を照合し、動画側で同期補正は行っていない。音声開始とモーション開始のAPI記録との差は、照合した3区間で約33 msだった。実カメラとマイクの追従は未検証。

- [採用音声I付き実機比較動画](verification/koyomi-surprise-idea-middle-retake-vts-comparison.mp4)
- [口幅のコマ送り比較](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/expression-bridge-middle-refined/verification/native-transition-frames.jpg) · [各コマの口幅と高さ](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/expression-bridge-middle-refined/verification/native-mouth-transition.csv)
- [驚きの丸口・発話・閉眼の比較](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/expression-bridge-middle-refined/verification/native-round-mouth-frames.jpg) · [録画と音声の検証](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/expression-bridge-middle-refined/verification/native-verification.json)
- [SDK 5.0ランタイム](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/expression-bridge-middle-refined/runtime/koyomi-phase-2-5-expression-bridge-middle-refined/koyomi-phase-2-5-expression-bridge-middle-refined.model3.json) · [編集用CMO3の分割ZIP](editable/) · [Cubism Coreの検証結果](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/expression-bridge-middle-refined/verification/core-short-fade-verification.json)

分割ZIPは `editable` で `cat koyomi-phase-2-5-expression-bridge-middle-cmo3.zip.part-* > koyomi-phase-2-5-expression-bridge-middle-cmo3.zip` として結合できる。展開後は、冒頭の固定版の照合表を `editable/SHA256SUMS` として保存し、同じフォルダーで `shasum -a 256 -c SHA256SUMS` を実行する。分割ZIPに編集原本を収録した。 `source/ease_middle.py` は、制作時に前版の `BuildFresh.java` へ適用した変更を記録したファイル。

[既存の利用条件](../../../../koyomi-legacy.md#license)に従い、原画と比較動画の映像部分にはCC BY 4.0を適用する。採用音声Iは **VOICEVOX:春日部つむぎ**。音声には [VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/) と [春日部つむぎ公式規約](https://tsumugi-official.studio.site/rule) が適用される。
