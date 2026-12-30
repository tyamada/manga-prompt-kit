# 小坂こよみ 全身原画版 v3

> [現在の照合表](https://github.com/tyamada/manga-prompt-kit/blob/main/SHA256SUMS)
> 制作処理は[削除前の固定版](https://github.com/tyamada/manga-prompt-kit/tree/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/illustration-fullbody-v3)から取得できます。実行前に[制作時の配置と依存関係](../../../koyomi-legacy.md#restore-koyomi-688)を確認してください。
> [source/BuildFresh.java](https://github.com/tyamada/manga-prompt-kit/blob/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/illustration-fullbody-v3/source/BuildFresh.java) · [source/fit_sleeves.py](https://github.com/tyamada/manga-prompt-kit/blob/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/illustration-fullbody-v3/source/fit_sleeves.py)

> [この版の移行済みファイル](https://github.com/tyamada/koyomi-live2d/tree/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v3)
> 以下の相対パスや制作コマンドは復元した作業フォルダーを基準にしています。旧版の動画・配布ZIP・編集原本・利用条件は、このページの個別リンクも確認してください。

[分割PSD](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v3/source/koyomi-illustration-v3-parts.psd) · [Cubism編集データ](https://raw.githubusercontent.com/tyamada/koyomi-live2d/c3c3177f3a4a55f374269692337e2fb40b4fd8e3/development/illustration-fullbody-v3/koyomi-illustration-v3.cmo3) · [VTube Studio用 SDK 5.0 改訂版ZIP](https://raw.githubusercontent.com/tyamada/koyomi-live2d/bc689166f1b9cf25bb48416e043e8de85f407443/development/illustration-fullbody-v3/koyomi-illustration-v3-vts-sdk50-migration-r1.zip) · [移行前のSHA-256](https://raw.githubusercontent.com/tyamada/koyomi-live2d/bc689166f1b9cf25bb48416e043e8de85f407443/development/illustration-fullbody-v3/koyomi-illustration-v3-vts-sdk50-migration-r1.zip.sha256) · [model3.json](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v3/runtime/koyomi-illustration-v3/koyomi-illustration-v3.model3.json)

編集原本は[新公開元](https://github.com/tyamada/koyomi-live2d/blob/c3c3177f3a4a55f374269692337e2fb40b4fd8e3/development/illustration-fullbody-v3/README.md)に移行しました。Mac版Cubism Editor 5.3.05 FREE版でコピーを開いた際、全29メッシュの原画参照が自動復旧されました。FREE版の保存制限により、復旧後の保存と再読み込みは未検証です。原本のSHA-256は[新公開元の照合表](https://github.com/tyamada/koyomi-live2d/blob/c3c3177f3a4a55f374269692337e2fb40b4fd8e3/SHA256SUMS)で確認できます。

新公開元の改訂版（migration-r1）は、旧ZIP内の `LICENSE.md` を更新したものです。モデルとモーションは同じです。照合には改訂版のSHA-256を使用してください。

比較基準のv2（実機確認時のコミット `e4a32be`）の左右の上腕袖を、[両腕を広げた新しい正面立ち絵](../full-body-hands/arms-open-upper-sleeve-reference/README.md)から切り出し直しました。肩とひじの軸の位置を合わせ、肩口の丸みと上腕の太さを保ちました。肩口の縫い目と前腕に隠れるひじ側の端は、v2の素材を短い範囲でなじませています。その他のパーツ、表情とモーションはv2と同じです。

肩からひじへの軸に直角に測った幅を、原画ピクセルで示します。

| 上腕袖 | 肩側20%（v2 → v3） | ひじ側80%（v2 → v3） |
| --- | ---: | ---: |
| 右 | 56.4 → 75.4 px | 75.3 → 71.4 px |
| 左 | 54.0 → 75.0 px | 72.3 → 70.6 px |

## 同じ角度での比較

[比較動画](https://raw.githubusercontent.com/tyamada/koyomi-live2d/45b1724c029d682c75918399cc0f0813c18f3201/development/illustration-fullbody-v3/preview/koyomi-sleeve-v2-v3-comparison.mp4) · [右腕の比較](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v3/preview/sleeve-comparison-R.jpg) · [左腕の比較](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v3/preview/sleeve-comparison-L.jpg) · [袖幅の測定図](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v3/preview/upper-sleeve-width-v2-v3.jpg) · [肩とひじの拡大](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v3/preview/sleeve-joint-detail.jpg)

Cubism Coreで左右とも肩40°・ひじ95°まで動かし、同じ画角で描画しました。待機姿勢からひじ108°までの12姿勢で、肩・ひじ・手首の中心を含む7×7原画pxがすべて不透明でした。既存演技を含む123姿勢でも、関節の中心と袖口から手首への中心線に背景の抜けがありませんでした。

[袖幅の測定結果](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v3/verification/verification-sleeve-width.json) · [左右12姿勢の検査](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v3/verification/verification-sleeve-comparison.json) · [演技中の検査](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v3/verification/verification-core.json) · [素材と軸の対応](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v3/source/parts.json)

## Mac版VTube Studioの実機録画

[採用音声I付きの実機動画](https://raw.githubusercontent.com/tyamada/koyomi-live2d/45b1724c029d682c75918399cc0f0813c18f3201/development/illustration-fullbody-v3/preview/koyomi-illustration-v3-native-voice-i.mp4) · [右腕のv2・v3比較](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v3/preview/v2-v3-native-matched-R.jpg) · [左腕のv2・v3比較](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v3/preview/v2-v3-native-matched-L.jpg) · [右腕の連続コマ](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v3/preview/v2-v3-native-release-R.jpg) · [左腕の連続コマ](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v3/preview/v2-v3-native-release-L.jpg)

Steam版VTube Studio 1.35.10で採用音声I付きの自己紹介を再生し、続けて[v2の角度確認モーション](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v3/verification/native-sleeve-angle-check.motion3.json)をそのまま再生しました。公式APIで左右の肩40°・ひじ95°を確認し、手の画面上の位置を照合してv2の録画と並べました。

| 対象 | v2の動画 | v3の動画 |
| --- | ---: | ---: |
| 右腕の肩40°・ひじ95° | 約12.62〜13.38秒 | 約12.54〜13.30秒 |
| 左腕の肩40°・ひじ95° | 約16.35〜17.08秒 | 約16.24〜17.00秒 |

上げ始めから下ろす途中まで、v3ではv2より肩寄りの袖の太さが保たれました。保持から下ろし始めまでの連続コマで、ひじの継ぎ目に目立つ隙間や急なずれは見当たりませんでした。両腕が待機姿勢へ戻ることも確認しました。

採用音声Iは **VOICEVOX:春日部つむぎ** です。アプリのウィンドウと音声を同時に収録し、映像と音声の時刻を補正せず録画ファイルを保存しました。[音声クレジット字幕](https://raw.githubusercontent.com/tyamada/koyomi-live2d/45b1724c029d682c75918399cc0f0813c18f3201/development/illustration-fullbody-v3/preview/koyomi-illustration-v3-native-voice-i.vtt) · [角度と音声照合の記録](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v3/verification/verification-native-sleeve.json) · [比較に使ったコマの時刻](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v3/verification/v2-v3-native-comparison.json)

独自の立ち絵、モデル、モーションと映像部分は権利を有する範囲で[CC BY 4.0](../../../koyomi-legacy.md#license)です。Cubism Coreの比較動画と配布ZIPは無音です。

実機動画の合成音声は **CC BY 4.0 の対象外**です。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/) と [春日部つむぎの利用規約](https://tsumugi-official.studio.site/rule) が適用されます。
