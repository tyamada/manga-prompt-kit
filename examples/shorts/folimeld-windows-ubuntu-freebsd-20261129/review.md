# 確認記録

完成MP4をffprobeで確認しました。3本とも1080×1920、30 fps、映像はH.264、音声はAACです。FFmpegで映像と音声の全区間をエラーなくデコードできました。

| 照合対象のMP4 | 長さ | SHA-256 |
| --- | ---: | --- |
| `Folimeld-Windows-Store-Koyomi-Shorts-v2.mp4` | 35.000秒 | `3c23b75feab4aba41e43edc2d03933c03a5c6499216ea3e8e1e1669420bd01b7` |
| `Folimeld-Ubuntu-Koyomi-Shorts-v5.mp4` | 26.200秒 | `c59759cd089c932d993fb9df7b471fc57d337b2a6da43bc5e9535c1380386573` |
| `Folimeld-FreeBSD-Koyomi-Shorts-v2.mp4` | 27.500秒 | `39432b007084bc01fb7d7409b6cb21c2da9bce9e4b2ba7845187bbfee48eaf58` |

カット割りの時刻は完成映像で上部テロップが切り替わるフレームを基準にしています。ミリ秒表示はフレーム時刻を丸めた値です。表は確認できた画面構成を収録しています。音声合成時の逐語原稿、音節単位の口パクの誤差、YouTubeやXでの公開先は未確認です。
